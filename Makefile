PY ?= python3
VENV ?= .venv
BIN := $(VENV)/bin
IMAGE ?= devops-lab-app:local
COMPOSE := docker compose -f monitoring/docker-compose.yml

.PHONY: install lint test run security docker-build up down clean

install:
	$(PY) -m venv $(VENV)
	$(BIN)/pip install -r requirements-dev.txt

lint:
	$(BIN)/ruff check .

test:
	$(BIN)/pytest

run:
	$(BIN)/flask --app app.main run --port 8000

security:
	$(BIN)/bandit -r app -ll
	$(BIN)/pip-audit -r app/requirements.txt

docker-build:
	docker build -t $(IMAGE) .

up:
	$(COMPOSE) up -d --build

down:
	$(COMPOSE) down

clean:
	rm -rf $(VENV) .pytest_cache .ruff_cache coverage.xml .coverage
