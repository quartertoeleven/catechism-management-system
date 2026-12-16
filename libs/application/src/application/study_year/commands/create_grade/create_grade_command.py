"""Command creating a grade."""

import uuid

from cqrs import Request, Response

from application.study_year.grade_views import GradeView


class CreateGradeResult(Response):
    """Grade created by the command."""

    item: GradeView


class CreateGradeCommand(Request[CreateGradeResult]):
    """Ask to create a new grade in a study year."""

    study_year_code: str
    code: str
    name: str
    leader_catechist_id: uuid.UUID
    vice_leader_catechist_id: uuid.UUID
    secretary_catechist_id: uuid.UUID | None = None
    treasurer_catechist_id: uuid.UUID | None = None
