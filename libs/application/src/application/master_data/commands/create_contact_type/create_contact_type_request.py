"""Request model for creating a contact type."""

from application.master_data.contact_type_fields import (
    ContactTypeCodeFields,
    ContactTypeDetailsFields,
)


class CreateContactTypeRequest(
    ContactTypeCodeFields,
    ContactTypeDetailsFields,
):
    """Payload creating a contact type."""
