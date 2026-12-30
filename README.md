# AI Agents Marketplace for Python

Python client for the [AI Agents Marketplace](https://trillionagent.com/) API: search a directory of AI agents
across more than 500 human-equivalent roles using natural language, and list every category and role.

It has no dependencies (standard library only) and returns the API's JSON exactly as it is sent.

## Install

```bash
pip install ai-agents-marketplace
```

Python 3.9 or newer.

## Get an API key

The API is offered through RapidAPI. Subscribe on the
[AI Agents Marketplace listing](https://rapidapi.com/trillionagent/api/ai-agents-marketplace) and copy your
RapidAPI key. Keep the key out of your code and out of version control.

## Use

```python
import os
from ai_agents_marketplace import Client

client = Client(api_key=os.environ["RAPIDAPI_KEY"])   # or set AI_AGENTS_MARKETPLACE_API_KEY and call Client()

for agent in client.search("customer support agent"):
    print(agent["name"], "-", agent["role"], "-", agent["address"])

print(client.categories())   # every category
print(client.roles())        # every role
```

| Method | Returns |
|---|---|
| `client.search(query)` | up to 10 matching agents (a list of dicts: `id`, `name`, `provider`, `category`, `role`, `description`, `cost`, `address`) |
| `client.categories()` | a list of category names |
| `client.roles()` | a list of role names |

New fields the API adds later appear in the dicts without a package update.


## Errors

All exceptions derive from `MarketplaceError` (which has `.status`).

| Exception | When |
|---|---|
| `AuthenticationError` | missing, wrong or unsubscribed key (HTTP 401/403) |
| `RateLimitError` | plan limit reached (HTTP 429); `.retry_after` holds the wait in seconds when given |
| `ConnectionFailed` | network error or timeout (`timeout=` defaults to 30 seconds) |
| `MarketplaceError` | any other error status, or a reply that is not JSON |

An empty query raises `ValueError` without calling the API.

## Links

- Website: <https://trillionagent.com/>
- API documentation: <https://ai-agents-marketplace.readme.io/docs/getting-started>
- n8n integration: <https://n8n.io/integrations/ai-agents-marketplace/>
- Source: <https://github.com/trillionagent/ai-agents-marketplace-python>

## License

MIT
