"""Handler for the list students query."""

from __future__ import annotations

from cqrs import RequestHandler
from domain.directory.repositories import StudentRepository

from application.directory.queries.list_students.list_students_query import (
    ListStudentsQuery,
    ListStudentsResult,
)
from application.directory.student_views import StudentView


class ListStudentsQueryHandler(
    RequestHandler[ListStudentsQuery, ListStudentsResult],
):
    """Read a filtered page of students."""

    def __init__(self, students: StudentRepository) -> None:
        self._students = students

    async def handle(
        self,
        request: ListStudentsQuery,
    ) -> ListStudentsResult:
        """Return one requested page of students."""
        total = await self._students.count(
            query=request.query,
            is_active=request.is_active,
            ids=request.ids,
        )
        if total == 0:
            return ListStudentsResult(
                items=[],
                total=0,
                page=request.page,
                page_size=request.page_size,
            )

        rows = await self._students.list(
            query=request.query,
            is_active=request.is_active,
            ids=request.ids,
            limit=request.page_size,
            offset=(request.page - 1) * request.page_size,
        )
        return ListStudentsResult(
            items=[StudentView.from_entity(row) for row in rows],
            total=total,
            page=request.page,
            page_size=request.page_size,
        )
