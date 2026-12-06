"""WebRouter search and extract tools for LangChain agents."""

from __future__ import annotations

from typing import Any

from pydantic import Field
from web_router import WebRouter
from web_router.integrations.langchain import WebRouterExtract as _WebRouterExtract
from web_router.integrations.langchain import WebRouterSearch as _WebRouterSearch


class _DefaultRouter:
    """Builds the router a tool uses when none is passed in."""

    use_environment: bool
    provider_config: dict[str, dict[str, Any]] | None
    router: WebRouter | None

    def _sync_router(self) -> WebRouter:
        if self.router is None:
            self.router = WebRouter(
                provider_config=self.provider_config,
                use_environment=self.use_environment,
            )
        return self.router


class WebRouterSearch(_DefaultRouter, _WebRouterSearch):
    """Web search through WebRouter.

    Setup:
        Install the package. No API key is needed: with none, WebRouter
        answers from its keyless search backends.

        ```bash
        pip install -U langchain-webrouter
        ```

    Instantiate:
        ```python
        from langchain_webrouter import WebRouterSearch

        tool = WebRouterSearch(max_results=5)
        ```

        Pass keys for keyed backends explicitly, or a router of your own:

        ```python
        tool = WebRouterSearch(provider="tavily", provider_config={"tavily": {"api_key": "..."}})
        ```

    Invoke directly with args:
        ```python
        tool.invoke({"query": "What is LangGraph?"})
        ```

    Invoke with a tool call:
        ```python
        tool.invoke(
            {
                "args": {"query": "What is LangGraph?"},
                "id": "1",
                "name": tool.name,
                "type": "tool_call",
            }
        )
        ```

        The `ToolMessage` content is a compact JSON rendering of the results,
        and its `artifact` is the full `web_router.SearchResponse`.
    """

    use_environment: bool = False
    """Whether the default router reads backend keys from the process environment.

    Off by default, so a key that happens to be in the environment is never
    used (or billed) without being chosen here. Ignored when `router` is given.
    """

    provider_config: dict[str, dict[str, Any]] | None = Field(default=None, exclude=True, repr=False)
    """Backend settings for the default router, such as `{"tavily": {"api_key": "..."}}`."""


class WebRouterExtract(_DefaultRouter, _WebRouterExtract):
    """Page contents through WebRouter.

    Setup:
        Install the package. No API key is needed.

        ```bash
        pip install -U langchain-webrouter
        ```

    Instantiate:
        ```python
        from langchain_webrouter import WebRouterExtract

        tool = WebRouterExtract()
        ```

    Invoke directly with args:
        ```python
        tool.invoke({"urls": ["https://docs.langchain.com/oss/python/langchain/overview"]})
        ```

        A URL on a private, loopback or metadata host is refused and never
        fetched (set `url_policy=None` to allow it). A URL that could not be
        read is named in the result instead of failing the whole call.
    """

    use_environment: bool = False
    """Whether the default router reads backend keys from the process environment."""

    provider_config: dict[str, dict[str, Any]] | None = Field(default=None, exclude=True, repr=False)
    """Backend settings for the default router, such as `{"firecrawl": {"api_key": "..."}}`."""
