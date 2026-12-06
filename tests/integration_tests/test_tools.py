"""Live keyless calls: no API key is needed for any of these."""

from typing import Any

from langchain_core.tools import BaseTool
from langchain_tests.integration_tests import ToolsIntegrationTests

from langchain_webrouter import WebRouterExtract, WebRouterSearch


class TestWebRouterSearchIntegration(ToolsIntegrationTests):
    @property
    def tool_constructor(self) -> type[BaseTool]:
        return WebRouterSearch

    @property
    def tool_constructor_params(self) -> dict[str, Any]:
        return {"max_results": 3}

    @property
    def tool_invoke_params_example(self) -> dict[str, Any]:
        return {"query": "LangChain document loaders"}


class TestWebRouterExtractIntegration(ToolsIntegrationTests):
    @property
    def tool_constructor(self) -> type[BaseTool]:
        return WebRouterExtract

    @property
    def tool_constructor_params(self) -> dict[str, Any]:
        return {}

    @property
    def tool_invoke_params_example(self) -> dict[str, Any]:
        return {"urls": ["https://example.com"]}


def test_search_returns_results() -> None:
    tool = WebRouterSearch(max_results=3)
    message = tool.invoke({"args": {"query": "LangChain"}, "id": "1", "name": tool.name, "type": "tool_call"})
    assert message.artifact.results
