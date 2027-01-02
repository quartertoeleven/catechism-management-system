"""Handler for the create catechist command."""

import uuid
from datetime import UTC, datetime

from cqrs import RequestHandler
from domain.directory.catechist import (
    Catechist,
    validate_catechist_code,
    validate_patron_saint_day,
)
from domain.directory.errors import (
    CatechistCodeAlreadyExistsError,
    CatechistNotFoundError,
)
from domain.directory.repositories import CatechistRepository
from domain.master_data import (
    CatechistTitleNotFoundError,
    CatechistTitleRepository,
)

from application.common.audit import CurrentActor
from application.common.unit_of_work import UnitOfWork
from application.directory.catechist_views import CatechistProfileView
from application.directory.commands.create_catechist.create_catechist_command import (
    CreateCatechistCommand,
    CreateCatechistResult,
)


class CreateCatechistCommandHandler(
    RequestHandler[CreateCatechistCommand, CreateCatechistResult],
):
    """Create an active catechist and commit it."""

    def __init__(
        self,
        catechists: CatechistRepository,
        catechist_titles: CatechistTitleRepository,
        actor: CurrentActor,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._catechists = catechists
        self._catechist_titles = catechist_titles
        self._actor = actor
        self._unit_of_work = unit_of_work

    async def handle(
        self,
        request: CreateCatechistCommand,
    ) -> CreateCatechistResult:
        """Validate references and persist a new catechist."""
        validate_catechist_code(request.code)
        validate_patron_saint_day(
            request.patron_saint_day,
            request.patron_saint_month,
        )

        async with self._unit_of_work:
            existing = await self._catechists.get_by_code_including_deleted(
                request.code
            )
            if existing is not None:
                raise CatechistCodeAlreadyExistsError(request.code)

            title = await self._catechist_titles.get_by_code(request.title_code)
            if title is None:
                raise CatechistTitleNotFoundError(request.title_code)

            at = datetime.now(UTC)
            catechist = Catechist(
                id=uuid.uuid7(),
                is_active=True,
                is_deleted=False,
                created_at=at,
                updated_at=at,
                created_by=self._actor.code,
                updated_by=self._actor.code,
                code=request.code,
                title_id=title.id,
                title_code=title.code,
                title_name=title.name,
                saint_name=request.saint_name,
                first_name=request.first_name,
                middle_name=request.middle_name,
                last_name=request.last_name,
                gender=request.gender,
                date_of_birth=request.date_of_birth,
                patron_saint_day=request.patron_saint_day,
                patron_saint_month=request.patron_saint_month,
                contacts=(),
                has_avatar=False,
            )

            await self._catechists.add(catechist)
            await self._unit_of_work.commit()

            reloaded = await self._catechists.get_by_code(request.code)
            if reloaded is None:
                raise CatechistNotFoundError(request.code)
            return CreateCatechistResult(
                item=CatechistProfileView.from_entity(reloaded),
            )
