"""Handler for the create general schedule command."""

import uuid
from datetime import UTC, datetime

from cqrs import RequestHandler
from domain.directory.repositories import CatechistRepository
from domain.master_data import (
    ScheduleActivityTypeNotFoundError,
    ScheduleActivityTypeRepository,
    StudyYearNotFoundError,
    StudyYearRepository,
)
from domain.study_year import GeneralSchedule, GeneralScheduleRepository

from application.common.audit import CurrentActor, resolve_actor_names
from application.common.unit_of_work import UnitOfWork
from application.study_year.commands.create_general_schedule.create_general_schedule_command import (
    CreateGeneralScheduleCommand,
    CreateGeneralScheduleResult,
)
from application.study_year.general_schedule_views import GeneralScheduleView


class CreateGeneralScheduleCommandHandler(
    RequestHandler[
        CreateGeneralScheduleCommand,
        CreateGeneralScheduleResult,
    ],
):
    """Create a general schedule and commit it."""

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
        request: CreateGeneralScheduleCommand,
    ) -> CreateGeneralScheduleResult:
        """Insert a new schedule unless its study year is read-only."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)
        study_year.ensure_can_be_modified()

        activity_type = await self._activity_types.get(
            request.schedule_activity_type_id
        )
        if activity_type is None or not activity_type.is_active:
            raise ScheduleActivityTypeNotFoundError(request.schedule_activity_type_id)

        at = datetime.now(UTC)
        schedule = GeneralSchedule(
            id=uuid.uuid7(),
            is_active=True,
            is_deleted=False,
            created_at=at,
            updated_at=at,
            created_by=self._actor.code,
            updated_by=self._actor.code,
            study_year_id=study_year.id,
            schedule_activity_type_id=activity_type.id,
            name=request.name,
            start_at=request.start_at,
            end_at=request.end_at,
            detail=request.detail,
            is_attendance_check=request.is_attendance_check,
        )

        async with self._unit_of_work:
            await self._general_schedules.add(schedule)
            await self._unit_of_work.commit()

            names = await resolve_actor_names(
                self._catechists,
                (schedule.created_by, schedule.updated_by),
            )
            return CreateGeneralScheduleResult(
                item=GeneralScheduleView.from_entity(
                    schedule,
                    activity_type,
                    created_by_name=_name_for(names, schedule.created_by),
                    updated_by_name=_name_for(names, schedule.updated_by),
                ),
            )


def _name_for(names: dict[str, str], code: str | None) -> str | None:
    if code is None:
        return None
    return names.get(code)
