"""Handler for the update general schedule command."""

from cqrs import RequestHandler
from domain.directory.repositories import CatechistRepository
from domain.master_data import (
    ScheduleActivityTypeNotFoundError,
    ScheduleActivityTypeRepository,
    StudyYearNotFoundError,
    StudyYearRepository,
)
from domain.study_year import (
    GeneralScheduleNotFoundError,
    GeneralScheduleRepository,
)

from application.common.audit import CurrentActor, resolve_actor_names
from application.common.unit_of_work import UnitOfWork
from application.study_year.commands.update_general_schedule.update_general_schedule_command import (
    UpdateGeneralScheduleCommand,
    UpdateGeneralScheduleResult,
)
from application.study_year.general_schedule_views import GeneralScheduleView


class UpdateGeneralScheduleCommandHandler(
    RequestHandler[
        UpdateGeneralScheduleCommand,
        UpdateGeneralScheduleResult,
    ],
):
    """Update a general schedule and commit it."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        general_schedules: GeneralScheduleRepository,
        activity_types: ScheduleActivityTypeRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
        catechists: CatechistRepository,
    ) -> None:
        self._study_years = study_years
        self._general_schedules = general_schedules
        self._activity_types = activity_types
        self._actor = actor
        self._unit_of_work = unit_of_work
        self._catechists = catechists

    async def handle(
        self,
        request: UpdateGeneralScheduleCommand,
    ) -> UpdateGeneralScheduleResult:
        """Update an existing schedule unless its study year is read-only."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)
        study_year.ensure_can_be_modified()

        async with self._unit_of_work:
            existing = await self._general_schedules.get(request.schedule_id)
            if existing is None or existing.study_year_id != study_year.id:
                raise GeneralScheduleNotFoundError(request.schedule_id)

            activity_type = await self._activity_types.get(
                request.schedule_activity_type_id
            )
            keeps_current_type = (
                activity_type is not None
                and activity_type.id == existing.schedule_activity_type_id
            )
            if activity_type is None or (
                not activity_type.is_active and not keeps_current_type
            ):
                raise ScheduleActivityTypeNotFoundError(
                    request.schedule_activity_type_id
                )

            updated = existing.update_details(
                schedule_activity_type_id=activity_type.id,
                name=request.name,
                start_at=request.start_at,
                end_at=request.end_at,
                detail=request.detail,
                is_attendance_check=request.is_attendance_check,
                actor_code=self._actor.code,
            )
            await self._general_schedules.update(updated)
            await self._unit_of_work.commit()

            names = await resolve_actor_names(
                self._catechists,
                (updated.created_by, updated.updated_by),
            )
            return UpdateGeneralScheduleResult(
                item=GeneralScheduleView.from_entity(
                    updated,
                    activity_type,
                    created_by_name=_name_for(names, updated.created_by),
                    updated_by_name=_name_for(names, updated.updated_by),
                ),
            )


def _name_for(names: dict[str, str], code: str | None) -> str | None:
    if code is None:
        return None
    return names.get(code)
