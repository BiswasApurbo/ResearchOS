.PHONY: install test lint format docker-build helm-deploy clean

install:
	pip install -e ./scripts/core
	pip install -e ./scripts/api_server
	pip install -e ./scripts/researchos_sdk
	cd web && npm install

test:
	pytest scripts/

lint:
	ruff check scripts/
	mypy scripts/

format:
	ruff format scripts/

docker-build:
	docker-compose -f docker/docker-compose.yml build

helm-deploy:
	helm upgrade --install researchos ./helm/researchos -f ./helm/researchos/values-production.yaml

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +
