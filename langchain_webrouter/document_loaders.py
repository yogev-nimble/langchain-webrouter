"""Load web pages as LangChain documents through WebRouter."""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator, Iterator, Sequence
from typing import Any

from langchain_core.document_loaders import BaseLoader
from langchain_core.documents import Document
from web_router import AsyncWebRouter, WebRouter
from web_router.types import ExtractFormat, ExtractResponse

logger = logging.getLogger(__name__)


class WebRouterLoader(BaseLoader):
    """Load web pages as documents through WebRouter.

    Setup:
        Install the package. No API key is needed: with none, WebRouter reads
        pages through its keyless extract backends.

        ```bash
        pip install -U langchain-webrouter
        ```

    Instantiate:
        ```python
        from langchain_webrouter import WebRouterLoader

        loader = WebRouterLoader(urls=["https://docs.langchain.com/oss/python/langchain/overview"])
        ```

    Load:
        ```python
        docs = loader.load()
        print(docs[0].metadata["source"], docs[0].page_content[:100])
        ```

    Async load:
        ```python
        docs = await loader.aload()
        ```

    Each page becomes one `Document` whose content is the page body (markdown
    by default) and whose metadata holds `source`, `title`, `provider` and,
    when known, `published_date` and `status_code`. A page that could not be
    read is logged and skipped; when none could be read, the WebRouter error
    is raised.
    """

    def __init__(
        self,
        urls: str | Sequence[str],
        *,
        provider: str | None = None,
        format: ExtractFormat | None = "markdown",  # noqa: A002
        timeout: float | None = None,
        provider_options: dict[str, Any] | None = None,
        router: WebRouter | None = None,
        async_router: AsyncWebRouter | None = None,
        use_environment: bool = False,
        provider_config: dict[str, dict[str, Any]] | None = None,
    ) -> None:
        """Set up the loader.

        Args:
            urls: One URL or several to load.
            provider: The WebRouter extract backend to use; unset, WebRouter picks one.
            format: The representation of each page: `"markdown"`, `"text"` or `"html"`.
            timeout: Seconds the whole load may take.
            provider_options: Backend-specific options passed through unchanged.
            router: A `WebRouter` to use. Unset, one is built from `use_environment`
                and `provider_config`.
            async_router: An `AsyncWebRouter` for `alazy_load`; without one the
                sync router runs on a worker thread.
            use_environment: Whether the default router reads backend keys from the
                process environment. Off by default, so no key is used unless chosen.
            provider_config: Backend settings for the default router, such as
                `{"firecrawl": {"api_key": "..."}}`.
        """
        self.urls = [urls] if isinstance(urls, str) else list(urls)
        if not self.urls:
            msg = "WebRouterLoader needs at least one URL."
            raise ValueError(msg)
        self.provider = provider
        self.format = format
        self.timeout = timeout
        self.provider_options = provider_options
        self.router = router
        self.async_router = async_router
        self.use_environment = use_environment
        self._provider_config = provider_config

    def _options(self) -> dict[str, Any]:
        return {
            "provider": self.provider,
            "format": self.format,
            "timeout": self.timeout,
            "provider_options": self.provider_options,
        }

    def _sync_router(self) -> WebRouter:
        if self.router is None:
            self.router = WebRouter(provider_config=self._provider_config, use_environment=self.use_environment)
        return self.router

    def lazy_load(self) -> Iterator[Document]:
        """Load the pages one document at a time."""
        response = self._sync_router().extract(self.urls, **self._options())
        yield from _documents(response)

    async def alazy_load(self) -> AsyncIterator[Document]:
        """Load the pages one document at a time, asynchronously."""
        if self.async_router is None:
            async for doc in super().alazy_load():
                yield doc
            return
        response = await self.async_router.extract(self.urls, **self._options())
        for doc in _documents(response):
            yield doc


def _documents(response: ExtractResponse) -> Iterator[Document]:
    for failure in response.failures:
        logger.warning("WebRouterLoader could not load %s: %s", failure.url, failure.error)
    for page in response.documents:
        metadata: dict[str, Any] = {"source": page.url, "title": page.title, "provider": response.provider}
        if page.published_date:
            metadata["published_date"] = page.published_date
        if page.status_code is not None:
            metadata["status_code"] = page.status_code
        yield Document(page_content=page.content, metadata=metadata)
