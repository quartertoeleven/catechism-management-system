"""Command updating a unit."""

import uuid

from cqrs import Request, Response

from application.study_year.unit_views import UnitView


class UpdateUnitResult(Response):
    """Unit updated by the command."""

    item: UnitView


class UpdateUnitCommand(Request[UpdateUnitResult]):
    """Ask to update an existing unit."""

    study_year_code: str
    grade_code: str
    unit_code: str
    name: str
    catechist_ids: list[uuid.UUID]
