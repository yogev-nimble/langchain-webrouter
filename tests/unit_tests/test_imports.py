from langchain_webrouter import __all__

EXPECTED_ALL = [
    "WebRouterExtract",
    "WebRouterLoader",
    "WebRouterSearch",
    "__version__",
]


def test_all_imports() -> None:
    assert sorted(EXPECTED_ALL) == sorted(__all__)
