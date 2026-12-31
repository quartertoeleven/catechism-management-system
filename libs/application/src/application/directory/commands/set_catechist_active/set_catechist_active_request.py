"""Request model for setting a catechist's active state."""

from pydantic import BaseModel


class SetCatechistActiveRequest(BaseModel):
    """Payload setting a catechist active or inactive."""

    is_active: bool
