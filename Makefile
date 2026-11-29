# Basic commands of the project. Run `make help` to list them.
# Every command uses the versions pinned in uv.lock (--frozen: never re-resolve silently).

.DEFAULT_GOAL := help
SHELL := /bin/bash
UV := uv run --frozen

SERVE_IMAGE ?= credit-risk:serve
TRAIN_IMAGE ?= credit-risk:train
# Extra flags for `docker build`, e.g. on a machine behind a TLS-inspecting proxy:
#   DOCKER_BUILD_FLAGS="--network host --secret id=extra_ca,src=/path/to/ca.pem"
DOCKER_BUILD_FLAGS ?=
# Loads .env into the environment of a recipe line (the Python settings read it from there).
LOAD_ENV := set -a && . ./.env && set +a

.PHONY: help install lint format test build test-image up down test-integration test-e2e test-reproducibility clean audit check data synthetic publish test-data migrate ingest snapshot diff-cover coverage notebooks train advance replay rollback exam exam-level exam-level-report calibrate features

help: ## List the available commands
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-18s %s\n", $$1, $$2}'

install: ## Create the environment from uv.lock, install the git hooks and create .env if missing
	uv sync --frozen --all-groups
	$(UV) pre-commit install
	@if [ ! -f .env ]; then cp .env.example .env; echo "Created .env from .env.example (local development values)"; fi

lint: ## Check style, formatting, types and that uv.lock matches pyproject.toml
	uv lock --check
	$(UV) ruff check .
	$(UV) ruff format --check .
	$(UV) mypy

format: ## Fix what can be fixed automatically (lint fixes and formatting)
	$(UV) ruff check --fix .
	$(UV) ruff format .

test: ## Run the unit tests with branch coverage (no Docker needed); the data stays in .coverage.unit for 'make coverage'
	COVERAGE_FILE=.coverage.unit $(UV) pytest tests/unit --cov --cov-report=term-missing --cov-fail-under=0

SOURCE := data/raw/accepted_2007_to_2018Q4.csv.gz
# Schema migrations (D-048): dbmate from its official image, pinned by version and digest.
DBMATE_IMAGE := amacneil/dbmate:2.38.2@sha256:fb4fe7cabfe98cf864d63ce083867f3c303a8c1a022fcd69081439425706e909
# The URL travels as an environment variable, never on the command line (no password in `ps`).
DATABASE_URL = postgres://$${POSTGRES_USER}:$${POSTGRES_PASSWORD}@127.0.0.1:$${POSTGRES_PORT:-5432}/$${POSTGRES_DB}?sslmode=disable

data: ## Download the Lending Club file from Kaggle if missing (needs KAGGLE_API_TOKEN); its hash is checked on use; nothing to download with the made-up world (D-177)
	@if [ -f .env ]; then $(LOAD_ENV); fi; \
	if [ -z "$${SIM_SOURCE:-}" ] && [ ! -f $(SOURCE) ]; then mkdir -p data/raw && $(UV) kaggle datasets download wordsforthewise/lending-club -f accepted_2007_to_2018Q4.csv.gz -p data/raw; fi

synthetic: ## The made-up world (D-177): write data/raw/synthetic.csv.gz and point .env at it (first month 2012-01); empty SIM_SOURCE, SIM_SOURCE_SHA256 and SIM_T0 in .env to go back to the real file
	$(UV) python -m credit_risk.simulator.synthetic

publish: data ## Simulator: publish every monthly delivery up to PERIOD (YYYY-MM) into data/landing
	@test -n "$(PERIOD)" || { echo "usage: make publish PERIOD=YYYY-MM"; exit 1; }
	$(UV) python -m credit_risk.simulator --until $(PERIOD)

migrate: up ## Apply the pending schema migrations (db/migrations) to the database in .env, and let Grafana's read-only role log in (D-155)
	$(LOAD_ENV) && DATABASE_URL="$(DATABASE_URL)" docker run --rm --network host -e DATABASE_URL \
		-v "$(CURDIR)/db:/db:ro" $(DBMATE_IMAGE) --migrations-dir /db/migrations --no-dump-schema up
	$(LOAD_ENV) && $(UV) python -m credit_risk.monitoring.grafana

ingest: migrate ## Load the deliveries of PERIOD (YYYY-MM) into raw and clean (run 'make publish' first)
	@test -n "$(PERIOD)" || { echo "usage: make ingest PERIOD=YYYY-MM"; exit 1; }
	$(LOAD_ENV) && $(UV) python -m credit_risk.ingest load $(PERIOD)

snapshot: migrate ## Build the training set version at T (YYYY-MM) from clean (D-058); prints its hash
	@test -n "$(T)" || { echo "usage: make snapshot T=YYYY-MM"; exit 1; }
	$(LOAD_ENV) && $(UV) python -m credit_risk.snapshot build $(T)

train: up ## Train, register and try to promote the PD and LGD models on the training set version at T (YYYY-MM)
	@test -n "$(T)" || { echo "usage: make train T=YYYY-MM"; exit 1; }
	$(LOAD_ENV) && $(UV) python -m credit_risk.pipeline $(T)

advance: data migrate ## Simulated clock: publish the next month and run the monthly flow for it (D-107)
	$(LOAD_ENV) && $(UV) prefect deployment run advance/advance --watch

