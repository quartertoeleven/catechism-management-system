"""Handler for the restore unit command."""

from cqrs import RequestHandler
from domain.directory.repositories import CatechistRepository
from domain.master_data import StudyYearNotFoundError, StudyYearRepository
from domain.study_year import (
    GradeRepository,
    UnitGradeNotFoundError,
    UnitNotFoundError,
    UnitRepository,
)

from application.common.audit import CurrentActor, resolve_actor_names
from application.common.unit_of_work import UnitOfWork
from application.study_year.commands.restore_unit.restore_unit_command import (
    RestoreUnitCommand,
    RestoreUnitResult,
)
from application.study_year.unit_views import UnitView


class RestoreUnitCommandHandler(
    RequestHandler[RestoreUnitCommand, RestoreUnitResult],
):
    """Restore a soft-deleted unit and commit it."""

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
        request: RestoreUnitCommand,
    ) -> RestoreUnitResult:
        """Restore a soft-deleted unit unless its study year is read-only."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)
        study_year.ensure_can_be_modified()

        grade = await self._grades.get_by_code(request.grade_code)
        if grade is None or grade.study_year_id != study_year.id:
            raise UnitGradeNotFoundError(request.grade_code)

        async with self._unit_of_work:
            existing = await self._units.get_by_code_including_deleted(
                request.unit_code
            )
            if (
                existing is None
                or not existing.is_deleted
                or existing.study_year_id != study_year.id
                or existing.grade_id != grade.id
            ):
                raise UnitNotFoundError(request.unit_code)

            restored = existing.restore(actor_code=self._actor.code)
            await self._units.restore(restored)
            await self._unit_of_work.commit()

            found = await self._catechists.get_many_by_ids(restored.catechist_ids)
            catechists_by_id = {catechist.id: catechist for catechist in found}
            actor_names = await resolve_actor_names(
                self._catechists,
                (restored.created_by, restored.updated_by),
            )
            return RestoreUnitResult(
                item=UnitView.from_entity(
                    restored,
                    grade=grade,
                    catechists=catechists_by_id,
                    created_by_name=_name_for(
                        actor_names,
                        restored.created_by,
                    ),
                    updated_by_name=_name_for(
                        actor_names,
                        restored.updated_by,
                    ),
                ),
            )


def _name_for(names: dict[str, str], code: str | None) -> str | None:
    if code is None:
        return None
    return names.get(code)
