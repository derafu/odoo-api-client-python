.PHONY: install-dev lint typecheck tests tests-integration check docs build upload clean

# Python used to create the environment (3.14): `make PYTHON=python3.14`.
PYTHON ?= python3

# Named "venv" because [tool.pyright] looks for the environment there.
VENV = venv
VENV_READY = $(VENV)/.installed

# Created on the first command and reinstalled when pyproject.toml changes.
# An existing environment is not created again, so its Python is kept.
$(VENV_READY): pyproject.toml
	test -x $(VENV)/bin/python || $(PYTHON) -m venv $(VENV)
	$(VENV)/bin/python -m pip install --upgrade pip
	$(VENV)/bin/python -m pip install -e .
	$(VENV)/bin/python -m pip install --group dev
	touch $(VENV_READY)

install-dev: $(VENV_READY)

lint: $(VENV_READY)
	$(VENV)/bin/ruff check .

typecheck: $(VENV_READY)
	$(VENV)/bin/mypy
	$(VENV)/bin/pyright

# Unit tests (without Odoo), with the minimum coverage of
# [tool.coverage.report].
tests: $(VENV_READY)
	$(VENV)/bin/pytest --cov --cov-report=term-missing

# Tests against a real Odoo, configured in tests/test.env. They create and
# modify data in that Odoo.
tests-integration: $(VENV_READY)
	$(VENV)/bin/pytest -m integration

check: lint typecheck tests

# Builds the HTML documentation in docs/_build/html from scratch (so no
# cached or deleted page hides a problem); any warning (including unresolved
# references) fails the build. The .rst files in docs/ are kept by hand:
# a new package must be added to its parent package page.
docs: $(VENV_READY)
	$(VENV)/bin/python -m pip install --group docs
	rm -rf docs/_build
	$(VENV)/bin/sphinx-build -W --keep-going -n -b html docs docs/_build/html

# Package (sdist and wheel) in dist/, built from a clean folder.
build: $(VENV_READY)
	rm -rf dist
	$(VENV)/bin/python -m build

# Publishes dist/ in PyPI (public). Credentials from ~/.pypirc or
# TWINE_USERNAME/TWINE_PASSWORD.
upload: build
	$(VENV)/bin/twine upload dist/*

clean:
	rm -rf dist build *.egg-info .ruff_cache .mypy_cache .pytest_cache .coverage docs/_build
	find . -type d -name __pycache__ -not -path './$(VENV)/*' -exec rm -rf {} +
