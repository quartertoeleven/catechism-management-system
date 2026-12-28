"""Handler for the create grade schedule command."""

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
from domain.study_year import (
    GeneralScheduleNotFoundError,
    GeneralScheduleRepository,
    GradeNotFoundError,
    GradeRepository,
    GradeSchedule,
    GradeScheduleRepository,
)

from application.common.audit import CurrentActor, resolve_actor_names
from application.common.unit_of_work import UnitOfWork
from application.study_year.commands.create_grade_schedule.create_grade_schedule_command import (
    CreateGradeScheduleCommand,
    CreateGradeScheduleResult,
)
from application.study_year.grade_schedule_views import GradeScheduleView


class CreateGradeScheduleCommandHandler(
    RequestHandler[
        CreateGradeScheduleCommand,
        CreateGradeScheduleResult,
    ],
):
    """Create a grade schedule and commit it."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        grades: GradeRepository,
        grade_schedules: GradeScheduleRepository,
        general_schedules: GeneralScheduleRepository,
        activity_types: ScheduleActivityTypeRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
        catechists: CatechistRepository,
    ) -> None:
        self._study_years = study_years
        self._grades = grades
        self._grade_schedules = grade_schedules
        self._general_schedules = general_schedules
        self._activity_types = activity_types
        self._actor = actor
        self._unit_of_work = unit_of_work
        self._catechists = catechists

    async def handle(
        self,
        request: CreateGradeScheduleCommand,
    ) -> CreateGradeScheduleResult:
        """Insert a schedule unless its study year, grade or type is invalid."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)
        study_year.ensure_can_be_modified()

        grade = await self._grades.get_by_code(request.grade_code)
        if grade is None or grade.study_year_id != study_year.id:
            raise GradeNotFoundError(request.grade_code)

        activity_type = await self._activity_types.get(
            request.schedule_activity_type_id
        )
        if activity_type is None or not activity_type.is_active:
            raise ScheduleActivityTypeNotFoundError(request.schedule_activity_type_id)

        general_schedule = None
        if request.general_schedule_id is not None:
            general_schedule = await self._general_schedules.get(
                request.general_schedule_id
            )
            if (
                general_schedule is None
                or general_schedule.study_year_id != study_year.id
            ):
                raise GeneralScheduleNotFoundError(request.general_schedule_id)

        at = datetime.now(UTC)
        schedule = GradeSchedule(
            id=uuid.uuid7(),
            is_active=True,
            is_deleted=False,
            created_at=at,
            updated_at=at,
            created_by=self._actor.code,
            updated_by=self._actor.code,
            study_year_id=study_year.id,
            grade_id=grade.id,
            general_schedule_id=(
                general_schedule.id if general_schedule is not None else None
            ),
            schedule_activity_type_id=activity_type.id,
            name=request.name,
            start_at=request.start_at,
            end_at=request.end_at,
            detail=request.detail,
            is_attendance_check=request.is_attendance_check,
            source_snapshot_at=(
                general_schedule.updated_at if general_schedule is not None else None
            ),
        )

        async with self._unit_of_work:
            await self._grade_schedules.add(schedule)
            await self._unit_of_work.commit()

            names = await resolve_actor_names(
                self._catechists,
                (schedule.created_by, schedule.updated_by),
            )
            return CreateGradeScheduleResult(
                item=GradeScheduleView.from_entity(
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
