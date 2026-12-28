"""Command creating a unit."""

import uuid

from cqrs import Request, Response

from application.study_year.unit_views import UnitView


class CreateUnitResult(Response):
    """Unit created by the command."""

    item: UnitView


class CreateUnitCommand(Request[CreateUnitResult]):
    """Ask to create a new unit under a grade."""

    study_year_code: str
    grade_code: str
    code: str
    name: str
    catechist_ids: list[uuid.UUID]
