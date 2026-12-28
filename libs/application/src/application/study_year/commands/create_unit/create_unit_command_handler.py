"""Handler for the create unit command."""

import uuid
from datetime import UTC, datetime

from cqrs import RequestHandler
from domain.directory.repositories import CatechistRepository
from domain.master_data import StudyYearNotFoundError, StudyYearRepository
from domain.study_year import (
    GradeRepository,
    Unit,
    UnitCatechistNotFoundError,
    UnitCodeAlreadyExistsError,
    UnitCodeExistsAsSoftDeletedError,
    UnitGradeNotFoundError,
    UnitRepository,
    compose_unit_code,
    normalize_catechist_ids,
)

from application.common.audit import CurrentActor, resolve_actor_names
from application.common.unit_of_work import UnitOfWork
from application.study_year.commands.create_unit.create_unit_command import (
    CreateUnitCommand,
    CreateUnitResult,
)
from application.study_year.unit_views import UnitView


class CreateUnitCommandHandler(
    RequestHandler[CreateUnitCommand, CreateUnitResult],
):
    """Create a unit and commit it."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        grades: GradeRepository,
        units: UnitRepository,
        catechists: CatechistRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._study_years = study_years
        self._grades = grades
        self._units = units
        self._catechists = catechists
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(
        self,
        request: CreateUnitCommand,
    ) -> CreateUnitResult:
        """Validate references and insert a new unit."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)
        study_year.ensure_can_be_modified()

        grade = await self._grades.get_by_code(request.grade_code)
        if grade is None or grade.study_year_id != study_year.id:
            raise UnitGradeNotFoundError(request.grade_code)

        catechist_ids = normalize_catechist_ids(request.catechist_ids)
        found = await self._catechists.get_many_by_ids(catechist_ids)
        active_by_id = {
            catechist.id: catechist for catechist in found if catechist.is_active
        }
        for catechist_id in catechist_ids:
            if catechist_id not in active_by_id:
                raise UnitCatechistNotFoundError(catechist_id)

        code = compose_unit_code(grade, request.code)
        at = datetime.now(UTC)
        unit = Unit(
            id=uuid.uuid7(),
            is_active=True,
            is_deleted=False,
            created_at=at,
            updated_at=at,
            created_by=self._actor.code,
            updated_by=self._actor.code,
            study_year_id=study_year.id,
            grade_id=grade.id,
            code=code,
            name=request.name,
            catechist_ids=catechist_ids,
        )

        async with self._unit_of_work:
            existing = await self._units.get_by_code_including_deleted(code)
            if existing is not None:
                if (
                    existing.is_deleted
                    and existing.study_year_id == study_year.id
                    and existing.grade_id == grade.id
                ):
                    raise UnitCodeExistsAsSoftDeletedError(
                        code=code,
                        unit_name=existing.name,
                    )
                raise UnitCodeAlreadyExistsError(code)

            await self._units.add(unit)
            await self._unit_of_work.commit()

            actor_names = await resolve_actor_names(
                self._catechists,
                (unit.created_by, unit.updated_by),
            )
            return CreateUnitResult(
                item=UnitView.from_entity(
                    unit,
                    grade=grade,
                    catechists=active_by_id,
                    created_by_name=_name_for(
                        actor_names,
                        unit.created_by,
                    ),
                    updated_by_name=_name_for(
                        actor_names,
                        unit.updated_by,
                    ),
                ),
            )


def _name_for(names: dict[str, str], code: str | None) -> str | None:
    if code is None:
        return None
    return names.get(code)
