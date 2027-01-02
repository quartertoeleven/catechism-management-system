"""Mapping helpers for directory ORM rows."""

from __future__ import annotations

from domain.directory.contact import Contact as ContactEntity
from domain.directory.parent_guardian import ParentGuardian as ParentGuardianEntity
from domain.master_data.contact_type import ContactType as ContactTypeEntity

from infrastructure.persistence.directory.contact import Contact
from infrastructure.persistence.directory.parent_guardian import ParentGuardian
from infrastructure.persistence.master_data.contact_type import ContactType


def to_contact_entity(row: Contact) -> ContactEntity:
    """Map a contact ORM row and its loaded contact type to a domain entity."""
    contact_type = (
        to_contact_type_entity(row.contact_type)
        if row.contact_type is not None
        else None
    )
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


def to_parent_guardian_entity(row: ParentGuardian) -> ParentGuardianEntity:
    """Map a parent guardian ORM row and its loaded contacts to a domain entity."""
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
    return ParentGuardianEntity(
        id=row.id,
        saint_name=row.saint_name,
        full_name=row.full_name,
        job=row.job,
        note=row.note,
        contacts=contacts,
        is_active=row.is_active,
        is_deleted=row.is_deleted,
        created_at=row.created_at,
        updated_at=row.updated_at,
        created_by=row.created_by,
        updated_by=row.updated_by,
    )


def to_contact_type_entity(row: ContactType) -> ContactTypeEntity:
    """Map a contact type ORM row to a domain entity."""
    return ContactTypeEntity(
        id=row.id,
        code=row.code,
        name=row.name,
        icon_name=row.icon_name,
        is_system=row.is_system,
        is_active=row.is_active,
        is_deleted=row.is_deleted,
        created_at=row.created_at,
        updated_at=row.updated_at,
        created_by=row.created_by,
        updated_by=row.updated_by,
    )
