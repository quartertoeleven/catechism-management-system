"""Handler for the create study year command."""

import uuid
from datetime import UTC, datetime

from cqrs import RequestHandler
from domain.master_data import (
    StudyYear,
    StudyYearCodeAlreadyExistsError,
    StudyYearCodeExistsAsSoftDeletedError,
    StudyYearRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.master_data.commands.create_study_year.create_study_year_command import (
    CreateStudyYearCommand,
    CreateStudyYearResult,
)
from application.master_data.study_year_views import StudyYearView


class CreateStudyYearCommandHandler(
    RequestHandler[CreateStudyYearCommand, CreateStudyYearResult],
):
    """Create a study year and commit it."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._study_years = study_years
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(
        self,
        request: CreateStudyYearCommand,
    ) -> CreateStudyYearResult:
        """Insert a new study year unless its code is taken."""
        at = datetime.now(UTC)
        study_year = StudyYear(
            id=uuid.uuid7(),
            is_active=True,
            is_deleted=False,
            created_at=at,
            updated_at=at,
            created_by=self._actor.code,
            updated_by=self._actor.code,
            code=request.code,
            name=request.name,
            is_current=False,
            is_readonly=False,
        )

        async with self._unit_of_work:
            existing = await self._study_years.get_by_code_including_deleted(
                request.code
            )
            if existing is not None:
                if existing.is_deleted:
                    raise StudyYearCodeExistsAsSoftDeletedError(
                        code=request.code,
                        study_year_name=existing.name,
                    )
                raise StudyYearCodeAlreadyExistsError(request.code)

            await self._study_years.add(study_year)
            await self._unit_of_work.commit()

            return CreateStudyYearResult(
                item=StudyYearView.from_entity(study_year),
            )
