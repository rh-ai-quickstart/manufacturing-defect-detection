.PHONY: setup dev lint test test-python test-ui type-check build helm-lint deploy undeploy verify-deploy

setup:
	uv sync --directory packages/training
	pnpm install

dev:
	 podman compose up --build

lint:
	uv run --directory packages/training ruff check .
	uv run --directory packages/training ruff format --check .
	pnpm run lint

test: test-python test-ui

test-python:
	uv run --directory packages/training pytest

test-ui:
	pnpm run test

type-check:
	uv run --directory packages/training pyright
	pnpm run type-check

build:
	pnpm run build

helm-lint:
	helm lint chart/

deploy:
	helm upgrade --install manufacturing-defect-detection chart/ --namespace $${NAMESPACE:-manufacturing-defect-detection} --create-namespace

undeploy:
	helm uninstall manufacturing-defect-detection --namespace $${NAMESPACE:-manufacturing-defect-detection}

verify-deploy:
	helm test manufacturing-defect-detection --namespace $${NAMESPACE:-manufacturing-defect-detection}
