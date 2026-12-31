"""Query fetching a catechist profile."""

from cqrs import Request, Response

from application.directory.catechist_views import CatechistProfileView


class GetCatechistProfileResult(Response):
    """Catechist profile returned by the query."""

    item: CatechistProfileView


class GetCatechistProfileQuery(Request[GetCatechistProfileResult]):
    """Ask for one catechist profile by code."""

    catechist_code: str
