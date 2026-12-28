"""Handler for bulk updating grade schedule times."""

from datetime import UTC, datetime, time

from cqrs import RequestHandler
from domain.master_data import (
    ScheduleActivityTypeNotFoundError,
    ScheduleActivityTypeRepository,
    StudyYearNotFoundError,
    StudyYearRepository,
)
from domain.study_year import (
    GradeNotFoundError,
    GradeRepository,
    GradeScheduleRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.study_year.commands.bulk_update_grade_schedule_times.bulk_update_grade_schedule_times_command import (
    BulkUpdateGradeScheduleTimesCommand,
    BulkUpdateGradeScheduleTimesResult,
)
from application.study_year.constants import SCHEDULE_TIME_ZONE


def _replace_local_time(source: datetime, local_time: time) -> datetime:
    """Replace time-of-day in schedule timezone while preserving local date."""
    local_source = source.astimezone(SCHEDULE_TIME_ZONE)
    return local_source.replace(
        hour=local_time.hour,
        minute=local_time.minute,
        second=local_time.second,
        microsecond=local_time.microsecond,
    ).astimezone(UTC)


class BulkUpdateGradeScheduleTimesCommandHandler(
    RequestHandler[
        BulkUpdateGradeScheduleTimesCommand,
        BulkUpdateGradeScheduleTimesResult,
    ],
):
    """Update start and end times for all schedules of an activity type."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        grades: GradeRepository,
        grade_schedules: GradeScheduleRepository,
        activity_types: ScheduleActivityTypeRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._study_years = study_years
        self._grades = grades
        self._grade_schedules = grade_schedules
        self._activity_types = activity_types
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(
        self,
        request: BulkUpdateGradeScheduleTimesCommand,
    ) -> BulkUpdateGradeScheduleTimesResult:
        """Update matching grade schedules atomically."""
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

        schedules = await self._grade_schedules.list_by_grade(
            study_year.id,
            grade.id,
        )
        matching = [
            schedule
            for schedule in schedules
            if schedule.schedule_activity_type_id == activity_type.id
        ]

        at = datetime.now(UTC)
        async with self._unit_of_work:
            for schedule in matching:
                start_at = _replace_local_time(
                    schedule.start_at,
                    request.start_time,
                )

                if request.keep_end_at:
                    end_at = schedule.end_at
                elif request.end_time is None:
                    end_at = None
                else:
                    end_date_source = schedule.end_at or schedule.start_at
                    end_at = _replace_local_time(
                        end_date_source,
                        request.end_time,
                    )

                updated = schedule.update_time(
                    start_at=start_at,
                    end_at=end_at,
                    actor_code=self._actor.code,
                    at=at,
                )
                await self._grade_schedules.update(updated)

            await self._unit_of_work.commit()

        return BulkUpdateGradeScheduleTimesResult(updated=len(matching))
