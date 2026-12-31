"""Query fetching a catechist avatar."""

from cqrs import Request, Response


class GetCatechistAvatarResult(Response):
    """Avatar bytes returned by the query."""

    avatar_data: bytes


class GetCatechistAvatarQuery(Request[GetCatechistAvatarResult]):
    """Ask for one catechist avatar by code."""

    catechist_code: str
