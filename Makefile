.PHONY: dev test lint build
dev:
	python -m infralab up
test:
	python -m pytest
lint:
	python -m ruff check .
	python -m ruff format --check .
build:
	python -m infralab validate
	docker compose --profile jobs build
