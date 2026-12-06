"""LangChain integration for WebRouter: web search, page extraction and a document loader."""

from langchain_webrouter._version import __version__
from langchain_webrouter.document_loaders import WebRouterLoader
from langchain_webrouter.tools import WebRouterExtract, WebRouterSearch

__all__ = [
    "WebRouterExtract",
    "WebRouterLoader",
    "WebRouterSearch",
    "__version__",
]
