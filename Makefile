PYTHON  ?= python3
VENV    := .venv
PY      := $(VENV)/bin/python
PIP     := $(VENV)/bin/pip
CONFIG  ?= config.json

.PHONY: install run debug clean lint lint-strict

$(PY):
	$(PYTHON) -m venv $(VENV)

install: $(PY)
	$(PIP) install --upgrade pip
	$(PIP) install --force-reinstall --no-deps ./mazegenerator-2.1.0-py3-none-any.whl
	$(PIP) install -r requirements.txt

run:
	$(PY) pac-man.py $(CONFIG)

debug:
	$(PY) -m pdb pac-man.py $(CONFIG)

clean:
	find . -type d -name "__pycache__" -not -path "./$(VENV)/*" -prune -exec rm -rf {} +
	rm -rf .mypy_cache build dist

lint:
	$(VENV)/bin/flake8 .
	$(VENV)/bin/mypy . --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	$(VENV)/bin/flake8 .
	$(VENV)/bin/mypy . --strict
