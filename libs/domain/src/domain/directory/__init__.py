"""Directory domain: catechists, titles and their classifications."""

from domain.directory.catechist import Catechist
from domain.directory.contact import Contact
from domain.directory.enums import Gender
from domain.directory.errors import (
    AvatarTooLargeError,
    CatechistAvatarNotFoundError,
    CatechistContactNotFoundError,
    CatechistInactiveError,
    CatechistNotFoundError,
    ContactTypeUnavailableError,
    DuplicateCatechistContactError,
    InvalidAvatarImageError,
    InvalidContactPrimaryError,
    InvalidPatronSaintDayError,
)
from domain.directory.repositories import CatechistRepository

__all__ = [
    "AvatarTooLargeError",
    "Catechist",
    "CatechistAvatarNotFoundError",
    "CatechistContactNotFoundError",
    "CatechistInactiveError",
    "CatechistNotFoundError",
    "CatechistRepository",
    "Contact",
    "ContactTypeUnavailableError",
    "DuplicateCatechistContactError",
    "Gender",
    "InvalidAvatarImageError",
    "InvalidContactPrimaryError",
    "InvalidPatronSaintDayError",
]
