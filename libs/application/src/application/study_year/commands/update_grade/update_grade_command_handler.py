"""Handler for the update grade command."""

import uuid

from cqrs import RequestHandler
from domain.directory.repositories import CatechistRepository
from domain.master_data import StudyYearNotFoundError, StudyYearRepository
from domain.study_year import (
    GradeCatechistNotFoundError,
    GradeNotFoundError,
    GradeRepository,
)

from application.common.audit import CurrentActor, resolve_actor_names
from application.common.unit_of_work import UnitOfWork
from application.study_year.commands.update_grade.update_grade_command import (
    UpdateGradeCommand,
    UpdateGradeResult,
)
from application.study_year.grade_views import GradeView


class UpdateGradeCommandHandler(
    RequestHandler[UpdateGradeCommand, UpdateGradeResult],
):
    """Update a grade and commit it."""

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
        request: UpdateGradeCommand,
    ) -> UpdateGradeResult:
        """Update an existing grade unless its study year is read-only."""
        study_year = await self._study_years.get_by_code(request.study_year_code)
        if study_year is None:
            raise StudyYearNotFoundError(request.study_year_code)
        study_year.ensure_can_be_modified()

        catechist_ids = _assigned_catechist_ids(request)
        found = await self._catechists.get_many_by_ids(catechist_ids)
        active_by_id = {
            catechist.id: catechist for catechist in found if catechist.is_active
        }
        for catechist_id in catechist_ids:
            if catechist_id not in active_by_id:
                raise GradeCatechistNotFoundError(catechist_id)

        async with self._unit_of_work:
            existing = await self._grades.get_by_code(request.grade_code)
            if existing is None or existing.study_year_id != study_year.id:
                raise GradeNotFoundError(request.grade_code)

            updated = existing.update_details(
                name=request.name,
                leader_catechist_id=request.leader_catechist_id,
                vice_leader_catechist_id=request.vice_leader_catechist_id,
                secretary_catechist_id=request.secretary_catechist_id,
                treasurer_catechist_id=request.treasurer_catechist_id,
                actor_code=self._actor.code,
            )
            await self._grades.update(updated)
            await self._unit_of_work.commit()

            actor_names = await resolve_actor_names(
                self._catechists,
                (updated.created_by, updated.updated_by),
            )
            catechist_names = {
                catechist.id: catechist.full_name for catechist in active_by_id.values()
            }
            return UpdateGradeResult(
                item=GradeView.from_entity(
                    updated,
                    catechist_names=catechist_names,
                    created_by_name=_name_for(actor_names, updated.created_by),
                    updated_by_name=_name_for(actor_names, updated.updated_by),
                ),
            )


def _assigned_catechist_ids(request: UpdateGradeCommand) -> list[uuid.UUID]:
    ids = [
        request.leader_catechist_id,
        request.vice_leader_catechist_id,
    ]
    if request.secretary_catechist_id is not None:
        ids.append(request.secretary_catechist_id)
    if request.treasurer_catechist_id is not None:
        ids.append(request.treasurer_catechist_id)
    return ids


def _name_for(names: dict[str, str], code: str | None) -> str | None:
    if code is None:
        return None
    return names.get(code)
