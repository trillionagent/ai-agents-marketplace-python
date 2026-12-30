"""The client. It knows the host, the auth headers and the three endpoint paths, and nothing else:
responses are returned exactly as the API sends them, so new fields appear without a release."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable, Dict, List, Optional

from .errors import (
    AuthenticationError,
    ConnectionFailed,
    MarketplaceError,
    RateLimitError,
)

# The one place the host lives. All calls go through the RapidAPI listing:
# https://rapidapi.com/trillionagent/api/ai-agents-marketplace
API_HOST = "ai-agents-marketplace.p.rapidapi.com"

# The endpoints this client calls; tests/test_contract.py checks them against /openapi.json.
PATHS = {
    "search": "/api/search",
    "categories": "/api/categories",
    "roles": "/api/roles",
}

ENV_KEY = "AI_AGENTS_MARKETPLACE_API_KEY"

# transport(url, headers, timeout) -> (status, body bytes, response headers); raises OSError on network failure.
Transport = Callable[[str, Dict[str, str], float], "tuple[int, bytes, Dict[str, str]]"]


def _urllib_transport(url: str, headers: Dict[str, str], timeout: float):
    request = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, response.read(), dict(response.headers)
    except urllib.error.HTTPError as error:  # a status code is an answer, not a network failure
        return error.code, error.read(), dict(error.headers)


class Client:
    """Search the AI Agents Marketplace directory.

    >>> client = Client(api_key="YOUR_RAPIDAPI_KEY")      # or set AI_AGENTS_MARKETPLACE_API_KEY
    >>> client.search("customer support agent")
    >>> client.categories()
    >>> client.roles()
    """

    def __init__(self, api_key: Optional[str] = None, *, timeout: float = 30.0,
                 transport: Optional[Transport] = None):
        key = api_key or os.environ.get(ENV_KEY)
        if not key:
            raise ValueError(f"An API key is required: pass api_key=... or set {ENV_KEY}.")
        self._key = key
        self.timeout = timeout
        self._transport = transport or _urllib_transport

    def __repr__(self) -> str:  # never show the key
        return f"Client(host={API_HOST!r})"

    def search(self, query: str) -> List[Dict[str, Any]]:
        """Natural-language search; returns up to 10 matching agents."""
        if not isinstance(query, str) or not query.strip():
            raise ValueError("query must be a non-empty string")
        return self._get(PATHS["search"], {"query": query.strip()})

    def categories(self) -> List[str]:
        """Every category in the directory."""
        return self._get(PATHS["categories"])

    def roles(self) -> List[str]:
        """Every role in the directory."""
        return self._get(PATHS["roles"])

    def _get(self, path: str, params: Optional[Dict[str, str]] = None) -> Any:
        from . import __version__

        url = f"https://{API_HOST}{path}"
        if params:
            url += "?" + urllib.parse.urlencode(params)
        headers = {
            "X-RapidAPI-Key": self._key,
            "X-RapidAPI-Host": API_HOST,
            "Accept": "application/json",
            "User-Agent": f"ai-agents-marketplace-python/{__version__}",
        }
        try:
            status, body, response_headers = self._transport(url, headers, self.timeout)
        except OSError as error:  # URLError, timeouts and socket errors are all OSError
            raise ConnectionFailed(f"Could not reach the API: {error}") from None

        if 200 <= status < 300:
            try:
                return json.loads(body.decode("utf-8"))
            except ValueError:
                raise MarketplaceError("The API returned something that is not JSON", status) from None

        message = _error_message(body) or f"The API answered with HTTP {status}"
        if status in (401, 403):
            raise AuthenticationError(message, status)
        if status == 429:
            retry = {k.lower(): v for k, v in response_headers.items()}.get("retry-after")
            try:
                wait = float(retry) if retry is not None else None
            except ValueError:
                wait = None
            raise RateLimitError(message, status, wait)
        raise MarketplaceError(message, status)


def _error_message(body: bytes) -> str:
    try:
        data = json.loads(body.decode("utf-8"))
    except ValueError:
        return ""
    if isinstance(data, dict):
        for field in ("message", "error", "detail"):
            if isinstance(data.get(field), str):
                return data[field]
    return ""
