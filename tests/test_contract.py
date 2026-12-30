"""The client against the live API definition. Run it before every release and after any API change
(see docs/INTEGRATIONS.md in the marketplace repository). Skips when the definition can't be fetched,
for example from a CI network that the site's bot protection challenges."""
import json
import urllib.request

import pytest

from ai_agents_marketplace import PATHS

SPEC_URL = "https://trillionagent.com/openapi.json"


@pytest.fixture(scope="module")
def spec():
    try:
        request = urllib.request.Request(SPEC_URL, headers={"User-Agent": "ai-agents-marketplace-contract-test"})
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception as error:  # offline, challenged by the CDN, or not JSON
        pytest.skip(f"could not fetch {SPEC_URL}: {error}")


@pytest.mark.contract
def test_every_path_the_client_calls_is_documented_as_a_get(spec):
    for name, path in PATHS.items():
        assert "get" in spec["paths"].get(path, {}), f"{name}: GET {path} is not in the API definition"


@pytest.mark.contract
def test_search_still_takes_a_required_query_parameter(spec):
    params = {p["name"]: p.get("required", False) for p in spec["paths"][PATHS["search"]]["get"]["parameters"]}
    assert params.get("query") is True
