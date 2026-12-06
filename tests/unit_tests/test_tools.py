from unittest.mock import MagicMock

import pytest
from langchain_core.messages import ToolMessage
from web_router import WebRouter
from web_router.types import ExtractedDocument, ExtractResponse, SearchResponse, SearchResult

from langchain_webrouter import WebRouterExtract, WebRouterSearch


def _search_response() -> SearchResponse:
    return SearchResponse(
        provider="duckduckgo",
        query="langchain",
        results=[SearchResult(url="https://docs.langchain.com", title="LangChain", description="Docs")],
    )


def test_default_router_ignores_environment_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TAVILY_API_KEY", "tvly-not-a-real-key")
    for tool in (WebRouterSearch(), WebRouterExtract()):
        router = tool._sync_router()
        assert isinstance(router, WebRouter)
        assert router.use_environment is False
        assert tool._sync_router() is router


def test_use_environment_is_opt_in() -> None:
    assert WebRouterSearch(use_environment=True)._sync_router().use_environment is True


def test_provider_config_reaches_router_and_stays_out_of_dumps() -> None:
    config = {"tavily": {"api_key": "tvly-explicit"}}
    tool = WebRouterSearch(provider="tavily", provider_config=config)
    assert tool._sync_router()._config_for("tavily") == {"api_key": "tvly-explicit"}
    assert "tvly-explicit" not in repr(tool)
    assert "tvly-explicit" not in str(tool.model_dump())


def test_given_router_is_used_as_is() -> None:
    router = MagicMock(spec=WebRouter)
    router.search.return_value = _search_response()
    tool = WebRouterSearch(router=router, max_results=2)
    message = tool.invoke({"args": {"query": "langchain"}, "id": "1", "name": tool.name, "type": "tool_call"})
    assert isinstance(message, ToolMessage)
    assert "https://docs.langchain.com" in message.content
    assert message.artifact == _search_response()
    assert router.search.call_args.kwargs["max_results"] == 2


def test_extract_refuses_private_hosts_without_calling_the_router() -> None:
    public = "https://1.1.1.1/"  # an address, so the policy check needs no DNS lookup
    router = MagicMock(spec=WebRouter)
    router.extract.return_value = ExtractResponse(
        provider="httpx", documents=[ExtractedDocument(url=public, content="Example")]
    )
    tool = WebRouterExtract(router=router)
    content = tool.invoke({"urls": [public, "http://169.254.169.254/latest"]})
    assert "Example" in content
    assert "169.254.169.254" in content
    assert router.extract.call_args.args[0] == [public]
