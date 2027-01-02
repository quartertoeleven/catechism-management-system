"""Command creating a catechist."""

from datetime import date

from cqrs import Request, Response
from domain.directory.enums import Gender

from application.directory.catechist_views import CatechistProfileView


class CreateCatechistResult(Response):
    """Catechist created by the command."""

    item: CatechistProfileView


class CreateCatechistCommand(Request[CreateCatechistResult]):
    """Ask to create a new catechist."""

    code: str
    title_code: str
    saint_name: str | None
    last_name: str
    middle_name: str | None
    first_name: str
    gender: Gender
    date_of_birth: date | None
    patron_saint_day: int | None
    patron_saint_month: int | None
