"""Command deleting a unit."""

from cqrs import Request


class DeleteUnitCommand(Request[None]):
    """Ask to delete an existing unit."""

    study_year_code: str
    unit_code: str
