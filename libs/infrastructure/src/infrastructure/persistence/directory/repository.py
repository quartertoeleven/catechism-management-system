"""SQLAlchemy implementation of the catechist repository."""

from __future__ import annotations

import uuid
from collections.abc import Collection

from domain.directory.catechist import Catechist as CatechistEntity
from domain.directory.contact import Contact as ContactEntity
from domain.directory.enums import Gender
from domain.directory.errors import (
    CatechistCodeAlreadyExistsError,
    CatechistNotFoundError,
)
from domain.master_data.contact_type import ContactType as ContactTypeEntity
from sqlalchemy import ColumnElement, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from infrastructure.persistence.directory.catechist import Catechist
from infrastructure.persistence.directory.contact import Contact
from infrastructure.persistence.master_data.contact_type import (
    ContactType as ContactTypeRow,
)


class SqlAlchemyCatechistRepository:
    """Read and write catechists in PostgreSQL."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, catechist_id: uuid.UUID) -> CatechistEntity | None:
        """Return the catechist with the given id, if any."""
        row = await self._session.scalar(
            select(Catechist)
            .options(selectinload(Catechist.title))
            .where(Catechist.id == catechist_id)
        )
        if row is None or row.is_deleted:
            return None
        return _to_entity(row)

    async def get_by_code(self, code: str) -> CatechistEntity | None:
        """Return the non-deleted catechist with the given code and contacts."""
        record = (
            await self._session.execute(
                select(Catechist, Catechist.avatar_data.is_not(None))
                .options(
                    selectinload(Catechist.title),
                    selectinload(Catechist.contacts).selectinload(Contact.contact_type),
                )
                .where(Catechist.code == code)
            )
        ).first()
        if record is None:
            return None
        row, has_avatar = record
        if row.is_deleted:
            return None
        return _to_entity(row, include_contacts=True, has_avatar=has_avatar)

    async def get_by_code_including_deleted(
        self,
        code: str,
    ) -> CatechistEntity | None:
        """Return the catechist with the given code, including deleted rows."""
        row = await self._session.scalar(
            select(Catechist)
            .options(selectinload(Catechist.title))
            .where(Catechist.code == code)
        )
        if row is None:
            return None
        return _to_entity(row)

    async def get_many_by_ids(
        self,
        catechist_ids: Collection[uuid.UUID],
    ) -> list[CatechistEntity]:
        """Return catechists matching the given ids."""
        if not catechist_ids:
            return []

        rows = await self._session.scalars(
            select(Catechist)
            .options(selectinload(Catechist.title))
            .where(
                Catechist.id.in_(catechist_ids),
                Catechist.is_deleted.is_(False),
            )
        )
        return [_to_entity(row) for row in rows]

    async def get_many_by_codes(
        self,
        codes: Collection[str],
    ) -> list[CatechistEntity]:
        """Return catechists matching the given codes."""
        if not codes:
            return []

        rows = await self._session.scalars(
            select(Catechist)
            .options(selectinload(Catechist.title))
            .where(
                Catechist.code.in_(codes),
                Catechist.is_deleted.is_(False),
            )
        )
        return [_to_entity(row) for row in rows]

    async def list(
        self,
        *,
        include_inactive: bool = False,
        is_active: bool | None = None,
        query: str | None = None,
        ids: Collection[uuid.UUID] | None = None,
        exclude_ids: Collection[uuid.UUID] | None = None,
        limit: int,
        offset: int = 0,
    ) -> list[CatechistEntity]:
        """Return one filtered page ordered by last, middle and first name."""
        conditions = _filter_conditions(
            include_inactive=include_inactive,
            is_active=is_active,
            query=query,
            ids=ids,
            exclude_ids=exclude_ids,
        )
        if conditions is None:
            return []
        statement = (
            select(Catechist)
            .options(selectinload(Catechist.title))
            .where(*conditions)
            .order_by(
                Catechist.last_name,
                Catechist.middle_name,
                Catechist.first_name,
                Catechist.code,
            )
            .limit(limit)
            .offset(offset)
        )
        rows = await self._session.scalars(statement)
        return [_to_entity(row) for row in rows]

    async def count(
        self,
        *,
        include_inactive: bool = False,
        is_active: bool | None = None,
        query: str | None = None,
        ids: Collection[uuid.UUID] | None = None,
        exclude_ids: Collection[uuid.UUID] | None = None,
    ) -> int:
        """Return the number of catechists matching the filters."""
        conditions = _filter_conditions(
            include_inactive=include_inactive,
            is_active=is_active,
            query=query,
            ids=ids,
            exclude_ids=exclude_ids,
        )
        if conditions is None:
            return 0
        statement = select(func.count()).select_from(Catechist).where(*conditions)
        return await self._session.scalar(statement) or 0

    async def add(self, entity: CatechistEntity) -> None:
        """Add a newly created catechist to the collection."""
        row = Catechist(
            id=entity.id,
            code=entity.code,
            title_id=entity.title_id,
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
            baptism_date=entity.baptism_date,
            confirmation_date=entity.confirmation_date,
            catechism_graduation_date=entity.catechism_graduation_date,
            catechist_promise_date=entity.catechist_promise_date,
            avatar_data=entity.avatar_data,
            is_active=entity.is_active,
            is_deleted=entity.is_deleted,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
        )

        try:
            async with self._session.begin_nested():
                self._session.add(row)
                await self._session.flush()
        except IntegrityError as error:
            raise CatechistCodeAlreadyExistsError(entity.code) from error

    async def update(self, entity: CatechistEntity) -> None:
        """Persist scalar changes made to an existing catechist."""
        row = await self._load(entity.id)
        _apply_scalar_fields(row, entity)
        await self._session.flush()

    async def update_profile(self, entity: CatechistEntity) -> None:
        """Persist profile fields and reconcile the catechist's contacts."""
        row = await self._load(entity.id)
        _apply_scalar_fields(row, entity)

        existing_rows = list(
            await self._session.scalars(
                select(Contact).where(
                    Contact.catechist_id == entity.id,
                    Contact.is_deleted.is_(False),
                )
            )
        )
        existing_by_id = {contact.id: contact for contact in existing_rows}
        incoming_ids = {contact.id for contact in entity.contacts}

        for contact_row in existing_rows:
            contact_row.is_primary = False
            if contact_row.id not in incoming_ids:
                contact_row.is_deleted = True
                contact_row.updated_at = entity.updated_at
                contact_row.updated_by = entity.updated_by

        # Clear current primaries before assigning a possibly different one to
        # satisfy the partial unique index during the flush.
        await self._session.flush()

        for contact in entity.contacts:
            contact_row = existing_by_id.get(contact.id)
            if contact_row is None:
                self._session.add(
                    Contact(
                        id=contact.id,
                        catechist_id=entity.id,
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
                )
                continue
            contact_row.contact_type_id = contact.contact_type_id
            contact_row.value = contact.value
            contact_row.is_primary = contact.is_primary
            contact_row.note = contact.note
            contact_row.updated_at = contact.updated_at
            contact_row.updated_by = contact.updated_by

        await self._session.flush()

    async def get_avatar_by_code(self, code: str) -> bytes | None:
        """Return stored avatar bytes for the non-deleted catechist, if any."""
        return await self._session.scalar(
            select(Catechist.avatar_data).where(
                Catechist.code == code,
                Catechist.is_deleted.is_(False),
            )
        )

    async def update_avatar(self, entity: CatechistEntity) -> None:
        """Persist avatar bytes and audit metadata."""
        row = await self._load(entity.id)
        row.avatar_data = entity.avatar_data
        row.updated_at = entity.updated_at
        row.updated_by = entity.updated_by
        await self._session.flush()

    async def _load(self, catechist_id: uuid.UUID) -> Catechist:
        row = await self._session.get(Catechist, catechist_id)
        if row is None or row.is_deleted:
            raise CatechistNotFoundError(catechist_id)
        return row


def _apply_scalar_fields(row: Catechist, entity: CatechistEntity) -> None:
    row.code = entity.code
    row.title_id = entity.title_id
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
    row.baptism_date = entity.baptism_date
    row.confirmation_date = entity.confirmation_date
    row.catechism_graduation_date = entity.catechism_graduation_date
    row.catechist_promise_date = entity.catechist_promise_date
    row.is_active = entity.is_active
    row.updated_at = entity.updated_at
    row.updated_by = entity.updated_by


def _filter_conditions(
    *,
    include_inactive: bool,
    is_active: bool | None,
    query: str | None,
    ids: Collection[uuid.UUID] | None,
    exclude_ids: Collection[uuid.UUID] | None,
) -> list[ColumnElement[bool]] | None:
    conditions: list[ColumnElement[bool]] = [Catechist.is_deleted.is_(False)]
    if is_active is not None:
        conditions.append(Catechist.is_active.is_(is_active))
    elif not include_inactive:
        conditions.append(Catechist.is_active.is_(True))
    if ids is not None:
        if not ids:
            return None
        conditions.append(Catechist.id.in_(ids))
    if exclude_ids:
        conditions.append(Catechist.id.not_in(exclude_ids))
    if query is not None:
        term = query.strip()
        if term:
            pattern = f"%{_escape_like(term)}%"
            full_name = func.unaccent(
                func.concat_ws(
                    " ",
                    Catechist.last_name,
                    Catechist.middle_name,
                    Catechist.first_name,
                )
            )
            conditions.append(
                or_(
                    Catechist.code.ilike(pattern, escape="\\"),
                    full_name.ilike(
                        func.unaccent(pattern),
                        escape="\\",
                    ),
                )
            )
    return conditions


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _to_entity(
    row: Catechist,
    *,
    include_contacts: bool = False,
    has_avatar: bool = False,
) -> CatechistEntity:
    contacts: tuple[ContactEntity, ...] = ()
    if include_contacts:
        active_contacts = [
            contact for contact in row.contacts if not contact.is_deleted
        ]
        active_contacts.sort(
            key=lambda contact: (
                not contact.is_primary,
                contact.created_at,
                contact.id,
            )
        )
        contacts = tuple(_to_contact_entity(contact) for contact in active_contacts)

    return CatechistEntity(
        id=row.id,
        code=row.code,
        saint_name=row.saint_name,
        first_name=row.first_name,
        middle_name=row.middle_name,
        last_name=row.last_name,
        gender=Gender(row.gender),
        title_id=row.title_id,
        title_code=row.title.code,
        title_name=row.title.name,
        date_of_birth=row.date_of_birth,
        patron_saint_day=row.patron_saint_day,
        patron_saint_month=row.patron_saint_month,
        address1=row.address1,
        address2=row.address2,
        baptism_date=row.baptism_date,
        confirmation_date=row.confirmation_date,
        catechism_graduation_date=row.catechism_graduation_date,
        catechist_promise_date=row.catechist_promise_date,
        has_avatar=has_avatar,
        contacts=contacts,
        is_active=row.is_active,
        is_deleted=row.is_deleted,
        created_at=row.created_at,
        updated_at=row.updated_at,
        created_by=row.created_by,
        updated_by=row.updated_by,
    )


def _to_contact_entity(row: Contact) -> ContactEntity:
    contact_type = _to_contact_type_entity(row.contact_type)
    return ContactEntity(
        id=row.id,
        catechist_id=row.catechist_id,
        student_id=row.student_id,
        parent_guardian_id=row.parent_guardian_id,
        contact_type_id=row.contact_type_id,
        value=row.value,
        is_primary=row.is_primary,
        note=row.note,
        contact_type=contact_type,
        is_active=row.is_active,
        is_deleted=row.is_deleted,
        created_at=row.created_at,
        updated_at=row.updated_at,
        created_by=row.created_by,
        updated_by=row.updated_by,
    )


def _to_contact_type_entity(row: ContactTypeRow) -> ContactTypeEntity:
    contact_type = row
    return ContactTypeEntity(
        id=contact_type.id,
        code=contact_type.code,
        name=contact_type.name,
        icon_name=contact_type.icon_name,
        is_system=contact_type.is_system,
        is_active=contact_type.is_active,
        is_deleted=contact_type.is_deleted,
        created_at=contact_type.created_at,
        updated_at=contact_type.updated_at,
        created_by=contact_type.created_by,
        updated_by=contact_type.updated_by,
    )