replay: data migrate ## Simulated clock: advance month by month until TO (YYYY-MM), e.g. make replay TO=2014-12
	@test -n "$(TO)" || { echo "usage: make replay TO=YYYY-MM"; exit 1; }
	$(LOAD_ENV) && $(UV) prefect deployment run replay/replay --param until=$(TO) --watch

rollback: up ## Put back the champion before the current one of MODEL (pd or lgd) (D-090)
	@test -n "$(MODEL)" || { echo "usage: make rollback MODEL=pd|lgd"; exit 1; }
	$(LOAD_ENV) && $(UV) python -m credit_risk.registry rollback $(MODEL)

test-data: data ## Run the tests that need the real data file (not in CI)
	$(UV) pytest -m data

exam: data migrate ## Exam of the alert thresholds (D-150): replay 2014-01 to 2018-12 on a database of its own; resumes where it stopped (FRESH=1 starts again); takes hours
	$(LOAD_ENV) && $(UV) python -m tests.data.exam

exam-level: data migrate ## The exam again with the trigger and the level of the PD (step 6.3, T36.8), beside the first one; resumes where it stopped (FRESH=1 starts again); takes hours
	$(LOAD_ENV) && EXAM=level $(UV) python -m tests.data.exam

exam-level-report: up ## Compare the exam with the trigger against the first one (T36.8); writes reports/level and the tables of docs/level.md
	$(LOAD_ENV) && $(UV) python -m tests.data.level_report

calibrate: up ## Study of the alert thresholds on the exam's database at T0 (D-150); writes reports/thresholds and the tables of docs/thresholds.md
	$(LOAD_ENV) && POSTGRES_DB=threshold_exam $(UV) python -m credit_risk.monitoring.calibrate --prefix exam-

features: up ## Experiment of engineered features at T0 (D-159 to D-164) on the exam's database; writes reports/features and the tables of docs/features.md
	$(LOAD_ENV) && POSTGRES_DB=threshold_exam $(UV) python -m credit_risk.selection

notebooks: ## Run the audit notebook top to bottom; fails if its outputs differ from the committed ones (D-065)
	$(UV) --group notebooks jupyter nbconvert --to notebook --execute --inplace notebooks/00_data_audit.ipynb
	git diff --exit-code --stat -- reports/data_audit ':(exclude)*.png'

build: ## Build the two application images, serve and train (D-078)
	docker build $(DOCKER_BUILD_FLAGS) --target serve -t $(SERVE_IMAGE) .
	docker build $(DOCKER_BUILD_FLAGS) --target train --build-arg CREDIT_RISK_COMMIT=$$(git rev-parse HEAD) -t $(TRAIN_IMAGE) .

test-image: ## Run the unit tests inside an image with the package installed as in production
	docker build $(DOCKER_BUILD_FLAGS) --target test -t credit-risk:test .
	docker run --rm credit-risk:test

up: ## Start the services (Postgres, MLflow, Prefect, its worker, the clock, the API and Grafana) and wait until they are healthy (run 'make build' first)
	@test -f .env || { echo ".env missing: run 'make install' or copy .env.example"; exit 1; }
	docker compose up -d --wait

down: ## Stop the services; the data stays in the volume (use 'docker compose down -v' to wipe it)
	docker compose down

test-integration: up ## Tests that need Docker (run 'make build' first), destructive last; the coverage stays in .coverage.integration for 'make coverage'
	$(LOAD_ENV) && COVERAGE_FILE=.coverage.integration SERVE_IMAGE=$(SERVE_IMAGE) TRAIN_IMAGE=$(TRAIN_IMAGE) $(UV) pytest -m "integration and not destructive" --cov --cov-report= --cov-fail-under=0
	$(LOAD_ENV) && $(UV) pytest -m destructive

test-e2e: ## End to end (T38.3): WIPES the compose volumes, then runs the README's block marked e2e on the made-up world and checks what the system left (D-176)
	docker compose down -v
	$(UV) pytest -m e2e -s

test-reproducibility: ## Reproducibility (T38.5): WIPES the compose volumes, then runs the README's block marked repro on the real file up to T0 and compares the results with reports/reproducibility/t0.json (D-176); needs KAGGLE_API_TOKEN
	docker compose down -v
	$(UV) pytest -m reproducibility -s

coverage: ## Join the coverage of 'make test' and 'make test-integration': at least 85% of branches (D-064, D-174)
	rm -f .coverage
	$(UV) coverage combine --keep .coverage.unit .coverage.integration
	$(UV) coverage xml
	$(UV) coverage report

diff-cover: ## At least 90% of the lines changed against origin/main are covered (D-064; run after coverage)
	$(UV) diff-cover coverage.xml --compare-branch=origin/main --fail-under=90

clean: ## Remove caches and build outputs
	rm -rf .mypy_cache .ruff_cache .pytest_cache .coverage .coverage.* coverage.xml htmlcov build dist
	find . -type d -name __pycache__ -prune -exec rm -rf {} +

audit: ## Check every locked dependency (all groups) against known vulnerabilities
	uv export --frozen --all-groups --no-emit-project --format requirements-txt > .audit-requirements.txt
	$(UV) pip-audit --strict --disable-pip --require-hashes -r .audit-requirements.txt; status=$$?; rm -f .audit-requirements.txt; exit $$status

check: lint test build test-image test-integration coverage diff-cover ## Everything CI runs on a pull request, in one command
