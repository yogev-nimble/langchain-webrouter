from typing import Any

from langchain_core.tools import BaseTool
from langchain_tests.unit_tests import ToolsUnitTests

from langchain_webrouter import WebRouterExtract, WebRouterSearch


class TestWebRouterSearchUnit(ToolsUnitTests):
    @property
    def tool_constructor(self) -> type[BaseTool]:
        return WebRouterSearch

    @property
    def tool_constructor_params(self) -> dict[str, Any]:
        return {"max_results": 3}

    @property
    def tool_invoke_params_example(self) -> dict[str, Any]:
        return {"query": "LangChain document loaders"}


class TestWebRouterExtractUnit(ToolsUnitTests):
    @property
    def tool_constructor(self) -> type[BaseTool]:
        return WebRouterExtract

    @property
    def tool_constructor_params(self) -> dict[str, Any]:
        return {}

    @property
    def tool_invoke_params_example(self) -> dict[str, Any]:
        return {"urls": ["https://example.com"]}
