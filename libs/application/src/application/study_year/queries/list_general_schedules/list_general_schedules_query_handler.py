"""Handler for the list general schedules query."""

from cqrs import RequestHandler
from domain.master_data import (
    ScheduleActivityTypeRepository,
    StudyYearNotFoundError,
    StudyYearRepository,
)
from domain.study_year.repositories import GeneralScheduleRepository

from application.master_data.study_year_views import StudyYearView
from application.study_year.general_schedule_views import GeneralScheduleView
from application.study_year.queries.list_general_schedules.list_general_schedules_query import (
    ListGeneralSchedulesQuery,
    ListGeneralSchedulesResult,
)


class ListGeneralSchedulesQueryHandler(
    RequestHandler[ListGeneralSchedulesQuery, ListGeneralSchedulesResult],
):
    """Read general schedules for a study year."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        general_schedules: GeneralScheduleRepository,
        activity_types: ScheduleActivityTypeRepository,
    ) -> None:
        self._study_years = study_years
        self._general_schedules = general_schedules
        self._activity_types = activity_types

    async def handle(
        self,
        request: ListGeneralSchedulesQuery,
    ) -> ListGeneralSchedulesResult:
        """Return every general schedule in the requested study year."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)

        schedules = await self._general_schedules.list_by_study_year(study_year.id)
        activity_types = await self._activity_types.list(include_inactive=True)
        activity_types_by_id = {
            activity_type.id: activity_type for activity_type in activity_types
        }

        return ListGeneralSchedulesResult(
            study_year=StudyYearView.from_entity(study_year),
            items=[
                GeneralScheduleView.from_entity(
                    schedule,
                    activity_types_by_id[schedule.schedule_activity_type_id],
                )
                for schedule in schedules
            ],
        )
