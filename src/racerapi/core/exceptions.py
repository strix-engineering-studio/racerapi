"""Stable domain exception contract exposed by RacerAPI."""

from __future__ import annotations


class DomainError(Exception):
    """Base exception for expected application and business-rule failures."""

    code = "domain_error"
    status_code = 400

    def __init__(self, message: str) -> None:
        super().__init__(message)


class NotFoundError(DomainError):
    """Raised when a requested resource does not exist."""

    code = "not_found"
    status_code = 404


class ConflictError(DomainError):
    """Raised when an operation conflicts with the current resource state."""

    code = "conflict"
    status_code = 409


class ValidationError(DomainError):
    """Raised when application-level business validation fails."""

    code = "validation_error"
    status_code = 422
