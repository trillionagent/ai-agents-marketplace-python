"""Exceptions raised by the client. Everything derives from MarketplaceError."""
from __future__ import annotations

from typing import Optional


class MarketplaceError(Exception):
    """The API answered with an error status, or the answer could not be understood."""

    def __init__(self, message: str, status: Optional[int] = None):
        super().__init__(message)
        self.message = message
        self.status = status


class AuthenticationError(MarketplaceError):
    """The API key was missing, wrong, or not subscribed to the API (HTTP 401 or 403)."""


class RateLimitError(MarketplaceError):
    """The plan's request limit was reached (HTTP 429)."""

    def __init__(self, message: str, status: Optional[int] = 429, retry_after: Optional[float] = None):
        super().__init__(message, status)
        self.retry_after = retry_after  # seconds, when the server said how long to wait


class ConnectionFailed(MarketplaceError):
    """The request never got an answer (network error or timeout)."""
