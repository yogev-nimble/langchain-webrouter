"""Live keyless loads: no API key is needed."""

from langchain_webrouter import WebRouterLoader


def test_load_one_page() -> None:
    docs = WebRouterLoader(["https://example.com"]).load()
    assert len(docs) == 1
    assert "documentation examples" in docs[0].page_content
    assert docs[0].metadata["source"].startswith("https://example.com")


async def test_aload_one_page() -> None:
    docs = await WebRouterLoader("https://example.com").aload()
    assert docs
    assert "documentation examples" in docs[0].page_content
