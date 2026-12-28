"""Command restoring a soft-deleted unit."""

from cqrs import Request, Response

from application.study_year.unit_views import UnitView


class RestoreUnitResult(Response):
    """Unit restored by the command."""

    item: UnitView


class RestoreUnitCommand(Request[RestoreUnitResult]):
    """Ask to restore a soft-deleted unit."""

    study_year_code: str
    grade_code: str
    unit_code: str
