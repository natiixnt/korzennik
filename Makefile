.PHONY: install test backend frontend

PYTHON ?= python3
VENV := $(CURDIR)/backend/.venv

install:
	$(PYTHON) -m venv $(VENV)
	$(VENV)/bin/pip install -U pip
	$(VENV)/bin/pip install -e "./backend[dev]"
	cd frontend && npm install

test:
	cd backend && $(VENV)/bin/pytest

backend:
	cd backend && $(VENV)/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

frontend:
	cd frontend && npm run dev -- --host 127.0.0.1 --port 5173
