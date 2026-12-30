import json

import pytest

from ai_agents_marketplace import (
    API_HOST,
    AuthenticationError,
    Client,
    ConnectionFailed,
    MarketplaceError,
    RateLimitError,
)


def fake(status=200, body=b"[]", headers=None, record=None):
    def transport(url, request_headers, timeout):
        if record is not None:
            record.append((url, request_headers, timeout))
        return status, body if isinstance(body, bytes) else json.dumps(body).encode(), headers or {}
    return transport


def test_search_sends_the_query_and_the_auth_headers():
    seen = []
    client = Client("k-123", transport=fake(body=[{"id": 1, "name": "A"}], record=seen))
    assert client.search("  customer support  ") == [{"id": 1, "name": "A"}]
    url, headers, _ = seen[0]
    assert url == f"https://{API_HOST}/api/search?query=customer+support"
    assert headers["X-RapidAPI-Key"] == "k-123" and headers["X-RapidAPI-Host"] == API_HOST


def test_categories_and_roles_use_their_paths():
    seen = []
    client = Client("k", transport=fake(body=["Sales"], record=seen))
    assert client.categories() == ["Sales"] and client.roles() == ["Sales"]
    assert [u.split(API_HOST)[1] for u, _, _ in seen] == ["/api/categories", "/api/roles"]


def test_responses_are_returned_as_sent_so_new_fields_just_appear():
    row = {"id": 1, "name": "A", "brand_new_field": {"nested": True}}
    assert Client("k", transport=fake(body=[row])).search("x") == [row]


def test_a_key_is_required_and_can_come_from_the_environment(monkeypatch):
    monkeypatch.delenv("AI_AGENTS_MARKETPLACE_API_KEY", raising=False)
    with pytest.raises(ValueError):
        Client()
    monkeypatch.setenv("AI_AGENTS_MARKETPLACE_API_KEY", "from-env")
    seen = []
    Client(transport=fake(record=seen)).roles()
    assert seen[0][1]["X-RapidAPI-Key"] == "from-env"


def test_the_key_never_appears_in_repr():
    assert "secret-key" not in repr(Client("secret-key"))


@pytest.mark.parametrize("bad", ["", "   ", None, 5])
def test_search_rejects_an_empty_query_without_calling_the_api(bad):
    seen = []
    with pytest.raises(ValueError):
        Client("k", transport=fake(record=seen)).search(bad)
    assert seen == []


@pytest.mark.parametrize("status", [401, 403])
def test_bad_keys_raise_authentication_error(status):
    with pytest.raises(AuthenticationError) as info:
        Client("k", transport=fake(status, {"message": "Invalid API key"})).roles()
    assert info.value.status == status and "Invalid API key" in str(info.value)


def test_rate_limit_reports_retry_after():
    with pytest.raises(RateLimitError) as info:
        Client("k", transport=fake(429, {"message": "Too many"}, {"Retry-After": "12"})).roles()
    assert info.value.retry_after == 12.0


def test_other_errors_and_bad_bodies_raise_marketplace_error():
    with pytest.raises(MarketplaceError) as info:
        Client("k", transport=fake(500, b"oops")).roles()
    assert info.value.status == 500
    with pytest.raises(MarketplaceError):
        Client("k", transport=fake(200, b"<html>")).roles()


def test_network_failures_become_connection_failed():
    def broken(url, headers, timeout):
        raise TimeoutError("timed out")
    with pytest.raises(ConnectionFailed):
        Client("k", transport=broken).roles()
