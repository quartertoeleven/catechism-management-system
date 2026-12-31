"""Handler for the list catechists query."""

import uuid
from collections import defaultdict
from collections.abc import Collection

from cqrs import RequestHandler
from domain.directory.catechist import Catechist
from domain.directory.repositories import CatechistRepository
from domain.master_data.repositories import StudyYearRepository
from domain.master_data.study_year import StudyYear
from domain.study_year.repositories import UnitRepository
from domain.study_year.unit import Unit

from application.directory.catechist_views import (
    CatechistUnitView,
    CatechistView,
)
from application.directory.queries.list_catechists.list_catechists_query import (
    ListCatechistsQuery,
    ListCatechistsResult,
)


class ListCatechistsQueryHandler(
    RequestHandler[ListCatechistsQuery, ListCatechistsResult],
):
    """Read a filtered page of catechists and their current units."""

    def __init__(
        self,
        catechists: CatechistRepository,
        study_years: StudyYearRepository,
        units: UnitRepository,
    ) -> None:
        self._catechists = catechists
        self._study_years = study_years
        self._units = units

    async def handle(
        self,
        request: ListCatechistsQuery,
    ) -> ListCatechistsResult:
        """Return one requested page of catechists."""
        study_year = (
            await self._study_years.get_by_code(request.study_year_code)
            if request.study_year_code
            else None
        )
        ids, exclude_ids = await self._apply_assignment_filter(
            study_year=study_year,
            assigned=request.assigned,
            ids=request.ids,
        )
        total = await self._catechists.count(
            include_inactive=request.include_inactive,
            is_active=request.is_active,
            query=request.query,
            ids=ids,
            exclude_ids=exclude_ids,
        )
        if total == 0:
            return ListCatechistsResult(
                items=[],
                total=0,
                page=request.page,
                page_size=request.page_size,
            )

        rows = await self._catechists.list(
            include_inactive=request.include_inactive,
            is_active=request.is_active,
            query=request.query,
            ids=ids,
            exclude_ids=exclude_ids,
            limit=request.page_size,
            offset=(request.page - 1) * request.page_size,
        )
        current_units = await self._units_by_catechist(
            rows,
            study_year=study_year,
        )
        return ListCatechistsResult(
            items=[
                CatechistView.from_entity(
                    row,
                    current_units=tuple(
                        CatechistUnitView.from_entity(unit)
                        for unit in current_units.get(row.id, ())
                    ),
                )
                for row in rows
            ],
            total=total,
            page=request.page,
            page_size=request.page_size,
        )

    async def _apply_assignment_filter(
        self,
        *,
        study_year: StudyYear | None,
        assigned: bool | None,
        ids: Collection[uuid.UUID] | None,
    ) -> tuple[Collection[uuid.UUID] | None, Collection[uuid.UUID] | None]:
        """Resolve assigned/unassigned filtering into id constraints."""
        if assigned is None:
            return ids, None

        assigned_ids = (
            await self._units.list_assigned_catechist_ids(
                study_year_id=study_year.id,
            )
            if study_year is not None
            else set()
        )
        if assigned:
            if ids is None:
                return assigned_ids, None
            return set(ids) & assigned_ids, None
        return ids, assigned_ids

    async def _units_by_catechist(
        self,
        catechists: list[Catechist],
        *,
        study_year: StudyYear | None,
    ) -> dict[uuid.UUID, tuple[Unit, ...]]:
        """Group selected study year unit assignments by catechist id."""
        if not catechists or study_year is None:
            return {}

        catechist_ids = {catechist.id for catechist in catechists}
        assigned_units = await self._units.list_assigned_in_study_year(
            catechist_ids=catechist_ids,
            study_year_id=study_year.id,
        )
        grouped: dict[uuid.UUID, list[Unit]] = defaultdict(list)
        for unit in assigned_units:
            for catechist_id in unit.catechist_ids:
                if catechist_id in catechist_ids:
                    grouped[catechist_id].append(unit)
        return {catechist_id: tuple(units) for catechist_id, units in grouped.items()}
