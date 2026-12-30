"""Python client for the AI Agents Marketplace API (https://trillionagent.com/)."""
from .client import API_HOST, PATHS, Client
from .errors import (
    AuthenticationError,
    ConnectionFailed,
    MarketplaceError,
    RateLimitError,
)

__version__ = "0.1.0"
__all__ = [
    "API_HOST",
    "PATHS",
    "Client",
    "MarketplaceError",
    "AuthenticationError",
    "RateLimitError",
    "ConnectionFailed",
    "__version__",
]
