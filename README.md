# Serqo Python SDK

Official Python client for the [Serqo Search API](https://serqo.io?utm_source=github&utm_medium=readme&utm_campaign=sdk-python&utm_content=readme_intro). Retrieve clean, structured Google & Bing SERP results in JSON with zero proxy setup. 

New accounts get **500 one-time credits** on [serqo.io](https://serqo.io?utm_source=github&utm_medium=readme&utm_campaign=sdk-python&utm_content=readme_signup).

[![PyPI](https://img.shields.io/pypi/v/serqo.svg)](https://pypi.org/project/serqo/)
[![Python](https://img.shields.io/pypi/pyversions/serqo.svg)](https://pypi.org/project/serqo/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## Highlights

- **Standard Library Only**: Zero external dependencies. Uses Python's built-in `urllib` and `json`.
- **Clean Structured JSON**: Returns normalized titles, organic snippets, answer boxes, sitelinks, and rich SERP features without HTML parsing overhead.
- **Drop-in SerpApi Alternative**: Real-time search results with live latency published on [serqo.io/benchmarks](https://serqo.io/benchmarks?utm_source=github&utm_medium=readme&utm_campaign=sdk-python&utm_content=readme_benchmarks), monthly plans from $9, and one-time credit packs; see [pricing](https://serqo.io/pricing?utm_source=github&utm_medium=readme&utm_campaign=sdk-python&utm_content=readme_pricing).
- **AI Agent Ready**: Structured JSON payloads for LangChain, LlamaIndex, and CrewAI pipelines.
- **Multi-Round Autocomplete**: Real-time search suggestions with A-Z alphabet soup and question keyword expansion.

---

## Installation

```sh
pip install serqo
```

---

## Quick Start

```python
import os
from serqo import Serqo

# 1. Initialize client with your API key from https://serqo.io/console/keys
client = Serqo(api_key=os.environ["SERQO_API_KEY"])

# 2. Run a Google web search
response = client.search({
    "q": "open source ai agents",
    "engine": "google",
    "type": "web",
    "gl": "us",
    "hl": "en",
})

# 3. Read normalized organic results
for item in response["data"]["results"][:5]:
    print(f"- {item['title']}: {item['url']}")
```

---

## Real-Time Search Suggestions & Keyword Mining

Serqo provides programmatic access to Google's real-time autocomplete suggestions, including A-Z alphabet soup and question keyword discovery:

```python
# 1. Direct completion suggestions (live latency published at https://serqo.io/benchmarks)
suggest = client.autocomplete({"q": "langchain", "strategy": "normal"})
print(suggest["data"]["suggestions"])

# 26-Letter A-Z Alphabet Soup Expansion
alphabet = client.autocomplete({
    "q": "nextjs",
    "strategy": "alphabet",
    "gl": "us",
    "hl": "en"
})
print(f"Discovered {alphabet['meta']['totalKeywords']} keywords across 26 letters:")
for item in alphabet["data"]["suggestions"][:10]:
    print(f"- [{item['group']}] {item['keyword']}")
```

Supported expansion strategies: `normal`, `direct`, `alphabet`, `questions`, `prepositions`, `intent`, `seo_matrix`, and `deep`.

---

## Using as a Tool with LangChain & AI Agents

Serqo's lightweight JSON payloads prevent LLM context-window bloating. Here is a production-ready LangChain `BaseTool` example:

```python
from typing import Type
from pydantic import BaseModel, Field
from langchain_core.tools import BaseTool
from serqo import Serqo

class SearchInput(BaseModel):
    query: str = Field(description="Search terms to look up on Google")

class SerqoSearchTool(BaseTool):
    name: str = "google_search"
    description: str = "Search Google for current news, technical documentation, or real-time facts."
    args_schema: Type[BaseModel] = SearchInput
    client: Serqo = None

    def __init__(self, api_key: str):
        super().__init__()
        self.client = Serqo(api_key=api_key)

    def _run(self, query: str) -> str:
        try:
            res = self.client.search({"q": query, "engine": "google", "type": "web"})
            results = res.get("data", {}).get("results", [])[:3]
            formatted = [f"[{r.get('title')}]({r.get('url')}): {r.get('snippet')}" for r in results]
            return "\n\n".join(formatted) or "No search results found."
        except Exception as e:
            return f"Search error: {str(e)}"

# Ready to use in any LangChain Agent or ReAct loop!
tool = SerqoSearchTool(api_key=os.environ["SERQO_API_KEY"])
print(tool.run("what is serqo search api"))
```

---

## Pagination & Advanced Parameters

```python
# First page
page1 = client.search({"q": "best coffee", "engine": "google", "type": "web"})

# Next page using nextStart token
if page1["data"]["pagination"].get("hasNext"):
    next_start = page1["data"]["pagination"]["nextStart"]
    page2 = client.search({
        "q": "best coffee",
        "engine": "google",
        "type": "web",
        "start": next_start,
    })
```

---

## Idempotency & Safe Retries

To retry network timeouts without double-charging your account balance, pass a unique `idempotency_key`:

```python
import uuid

key = str(uuid.uuid4())
response = client.search(
    {"q": "financial reports", "engine": "google", "type": "news"},
    idempotency_key=key,
)
```

Within 24 hours, sending the same `idempotency_key` with identical parameters replays the original response without a second charge. Different parameters return `409 IDEMPOTENCY_KEY_REUSED`.

---

## Error Handling

API errors raise `SerqoError`, containing HTTP status and machine-readable error codes:

```python
from serqo import Serqo, SerqoError

try:
    res = client.search({"q": "test", "engine": "google", "type": "web"})
except SerqoError as err:
    print(f"Status: {err.status}, Code: {err.code}, RequestId: {err.request_id}")
    if err.retryable:
        print(f"Retry allowed after {err.retry_after_ms}ms")
```

Common status codes:
- `401 UNAUTHORIZED`: Missing or invalid API key.
- `402 INSUFFICIENT_CREDITS`: Account balance exhausted. Top up on [serqo.io/pricing](https://serqo.io/pricing?utm_source=github&utm_medium=readme&utm_campaign=sdk-python&utm_content=readme_pricing).
- `422 INVALID_PARAM`: Missing required parameter or invalid option.
- `429 QUOTA_EXCEEDED`: Request rate limit exceeded. Wait at least `err.retry_after_ms` before retrying.
- Only `desktop` is supported for `device`, and only `web`, `images`, `videos`, and `news` search types are currently available. See [API.md](API.md) for `fields`, `mode`, `location`, `uule`, `cursor`, caching, and billing rules.

---

## Documentation & Support

- **Web Documentation**: [https://serqo.io/docs](https://serqo.io/docs?utm_source=github&utm_medium=readme&utm_campaign=sdk-python&utm_content=readme_docs)
- **API Reference**: [API.md](API.md)
- **Interactive Playground**: [https://serqo.io/console/playground](https://serqo.io/console/playground?utm_source=github&utm_medium=readme&utm_campaign=sdk-python&utm_content=readme_playground)
- **Pricing**: [https://serqo.io/pricing](https://serqo.io/pricing?utm_source=github&utm_medium=readme&utm_campaign=sdk-python&utm_content=readme_pricing)
- **Live API Benchmarks**: [https://serqo.io/benchmarks](https://serqo.io/benchmarks?utm_source=github&utm_medium=readme&utm_campaign=sdk-python&utm_content=readme_benchmarks)
- **Get API Key (500 one-time credits)**: [https://serqo.io/signin?mode=signup&next=%2Fconsole%2Fkeys](https://serqo.io/signin?mode=signup&next=%2Fconsole%2Fkeys&utm_source=github&utm_medium=readme&utm_campaign=sdk-python&utm_content=readme_signup)
- **License**: MIT
