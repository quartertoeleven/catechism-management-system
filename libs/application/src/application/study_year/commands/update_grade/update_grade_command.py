"""Command updating a grade."""

import uuid

from cqrs import Request, Response

from application.study_year.grade_views import GradeView


class UpdateGradeResult(Response):
    """Grade updated by the command."""

    item: GradeView


class UpdateGradeCommand(Request[UpdateGradeResult]):
    """Ask to update an existing grade in a study year."""

    study_year_code: str
    grade_id: uuid.UUID
    name: str
    leader_catechist_id: uuid.UUID
    vice_leader_catechist_id: uuid.UUID
    secretary_catechist_id: uuid.UUID | None = None
    treasurer_catechist_id: uuid.UUID | None = None
