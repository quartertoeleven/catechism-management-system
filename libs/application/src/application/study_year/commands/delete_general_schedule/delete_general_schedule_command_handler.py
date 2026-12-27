"""Handler for the delete general schedule command."""

from cqrs import RequestHandler
from domain.master_data import StudyYearNotFoundError, StudyYearRepository
from domain.study_year import (
    GeneralScheduleNotFoundError,
    GeneralScheduleRepository,
    GradeScheduleRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.study_year.commands.delete_general_schedule.delete_general_schedule_command import (
    DeleteGeneralScheduleCommand,
)


class DeleteGeneralScheduleCommandHandler(
    RequestHandler[DeleteGeneralScheduleCommand, None],
):
    """Unlink linked grade schedules, soft-delete the schedule and commit."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        general_schedules: GeneralScheduleRepository,
        grade_schedules: GradeScheduleRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._study_years = study_years
        self._general_schedules = general_schedules
        self._grade_schedules = grade_schedules
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(self, request: DeleteGeneralScheduleCommand) -> None:
        """Delete an existing general schedule unless its study year is read-only."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)
        study_year.ensure_can_be_modified()

        async with self._unit_of_work:
            existing = await self._general_schedules.get(request.schedule_id)
            if existing is None or existing.study_year_id != study_year.id:
                raise GeneralScheduleNotFoundError(request.schedule_id)

            linked = await self._grade_schedules.list_by_general_schedule(
                study_year.id,
                existing.id,
            )
            for schedule in linked:
                await self._grade_schedules.update(
                    schedule.unlink_general_schedule(
                        actor_code=self._actor.code,
                    )
                )

            deleted = existing.delete(actor_code=self._actor.code)
            await self._general_schedules.delete(deleted)
            await self._unit_of_work.commit()
