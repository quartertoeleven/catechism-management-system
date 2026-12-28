"""Handler for the sync grade schedules command."""

import uuid
from datetime import UTC, datetime

from cqrs import RequestHandler
from domain.master_data import StudyYearNotFoundError, StudyYearRepository
from domain.study_year import (
    GeneralScheduleRepository,
    GradeNotFoundError,
    GradeRepository,
    GradeSchedule,
    GradeScheduleRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.study_year.commands.sync_grade_schedules.sync_grade_schedules_command import (
    SyncGradeSchedulesCommand,
    SyncGradeSchedulesResult,
)


class SyncGradeSchedulesCommandHandler(
    RequestHandler[
        SyncGradeSchedulesCommand,
        SyncGradeSchedulesResult,
    ],
):
    """Sync grade schedules from general schedules and commit them."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        grades: GradeRepository,
        general_schedules: GeneralScheduleRepository,
        grade_schedules: GradeScheduleRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._study_years = study_years
        self._grades = grades
        self._general_schedules = general_schedules
        self._grade_schedules = grade_schedules
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(
        self,
        request: SyncGradeSchedulesCommand,
    ) -> SyncGradeSchedulesResult:
        """Create missing linked schedules and refresh stale linked ones."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)
        study_year.ensure_can_be_modified()

        grade = await self._grades.get_by_code(request.grade_code)
        if grade is None or grade.study_year_id != study_year.id:
            raise GradeNotFoundError(request.grade_code)

        sources = await self._general_schedules.list_by_study_year(study_year.id)
        activity_type_ids = set(request.schedule_activity_type_ids)
        filtered = []
        for source in sources:
            if source.schedule_activity_type_id not in activity_type_ids:
                continue
            source_date = source.start_at.date()
            if request.date_from is not None and source_date < request.date_from:
                continue
            if request.date_to is not None and source_date > request.date_to:
                continue
            filtered.append(source)

        at = datetime.now(UTC)
        async with self._unit_of_work:
            existing = await self._grade_schedules.list_linked_by_general_ids(
                grade.id,
                (source.id for source in filtered),
            )

            created = 0
            updated = 0
            for source in filtered:
                schedule = existing.get(source.id)
                if schedule is None:
                    await self._grade_schedules.add(
                        GradeSchedule(
                            id=uuid.uuid7(),
                            is_active=True,
                            is_deleted=False,
                            created_at=at,
                            updated_at=at,
                            created_by=self._actor.code,
                            updated_by=self._actor.code,
                            study_year_id=study_year.id,
                            grade_id=grade.id,
                            general_schedule_id=source.id,
                            schedule_activity_type_id=source.schedule_activity_type_id,
                            name=source.name,
                            start_at=source.start_at,
                            end_at=source.end_at if request.create_end_time else None,
                            detail=source.detail if request.create_detail else None,
                            is_attendance_check=source.is_attendance_check,
                            source_snapshot_at=at,
                        )
                    )
                    created += 1
                    continue

                if schedule.is_synced_from(source):
                    continue

                synced = schedule.apply_sync(
                    source,
                    sync_name=request.sync_name,
                    sync_start_time=request.sync_start_time,
                    sync_end_time=request.sync_end_time,
                    sync_detail=request.sync_detail,
                    create_end_time=request.create_end_time,
                    create_detail=request.create_detail,
                    actor_code=self._actor.code,
                    at=at,
                )
                await self._grade_schedules.update(synced)
                updated += 1

            await self._unit_of_work.commit()

        return SyncGradeSchedulesResult(created=created, updated=updated)
