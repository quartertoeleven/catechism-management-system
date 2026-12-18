"""Query listing catechists."""

import uuid

from cqrs import Request, Response

from application.directory.catechist_views import CatechistView


class ListCatechistsResult(Response):
    """Catechists returned by the list query."""

    items: list[CatechistView]


class ListCatechistsQuery(Request[ListCatechistsResult]):
    """Ask for every requested catechist."""

    include_inactive: bool = False
    query: str | None = None
    ids: list[uuid.UUID] | None = None
