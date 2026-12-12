"""Application dependency injection container."""

from application.common.audit import CurrentActor, CurrentActorMissingError
from application.cqrs import ApplicationProvider, RequestMediatorProvider
from dishka import AsyncContainer, Provider, Scope, make_async_container, provide
from dishka.integrations.fastapi import FastapiProvider
from fastapi import Request
from infrastructure.persistence.provider import PersistenceProvider
from infrastructure.security.provider import SecurityProvider

from admin_dashboard_api.dependencies import CURRENT_ACTOR_STATE_KEY


class CurrentActorProvider(Provider):
    """Provide the request actor resolved by the authentication dependency."""

    @provide(scope=Scope.REQUEST)
    def current_actor(self, request: Request) -> CurrentActor:
        """Return the actor stored on the request by ``require_session``."""
        actor = getattr(request.state, CURRENT_ACTOR_STATE_KEY, None)
        if not isinstance(actor, CurrentActor):
            raise CurrentActorMissingError()
        return actor


def create_container() -> AsyncContainer:
    """Build the application dependency injection container."""
    return make_async_container(
        ApplicationProvider(),
        RequestMediatorProvider(),
        PersistenceProvider(),
        SecurityProvider(),
        CurrentActorProvider(),
        FastapiProvider(),
    )
