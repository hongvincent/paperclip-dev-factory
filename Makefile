.PHONY: install lint lint-fix test coverage run docker-build docker-run clean

install:
	pip install -e ".[dev]"

lint:
	python -m ruff check .

lint-fix:
	python -m ruff check . --fix

test:
	python -m pytest tests/ -v --tb=short

coverage:
	python -m pytest tests/ --cov=app --cov-report=term-missing --cov-fail-under=95

run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

docker-build:
	docker build -t paperclip-dev-factory .

docker-run:
	docker compose up

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache .ruff_cache .coverage *.egg-info
