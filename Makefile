PY ?= python3

.PHONY: venv fetch select batch merge build validate test all clean

venv:
	$(PY) -m venv .venv
	.venv/bin/pip install -e ".[dev]"

fetch:
	$(PY) -m supaidex.fetch_source

select:
	$(PY) -m supaidex.select_words --limit 3000

batch:
	$(PY) -m supaidex.batch

merge:
	$(PY) -m supaidex.merge

build:
	$(PY) -m supaidex.build

validate:
	$(PY) -m supaidex.validate dist/supaidex.zip

test:
	$(PY) -m pytest

all: fetch select batch merge build validate test

clean:
	rm -rf dist build data/cache .pytest_cache
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
