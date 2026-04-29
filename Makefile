.PHONY: dev-web dev-api lint test up down

up:
	docker compose up -d postgres redis

down:
	docker compose down

dev-web:
	npm run dev:web

dev-api:
	uvicorn app.main:app --reload --app-dir apps/api

lint:
	npm run lint:web

