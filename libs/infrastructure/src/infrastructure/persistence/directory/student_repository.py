"""SQLAlchemy implementation of the student repository."""

from __future__ import annotations

import uuid
from collections.abc import Collection
from datetime import datetime

from domain.directory.contact import Contact as ContactEntity
from domain.directory.errors import StudentNotFoundError
from domain.directory.student import Student as StudentEntity
from domain.directory.student_parent_guardian import (
    StudentParentGuardian as StudentParentGuardianEntity,
)
from domain.master_data.parent_guardian_relation import (
    ParentGuardianRelation as ParentGuardianRelationEntity,
)
from sqlalchemy import ColumnElement, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from infrastructure.persistence.directory.contact import Contact
from infrastructure.persistence.directory.mapping import (
    to_contact_entity,
    to_parent_guardian_entity,
)
from infrastructure.persistence.directory.parent_guardian import ParentGuardian
from infrastructure.persistence.directory.student import Student
from infrastructure.persistence.directory.student_parent_guardian import (
    StudentParentGuardian,
)
from infrastructure.persistence.master_data.parent_guardian_relation import (
    ParentGuardianRelation,
)


class SqlAlchemyStudentRepository:
    """Read and write students in PostgreSQL."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, student_id: uuid.UUID) -> StudentEntity | None:
        """Return the student with the given id, if any."""
        row = await self._session.scalar(
            select(Student)
            .options(*_student_load_options())
            .where(Student.id == student_id)
        )
        if row is None or row.is_deleted:
            return None
        return _to_entity(row)

    async def get_by_code(self, code: str) -> StudentEntity | None:
        """Return the non-deleted student with the given code, if any."""
        row = await self._session.scalar(
            select(Student)
            .options(*_student_load_options())
            .where(Student.code == code)
        )
        if row is None or row.is_deleted:
            return None
        return _to_entity(row)

    async def list(
        self,
        *,
        query: str | None = None,
        is_active: bool | None = None,
        ids: Collection[uuid.UUID] | None = None,
        limit: int,
        offset: int = 0,
    ) -> list[StudentEntity]:
        """Return one filtered page ordered by last, middle and first name."""
        conditions = _filter_conditions(
            query=query,
            is_active=is_active,
            ids=ids,
        )
        if conditions is None:
            return []
        statement = (
            select(Student)
            .options(*_student_load_options())
            .where(*conditions)
            .order_by(
                Student.last_name,
                Student.middle_name,
                Student.first_name,
                Student.code,
            )
            .limit(limit)
            .offset(offset)
        )
        rows = await self._session.scalars(statement)
        return [_to_entity(row) for row in rows]

    async def count(
        self,
        *,
        query: str | None = None,
        is_active: bool | None = None,
        ids: Collection[uuid.UUID] | None = None,
    ) -> int:
        """Return the number of students matching the filters."""
        conditions = _filter_conditions(
            query=query,
            is_active=is_active,
            ids=ids,
        )
        if conditions is None:
            return 0
        statement = select(func.count()).select_from(Student).where(*conditions)
        return await self._session.scalar(statement) or 0

    async def list_by_parent_guardian(
        self,
        parent_guardian_id: uuid.UUID,
    ) -> list[StudentEntity]:
        """Return non-deleted students linked to the parent guardian."""
        linked_student_ids = select(StudentParentGuardian.student_id).where(
            StudentParentGuardian.parent_guardian_id == parent_guardian_id,
            StudentParentGuardian.is_deleted.is_(False),
        )
        statement = (
            select(Student)
            .options(*_student_load_options())
            .where(
                Student.is_deleted.is_(False),
                Student.id.in_(linked_student_ids),
            )
            .order_by(
                Student.last_name,
                Student.middle_name,
                Student.first_name,
                Student.code,
            )
        )
        rows = await self._session.scalars(statement)
        return [_to_entity(row) for row in rows]

    async def add(self, entity: StudentEntity) -> None:
        """Add a newly created student with contacts and parent guardian links."""
        row = Student(
            id=entity.id,
            code=entity.code,
            saint_name=entity.saint_name,
            first_name=entity.first_name,
            middle_name=entity.middle_name,
            last_name=entity.last_name,
            gender=entity.gender,
            date_of_birth=entity.date_of_birth,
            patron_saint_day=entity.patron_saint_day,
            patron_saint_month=entity.patron_saint_month,
            address1=entity.address1,
            address2=entity.address2,
            parish=entity.parish,
            parish_zone=entity.parish_zone,
            parish_sub_zone=entity.parish_sub_zone,
            is_active=entity.is_active,
            is_deleted=entity.is_deleted,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
        )
        self._session.add(row)
        for contact in entity.contacts:
            self._session.add(_contact_row(contact, student_id=entity.id))
        for link in entity.parent_guardians:
            self._session.add(_link_row(link, student_id=entity.id))
        await self._session.flush()

    async def update(self, entity: StudentEntity) -> None:
        """Persist profile fields, contacts, and parent guardian links."""
        row = await self._load(entity.id)
        _apply_scalar_fields(row, entity)
        await self._reconcile_contacts(
            entity.id,
            entity.contacts,
            updated_at=entity.updated_at,
            updated_by=entity.updated_by,
        )
        await self._reconcile_parent_guardians(
            entity.id,
            entity.parent_guardians,
            updated_at=entity.updated_at,
            updated_by=entity.updated_by,
        )
        await self._session.flush()

    async def _load(self, student_id: uuid.UUID) -> Student:
        row = await self._session.get(Student, student_id)
        if row is None or row.is_deleted:
            raise StudentNotFoundError(student_id)
        return row

    async def _reconcile_contacts(
        self,
        student_id: uuid.UUID,
        contacts: tuple[ContactEntity, ...],
        *,
        updated_at: datetime,
        updated_by: str | None,
    ) -> None:
        existing_rows = list(
            await self._session.scalars(
                select(Contact).where(
                    Contact.student_id == student_id,
                    Contact.is_deleted.is_(False),
                )
            )
        )
        existing_by_id = {contact.id: contact for contact in existing_rows}
        incoming_ids = {contact.id for contact in contacts}

        for contact_row in existing_rows:
            contact_row.is_primary = False
            if contact_row.id not in incoming_ids:
                contact_row.is_deleted = True
                contact_row.updated_at = updated_at
                contact_row.updated_by = updated_by

        # Clear current primaries before assigning a possibly different one to
        # satisfy the partial unique index during the flush.
        await self._session.flush()

        for contact in contacts:
            contact_row = existing_by_id.get(contact.id)
            if contact_row is None:
                self._session.add(_contact_row(contact, student_id=student_id))
                continue
            contact_row.contact_type_id = contact.contact_type_id
            contact_row.value = contact.value
            contact_row.is_primary = contact.is_primary
            contact_row.note = contact.note
            contact_row.updated_at = contact.updated_at
            contact_row.updated_by = contact.updated_by

        await self._session.flush()

    async def _reconcile_parent_guardians(
        self,
        student_id: uuid.UUID,
        links: tuple[StudentParentGuardianEntity, ...],
        *,
        updated_at: datetime,
        updated_by: str | None,
    ) -> None:
        existing_rows = list(
            await self._session.scalars(
                select(StudentParentGuardian).where(
                    StudentParentGuardian.student_id == student_id,
                    StudentParentGuardian.is_deleted.is_(False),
                )
            )
        )
        existing_by_id = {link.id: link for link in existing_rows}
        incoming_ids = {link.id for link in links}

        for link_row in existing_rows:
            if link_row.id not in incoming_ids:
                link_row.is_deleted = True
                link_row.updated_at = updated_at
                link_row.updated_by = updated_by

        for link in links:
            link_row = existing_by_id.get(link.id)
            if link_row is None:
                self._session.add(_link_row(link, student_id=student_id))
                continue
            link_row.parent_guardian_id = link.parent_guardian_id
            link_row.relation_id = link.relation_id
            link_row.updated_at = link.updated_at
            link_row.updated_by = link.updated_by

        await self._session.flush()


def _student_load_options() -> tuple:
    return (
        selectinload(Student.contacts).selectinload(Contact.contact_type),
        selectinload(Student.parent_guardians).selectinload(
            StudentParentGuardian.relation
        ),
        selectinload(Student.parent_guardians)
        .selectinload(StudentParentGuardian.parent_guardian)
        .selectinload(ParentGuardian.contacts)
        .selectinload(Contact.contact_type),
    )


def _filter_conditions(
    *,
    query: str | None,
    is_active: bool | None,
    ids: Collection[uuid.UUID] | None,
) -> list[ColumnElement[bool]] | None:
    conditions: list[ColumnElement[bool]] = [Student.is_deleted.is_(False)]
    if is_active is not None:
        conditions.append(Student.is_active.is_(is_active))
    if ids is not None:
        if not ids:
            return None
        conditions.append(Student.id.in_(ids))
    if query is not None:
        term = query.strip()
        if term:
            pattern = f"%{_escape_like(term)}%"
            full_name = func.unaccent(
                func.concat_ws(
                    " ",
                    Student.last_name,
                    Student.middle_name,
                    Student.first_name,
                )
            )
            conditions.append(
                or_(
                    Student.code.ilike(pattern, escape="\\"),
                    full_name.ilike(func.unaccent(pattern), escape="\\"),
                    func.unaccent(func.coalesce(Student.saint_name, "")).ilike(
                        func.unaccent(pattern),
                        escape="\\",
                    ),
                )
            )
    return conditions


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _apply_scalar_fields(row: Student, entity: StudentEntity) -> None:
    row.saint_name = entity.saint_name
    row.first_name = entity.first_name
    row.middle_name = entity.middle_name
    row.last_name = entity.last_name
    row.gender = entity.gender
    row.date_of_birth = entity.date_of_birth
    row.patron_saint_day = entity.patron_saint_day
    row.patron_saint_month = entity.patron_saint_month
    row.address1 = entity.address1
    row.address2 = entity.address2
    row.parish = entity.parish
    row.parish_zone = entity.parish_zone
    row.parish_sub_zone = entity.parish_sub_zone
    row.is_active = entity.is_active
    row.updated_at = entity.updated_at
    row.updated_by = entity.updated_by


def _contact_row(contact: ContactEntity, *, student_id: uuid.UUID) -> Contact:
    return Contact(
        id=contact.id,
        catechist_id=None,
        student_id=student_id,
        parent_guardian_id=None,
        contact_type_id=contact.contact_type_id,
        value=contact.value,
        is_primary=contact.is_primary,
        note=contact.note,
        is_active=contact.is_active,
        is_deleted=contact.is_deleted,
        created_at=contact.created_at,
        updated_at=contact.updated_at,
        created_by=contact.created_by,
        updated_by=contact.updated_by,
    )


def _link_row(
    link: StudentParentGuardianEntity,
    *,
    student_id: uuid.UUID,
) -> StudentParentGuardian:
    return StudentParentGuardian(
        id=link.id,
        student_id=student_id,
        parent_guardian_id=link.parent_guardian_id,
        relation_id=link.relation_id,
        is_active=link.is_active,
        is_deleted=link.is_deleted,
        created_at=link.created_at,
        updated_at=link.updated_at,
        created_by=link.created_by,
        updated_by=link.updated_by,
    )


def _to_entity(row: Student) -> StudentEntity:
    contacts = tuple(
        to_contact_entity(contact)
        for contact in sorted(
            (contact for contact in row.contacts if not contact.is_deleted),
            key=lambda contact: (
                not contact.is_primary,
                contact.created_at,
                contact.id,
            ),
        )
    )
    parent_guardians = tuple(
        _to_link_entity(link)
        for link in sorted(
            (link for link in row.parent_guardians if not link.is_deleted),
            key=lambda link: (link.created_at, link.id),
        )
    )
    return StudentEntity(
        id=row.id,
        code=row.code,
        saint_name=row.saint_name,
        first_name=row.first_name,
        middle_name=row.middle_name,
        last_name=row.last_name,
        gender=row.gender,
        date_of_birth=row.date_of_birth,
        patron_saint_day=row.patron_saint_day,
        patron_saint_month=row.patron_saint_month,
        address1=row.address1,
        address2=row.address2,
        parish=row.parish,
        parish_zone=row.parish_zone,
        parish_sub_zone=row.parish_sub_zone,
        contacts=contacts,
        parent_guardians=parent_guardians,
        is_active=row.is_active,
        is_deleted=row.is_deleted,
        created_at=row.created_at,
        updated_at=row.updated_at,
        created_by=row.created_by,
        updated_by=row.updated_by,
    )


def _to_link_entity(row: StudentParentGuardian) -> StudentParentGuardianEntity:
    relation = _to_relation_entity(row.relation) if row.relation is not None else None
    parent_guardian = (
        to_parent_guardian_entity(row.parent_guardian)
        if row.parent_guardian is not None
        else None
    )
    return StudentParentGuardianEntity(
        id=row.id,
        student_id=row.student_id,
        parent_guardian_id=row.parent_guardian_id,
        relation_id=row.relation_id,
        relation=relation,
        parent_guardian=parent_guardian,
        is_active=row.is_active,
        is_deleted=row.is_deleted,
        created_at=row.created_at,
        updated_at=row.updated_at,
        created_by=row.created_by,
        updated_by=row.updated_by,
    )


def _to_relation_entity(
    row: ParentGuardianRelation,
) -> ParentGuardianRelationEntity:
    return ParentGuardianRelationEntity(
        id=row.id,
        code=row.code,
        name=row.name,
        is_system=row.is_system,
        is_active=row.is_active,
        is_deleted=row.is_deleted,
        created_at=row.created_at,
        updated_at=row.updated_at,
        created_by=row.created_by,
        updated_by=row.updated_by,
    )
