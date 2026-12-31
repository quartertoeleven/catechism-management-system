"""Handler for the update catechist profile command."""

import uuid
from datetime import UTC, datetime

from cqrs import RequestHandler
from domain.directory.contact import Contact
from domain.directory.errors import (
    CatechistContactNotFoundError,
    CatechistNotFoundError,
    ContactTypeUnavailableError,
)
from domain.directory.repositories import CatechistRepository
from domain.master_data import (
    CatechistTitleNotFoundError,
    CatechistTitleRepository,
    ContactType,
    ContactTypeRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.directory.catechist_views import CatechistProfileView
from application.directory.commands.update_catechist_profile.update_catechist_profile_command import (
    UpdateCatechistProfileCommand,
    UpdateCatechistProfileResult,
)


class UpdateCatechistProfileCommandHandler(
    RequestHandler[UpdateCatechistProfileCommand, UpdateCatechistProfileResult],
):
    """Update a catechist profile and commit all sections atomically."""

    def __init__(
        self,
        catechists: CatechistRepository,
        catechist_titles: CatechistTitleRepository,
        contact_types: ContactTypeRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._catechists = catechists
        self._catechist_titles = catechist_titles
        self._contact_types = contact_types
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(
        self,
        request: UpdateCatechistProfileCommand,
    ) -> UpdateCatechistProfileResult:
        """Validate references and persist profile sections inside one unit."""
        async with self._unit_of_work:
            existing = await self._catechists.get_by_code(request.catechist_code)
            if existing is None:
                raise CatechistNotFoundError(request.catechist_code)

            title = await self._catechist_titles.get_by_code(
                request.personal.title_code
            )
            if title is None:
                raise CatechistTitleNotFoundError(request.personal.title_code)

            existing_contacts = {contact.id: contact for contact in existing.contacts}
            contact_types = await self._load_contact_types(request)

            at = datetime.now(UTC)
            contacts = self._build_contacts(
                existing_id=existing.id,
                existing_contacts=existing_contacts,
                contact_types=contact_types,
                request=request,
                at=at,
            )
            updated = existing.update_profile(
                title_id=title.id,
                title_code=title.code,
                title_name=title.name,
                saint_name=request.personal.saint_name,
                first_name=request.personal.first_name,
                middle_name=request.personal.middle_name,
                last_name=request.personal.last_name,
                gender=request.personal.gender,
                date_of_birth=request.personal.date_of_birth,
                patron_saint_day=request.personal.patron_saint_day,
                patron_saint_month=request.personal.patron_saint_month,
                address1=request.contact.address1,
                address2=request.contact.address2,
                baptism_date=request.sacraments.baptism_date,
                confirmation_date=request.sacraments.confirmation_date,
                catechism_graduation_date=(
                    request.sacraments.catechism_graduation_date
                ),
                catechist_promise_date=request.sacraments.catechist_promise_date,
                contacts=contacts,
                actor_code=self._actor.code,
                at=at,
            )
            await self._catechists.update_profile(updated)
            await self._unit_of_work.commit()

            reloaded = await self._catechists.get_by_code(request.catechist_code)
            if reloaded is None:
                raise CatechistNotFoundError(request.catechist_code)
            return UpdateCatechistProfileResult(
                item=CatechistProfileView.from_entity(reloaded),
            )

    async def _load_contact_types(
        self,
        request: UpdateCatechistProfileCommand,
    ) -> dict[uuid.UUID, ContactType]:
        requested_ids = {
            contact.contact_type_id for contact in request.contact.contacts
        }
        loaded: dict[uuid.UUID, ContactType] = {}
        for contact_type_id in requested_ids:
            contact_type = await self._contact_types.get(contact_type_id)
            if contact_type is None or not contact_type.is_active:
                raise ContactTypeUnavailableError(contact_type_id)
            loaded[contact_type_id] = contact_type
        return loaded

    def _build_contacts(
        self,
        *,
        existing_id: uuid.UUID,
        existing_contacts: dict[uuid.UUID, Contact],
        contact_types: dict[uuid.UUID, ContactType],
        request: UpdateCatechistProfileCommand,
        at: datetime,
    ) -> tuple[Contact, ...]:
        contacts: list[Contact] = []
        for item in request.contact.contacts:
            contact_type = contact_types[item.contact_type_id]
            if item.id is not None:
                current = existing_contacts.get(item.id)
                if current is None:
                    raise CatechistContactNotFoundError(item.id)
                contacts.append(
                    Contact(
                        id=current.id,
                        is_active=current.is_active,
                        is_deleted=False,
                        created_at=current.created_at,
                        updated_at=at,
                        created_by=current.created_by,
                        updated_by=self._actor.code,
                        catechist_id=existing_id,
                        contact_type_id=item.contact_type_id,
                        value=item.value,
                        is_primary=item.is_primary,
                        contact_type=contact_type,
                    )
                )
                continue
            contacts.append(
                Contact(
                    id=uuid.uuid7(),
                    is_active=True,
                    is_deleted=False,
                    created_at=at,
                    updated_at=at,
                    created_by=self._actor.code,
                    updated_by=self._actor.code,
                    catechist_id=existing_id,
                    contact_type_id=item.contact_type_id,
                    value=item.value,
                    is_primary=item.is_primary,
                    contact_type=contact_type,
                )
            )
        return tuple(contacts)
