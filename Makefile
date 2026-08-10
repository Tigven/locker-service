.PHONY: setup db-up db-down test lint run

setup:
	uv sync --group dev

db-up:
	docker compose up -d db

db-down:
	docker compose down -v

test:
	uv run pytest -q

lint:
	uv run ruff check .

run:
	uv run uvicorn app.main:app --reload
