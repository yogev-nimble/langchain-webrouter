.PHONY: all format lint type test tests integration_tests check_imports check_version help

all: help

TEST_FILE ?= tests/unit_tests/

integration_test integration_tests: TEST_FILE=tests/integration_tests/

test tests:
	uv run --group test pytest --disable-socket --allow-unix-socket $(TEST_FILE)

integration_test integration_tests:
	uv run --group test pytest -v --tb=short $(TEST_FILE)

PYTHON_FILES=.

lint:
	./scripts/lint_imports.sh
	uv run --group lint ruff check $(PYTHON_FILES)
	uv run --group lint ruff format $(PYTHON_FILES) --diff
	uv run --group typing --group test mypy langchain_webrouter tests

type:
	uv run --group typing --group test mypy langchain_webrouter tests

format:
	uv run --group lint ruff format $(PYTHON_FILES)
	uv run --group lint ruff check --fix $(PYTHON_FILES)

check_imports: $(shell find langchain_webrouter -name '*.py')
	uv run python ./scripts/check_imports.py $^

check_version:
	uv run python ./scripts/check_version.py

help:
	@echo 'check_imports         - check imports'
	@echo 'check_version         - validate version consistency'
	@echo 'format                - run code formatters'
	@echo 'lint                  - run linters'
	@echo 'type                  - run type checking'
	@echo 'test                  - run unit tests (no network)'
	@echo 'integration_tests     - run live keyless tests'
