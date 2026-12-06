# langchain-webrouter

[![PyPI - Version](https://img.shields.io/pypi/v/langchain-webrouter?label=%20)](https://pypi.org/project/langchain-webrouter/)
[![CI](https://github.com/yogev-nimble/langchain-webrouter/actions/workflows/ci.yml/badge.svg)](https://github.com/yogev-nimble/langchain-webrouter/actions/workflows/ci.yml)

This package contains the LangChain integration for [WebRouter](https://github.com/Nimbleway/webrouter): web search and page extraction routed across many search and scraping backends, with fallback between them. It works with no API key.

- `WebRouterSearch`: a web search tool for agents.
- `WebRouterExtract`: a page-contents tool for agents.
- `WebRouterLoader`: a document loader that turns web pages into `Document`s.

See the [WebRouter documentation](https://docs.webrouter.net/) for the backends and options.

## Installation

```bash
pip install -U langchain-webrouter
```

No account or key is needed.

## Tools

```python
from langchain.agents import create_agent
from langchain_webrouter import WebRouterExtract, WebRouterSearch

search = WebRouterSearch(max_results=5)
extract = WebRouterExtract()

agent = create_agent("openai:gpt-4.1", tools=[search, extract])
agent.invoke({"messages": [{"role": "user", "content": "What changed in the latest LangGraph release?"}]})
```

Call a tool directly:

```python
search.invoke({"query": "LangGraph persistence"})
extract.invoke({"urls": ["https://docs.langchain.com/oss/python/langgraph/persistence"]})
```

Options such as `max_results`, `include_domains`, `exclude_domains`, `recency` and `provider` are set when the tool is built, so the model supplies only the query or the URLs. Each tool answers in LangChain's `content_and_artifact` form: the model reads a compact JSON rendering and the `ToolMessage.artifact` holds the full `SearchResponse` or `ExtractResponse`. A backend failure or a timeout reaches the model as a short message instead of ending the run. `WebRouterExtract` refuses URLs on private, loopback and cloud-metadata hosts unless you pass `url_policy=None`.

## Document loader

```python
from langchain_webrouter import WebRouterLoader

loader = WebRouterLoader(["https://docs.langchain.com/oss/python/langchain/overview"])
docs = loader.load()  # or: async for doc in loader.alazy_load()
docs[0].metadata  # {"source": ..., "title": ..., "provider": ...}
```

Pages come back as markdown by default (`format="text"` or `"html"` for others). A page that could not be read is logged and skipped; when none could be read, the WebRouter error is raised.

## Keys and backends

By default the tools and the loader build a WebRouter that ignores provider keys in the process environment, so a key that happens to be set is never used, or billed, without being chosen. To use a keyed backend, pass its key explicitly:

```python
search = WebRouterSearch(provider="tavily", provider_config={"tavily": {"api_key": "..."}})
```

Pass `use_environment=True` to let WebRouter pick up keys from the environment, or pass a `router=WebRouter(...)` (and `async_router=AsyncWebRouter(...)`) that you configured yourself.

## Development

```bash
uv sync --all-groups
make test               # unit tests, network blocked
make integration_tests  # live calls, no keys needed
make lint
```

## License

Apache-2.0. Maintained by the WebRouter maintainers.
