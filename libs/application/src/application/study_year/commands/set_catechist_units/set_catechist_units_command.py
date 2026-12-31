"""Command replacing a catechist's unit assignments."""

import uuid

from cqrs import Request


class SetCatechistUnitsCommand(Request[None]):
    """Ask to replace a catechist's unit assignments in a study year."""

    study_year_code: str
    catechist_id: uuid.UUID
    unit_ids: list[uuid.UUID]
