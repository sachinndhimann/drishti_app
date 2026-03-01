SHELL := /bin/sh

dev:
	docker compose --env-file .env.dev up --build

migrate:
	docker compose --env-file .env.dev run --rm backend alembic upgrade head

seed:
	docker compose --env-file .env.dev run --rm backend python scripts/seed.py

test:
	docker compose --env-file .env.dev run --rm backend pytest -q

down:
	docker compose --env-file .env.dev down -v

