PYTHON ?= python3

.PHONY: install test lint format mypy run

install:
	$(PYTHON) -m pip install -r requirements.txt

test:
	pytest -q

lint:
	ruff check app tests

format:
	black app tests

mypy:
	mypy --strict app

run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
