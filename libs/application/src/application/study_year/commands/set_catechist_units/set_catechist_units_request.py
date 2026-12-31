"""Request model for replacing a catechist's unit assignments."""

import uuid

from pydantic import BaseModel


class SetCatechistUnitsRequest(BaseModel):
    """Payload replacing a catechist's unit assignments."""

    unit_ids: list[uuid.UUID]
