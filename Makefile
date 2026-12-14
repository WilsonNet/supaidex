PY ?= python3

.PHONY: venv fetch select batch merge build validate test all clean

venv:
	$(PY) -m venv .venv
	.venv/bin/pip install -e ".[dev]"

fetch:
	$(PY) -m agentdex.fetch_source

select:
	$(PY) -m agentdex.select_words --limit 3000

batch:
	$(PY) -m agentdex.batch

merge:
	$(PY) -m agentdex.merge

build:
	$(PY) -m agentdex.build

validate:
	$(PY) -m agentdex.validate dist/agentdex.zip

test:
	$(PY) -m pytest

all: fetch select batch merge build validate test

clean:
	rm -rf dist build data/cache .pytest_cache
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
