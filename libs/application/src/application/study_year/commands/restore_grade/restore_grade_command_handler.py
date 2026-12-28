"""Handler for the restore grade command."""

import uuid

from cqrs import RequestHandler
from domain.directory.repositories import CatechistRepository
from domain.master_data import StudyYearNotFoundError, StudyYearRepository
from domain.study_year import (
    GradeNotFoundError,
    GradeRepository,
)
from domain.study_year.grade import Grade

from application.common.audit import CurrentActor, resolve_actor_names
from application.common.unit_of_work import UnitOfWork
from application.study_year.commands.restore_grade.restore_grade_command import (
    RestoreGradeCommand,
    RestoreGradeResult,
)
from application.study_year.grade_views import GradeView


class RestoreGradeCommandHandler(
    RequestHandler[RestoreGradeCommand, RestoreGradeResult],
):
    """Restore a soft-deleted grade and commit it."""

    def __init__(
        self,
        study_years: StudyYearRepository,
        grades: GradeRepository,
        catechists: CatechistRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._study_years = study_years
        self._grades = grades
        self._catechists = catechists
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(
        self,
        request: RestoreGradeCommand,
    ) -> RestoreGradeResult:
        """Restore a soft-deleted grade unless its study year is read-only."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)
        study_year.ensure_can_be_modified()

        async with self._unit_of_work:
            existing = await self._grades.get_by_code_including_deleted(
                request.grade_code
            )
            if (
                existing is None
                or not existing.is_deleted
                or existing.study_year_id != study_year.id
            ):
                raise GradeNotFoundError(request.grade_code)

            restored = existing.restore(actor_code=self._actor.code)
            await self._grades.restore(restored)
            await self._unit_of_work.commit()

            catechist_ids = _assigned_catechist_ids(restored)
            found = await self._catechists.get_many_by_ids(catechist_ids)
            catechist_names = {catechist.id: catechist.full_name for catechist in found}
            actor_names = await resolve_actor_names(
                self._catechists,
                (restored.created_by, restored.updated_by),
            )
            return RestoreGradeResult(
                item=GradeView.from_entity(
                    restored,
                    catechist_names=catechist_names,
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


def _assigned_catechist_ids(grade: Grade) -> list[uuid.UUID]:
    ids = [
        grade.leader_catechist_id,
        grade.vice_leader_catechist_id,
    ]
    if grade.secretary_catechist_id is not None:
        ids.append(grade.secretary_catechist_id)
    if grade.treasurer_catechist_id is not None:
        ids.append(grade.treasurer_catechist_id)
    return ids


def _name_for(names: dict[str, str], code: str | None) -> str | None:
    if code is None:
        return None
    return names.get(code)
