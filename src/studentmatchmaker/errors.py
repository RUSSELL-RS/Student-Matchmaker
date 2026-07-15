"""Typed application errors shared across layers."""


class AppError(Exception):
    """Base class for all application errors."""


class ValidationError(AppError):
    """Raised when user-supplied data fails validation."""


class NotFoundError(AppError):
    """Raised when a requested record does not exist."""


class DuplicateError(AppError):
    """Raised when a uniqueness constraint is violated (e.g. duplicate email)."""


class PersistenceError(AppError):
    """Raised when a database operation fails unexpectedly."""
