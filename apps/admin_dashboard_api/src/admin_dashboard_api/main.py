"""Admin dashboard REST API application."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Final

from application.common.audit import (
    ActorCatechistNotFoundError,
    CurrentActorMissingError,
)
from dishka import AsyncContainer
from dishka.integrations.fastapi import setup_dishka
from fastapi import APIRouter, FastAPI, Request, status
from fastapi.responses import JSONResponse

from admin_dashboard_api.container import create_container
from admin_dashboard_api.controllers import (
    auth_router,
    catechist_router,
    contact_type_router,
    general_schedule_router,
    grade_router,
    grade_schedule_router,
    health_router,
    master_data_router,
    parent_guardian_router,
    student_router,
    unit_router,
)
from admin_dashboard_api.dependencies import UNAUTHENTICATED_DETAIL

API_TITLE: Final[str] = "Admin Dashboard API"
API_VERSION: Final[str] = "0.1.0"
API_PREFIX: Final[str] = "/api"


async def _unauthorized_handler(
    _request: Request,
    _error: Exception,
) -> JSONResponse:
    """Return 401 when the request has no usable authenticated actor."""
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"detail": UNAUTHENTICATED_DETAIL},
    )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Release the dependency injection container when the app stops."""
    yield
    container: AsyncContainer = app.state.dishka_container
    await container.close()


def create_app() -> FastAPI:
    """Build the Admin Dashboard API application."""
    app = FastAPI(title=API_TITLE, version=API_VERSION, lifespan=lifespan)
    setup_dishka(create_container(), app)

    app.add_exception_handler(CurrentActorMissingError, _unauthorized_handler)
    app.add_exception_handler(
        ActorCatechistNotFoundError,
        _unauthorized_handler,
    )

    api_router = APIRouter(prefix=API_PREFIX)
    api_router.include_router(health_router)
    api_router.include_router(auth_router)
    api_router.include_router(catechist_router)
    api_router.include_router(contact_type_router)
    api_router.include_router(general_schedule_router)
    api_router.include_router(grade_router)
    api_router.include_router(grade_schedule_router)
    api_router.include_router(master_data_router)
    api_router.include_router(parent_guardian_router)
    api_router.include_router(student_router)
    api_router.include_router(unit_router)
    app.include_router(api_router)
    return app


app = create_app()
