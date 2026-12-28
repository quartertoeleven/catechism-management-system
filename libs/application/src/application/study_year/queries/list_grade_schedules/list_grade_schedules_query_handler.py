"""Handler for the list grade schedules query."""

from cqrs import RequestHandler
from domain.directory.repositories import CatechistRepository
from domain.master_data import (
    ScheduleActivityTypeRepository,
    StudyYearNotFoundError,
    StudyYearRepository,
)
from domain.study_year import GradeNotFoundError, GradeRepository
from domain.study_year.repositories import GradeScheduleRepository

from application.common.audit import resolve_actor_names
from application.master_data.study_year_views import StudyYearView
from application.study_year.grade_schedule_views import GradeScheduleView
from application.study_year.queries.list_grade_schedules.list_grade_schedules_query import (
    ListGradeSchedulesQuery,
    ListGradeSchedulesResult,
)


class ListGradeSchedulesQueryHandler(
    RequestHandler[ListGradeSchedulesQuery, ListGradeSchedulesResult],
):
    """Read grade schedules for a grade in a study year."""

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
        request: ListGradeSchedulesQuery,
    ) -> ListGradeSchedulesResult:
        """Return every grade schedule for the requested grade and study year."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)

        grade = await self._grades.get_by_code(request.grade_code)
        if grade is None or grade.study_year_id != study_year.id:
            raise GradeNotFoundError(request.grade_code)

        schedules = await self._grade_schedules.list_by_grade(
            study_year.id,
            grade.id,
        )
        activity_types = await self._activity_types.list(include_inactive=True)
        activity_types_by_id = {
            activity_type.id: activity_type for activity_type in activity_types
        }
        names = await resolve_actor_names(
            self._catechists,
            (
                code
                for schedule in schedules
                for code in (schedule.created_by, schedule.updated_by)
            ),
        )

        return ListGradeSchedulesResult(
            study_year=StudyYearView.from_entity(study_year),
            items=[
                GradeScheduleView.from_entity(
                    schedule,
                    activity_types_by_id[schedule.schedule_activity_type_id],
                    created_by_name=_name_for(names, schedule.created_by),
                    updated_by_name=_name_for(names, schedule.updated_by),
                )
                for schedule in schedules
            ],
        )


def _name_for(names: dict[str, str], code: str | None) -> str | None:
    if code is None:
        return None
    return names.get(code)
