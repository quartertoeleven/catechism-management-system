"""Request model for updating a contact type."""

from application.master_data.contact_type_fields import ContactTypeDetailsFields


class UpdateContactTypeRequest(ContactTypeDetailsFields):
    """Payload updating a contact type."""
