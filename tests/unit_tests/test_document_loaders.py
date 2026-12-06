import logging
from unittest.mock import AsyncMock, MagicMock

import pytest
from web_router import AsyncWebRouter, WebRouter
from web_router.types import ExtractedDocument, ExtractFailure, ExtractResponse

from langchain_webrouter import WebRouterLoader

URLS = ["https://example.com/a", "https://example.com/b"]


def _response() -> ExtractResponse:
    return ExtractResponse(
        provider="httpx",
        documents=[
            ExtractedDocument(url=URLS[0], title="A", content="# Page A", published_date="2026-01-02", status_code=200)
        ],
        failures=[ExtractFailure(url=URLS[1], error="HTTP 404")],
    )


def test_lazy_load_maps_pages_to_documents(caplog: pytest.LogCaptureFixture) -> None:
    router = MagicMock(spec=WebRouter)
    router.extract.return_value = _response()
    loader = WebRouterLoader(URLS, router=router, timeout=30)
    with caplog.at_level(logging.WARNING):
        docs = loader.load()
    assert len(docs) == 1
    assert docs[0].page_content == "# Page A"
    assert docs[0].metadata == {
        "source": URLS[0],
        "title": "A",
        "provider": "httpx",
        "published_date": "2026-01-02",
        "status_code": 200,
    }
    assert URLS[1] in caplog.text
    router.extract.assert_called_once_with(URLS, provider=None, format="markdown", timeout=30, provider_options=None)


async def test_alazy_load_uses_the_async_router() -> None:
    async_router = MagicMock(spec=AsyncWebRouter)
    async_router.extract = AsyncMock(return_value=_response())
    docs = await WebRouterLoader(URLS, async_router=async_router).aload()
    assert [d.metadata["source"] for d in docs] == [URLS[0]]
    async_router.extract.assert_awaited_once()


async def test_alazy_load_falls_back_to_the_sync_router() -> None:
    router = MagicMock(spec=WebRouter)
    router.extract.return_value = _response()
    docs = await WebRouterLoader(URLS, router=router).aload()
    assert len(docs) == 1


def test_single_url_string_and_empty_list() -> None:
    assert WebRouterLoader("https://example.com").urls == ["https://example.com"]
    with pytest.raises(ValueError, match="at least one URL"):
        WebRouterLoader([])


def test_default_router_ignores_environment_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("FIRECRAWL_API_KEY", "fc-not-a-real-key")
    loader = WebRouterLoader("https://example.com", provider_config={"firecrawl": {"api_key": "fc-explicit"}})
    router = loader._sync_router()
    assert router.use_environment is False
    assert router._config_for("firecrawl") == {"api_key": "fc-explicit"}
