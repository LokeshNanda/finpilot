"""
Custom exception classes for FinPilot.

All exceptions inherit from FinPilotError for consistent error handling.
"""


class FinPilotError(Exception):
    """Base exception for all FinPilot errors."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class ParserError(FinPilotError):
    """Raised when PDF parsing fails (e.g., corrupt file, invalid format)."""

    pass


class UnsupportedBankError(FinPilotError):
    """Raised when the bank statement cannot be identified or is not supported."""

    pass


class NotFoundError(FinPilotError):
    """Raised when a requested resource does not exist."""

    pass
