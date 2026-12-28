"""Handler for the get grade schedule query."""

from cqrs import RequestHandler
from domain.directory.repositories import CatechistRepository
from domain.master_data import (
    ScheduleActivityTypeNotFoundError,
    ScheduleActivityTypeRepository,
    StudyYearNotFoundError,
    StudyYearRepository,
)
from domain.study_year import (
    GradeNotFoundError,
    GradeRepository,
    GradeScheduleNotFoundError,
    GradeScheduleRepository,
)

from application.common.audit import resolve_actor_names
from application.study_year.grade_schedule_views import GradeScheduleView
from application.study_year.queries.get_grade_schedule.get_grade_schedule_query import (
    GetGradeScheduleQuery,
    GetGradeScheduleResult,
)


class GetGradeScheduleQueryHandler(
    RequestHandler[GetGradeScheduleQuery, GetGradeScheduleResult],
):
    """Read a single grade schedule with audit metadata."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        grades: GradeRepository,
        grade_schedules: GradeScheduleRepository,
        activity_types: ScheduleActivityTypeRepository,
        catechists: CatechistRepository,
    ) -> None:
        self._study_years = study_years
        self._grades = grades
        self._grade_schedules = grade_schedules
        self._activity_types = activity_types
        self._catechists = catechists

    async def handle(
        self,
        request: GetGradeScheduleQuery,
    ) -> GetGradeScheduleResult:
        """Return the requested schedule or report it as missing."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)

        grade = await self._grades.get_by_code(request.grade_code)
        if grade is None or grade.study_year_id != study_year.id:
            raise GradeNotFoundError(request.grade_code)

        schedule = await self._grade_schedules.get(request.schedule_id)
        if schedule is None or (
            schedule.study_year_id != study_year.id or schedule.grade_id != grade.id
        ):
            raise GradeScheduleNotFoundError(request.schedule_id)

        activity_type = await self._activity_types.get(
            schedule.schedule_activity_type_id
        )
        if activity_type is None:
            raise ScheduleActivityTypeNotFoundError(schedule.schedule_activity_type_id)

        names = await resolve_actor_names(
            self._catechists,
            (schedule.created_by, schedule.updated_by),
        )

        return GetGradeScheduleResult(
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
