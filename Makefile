# Basic commands of the project. Run `make help` to list them.
# Every command uses the versions pinned in uv.lock (--frozen: never re-resolve silently).

.DEFAULT_GOAL := help
SHELL := /bin/bash
UV := uv run --frozen

SERVE_IMAGE ?= credit-risk:serve
TRAIN_IMAGE ?= credit-risk:train
GRAFANA_IMAGE ?= credit-risk:grafana
# Extra flags for `docker build`, e.g. on a machine behind a TLS-inspecting proxy:
#   DOCKER_BUILD_FLAGS="--network host --secret id=extra_ca,src=/path/to/ca.pem"
DOCKER_BUILD_FLAGS ?=
# The tools of the infrastructure (step 7.2), as images pinned by digest: nothing to install.
TERRAFORM_IMAGE := hashicorp/terraform:1.17.2@sha256:6e9c1e647c31a960dc9b59e13272f9111d90010c10b717f77ffb324767660475
TFLINT_IMAGE := ghcr.io/terraform-linters/tflint:v0.66.0@sha256:65b9944a9274c4989492c1d79998c2801664bf8a55fddb4bd3a9e6d73a006ddc
TRIVY_IMAGE := aquasec/trivy:0.76.2@sha256:8f6bb947dbc528902e11f2f5be52f7b519f6a39d5d148f41166f2040499768fb
# Extra flags for those containers, e.g. a local mirror of the providers when the Terraform
# registry is out of reach:
#   TF_DOCKER_FLAGS="-v /path/mirror:/mirror:ro -v /path/mirror.tfrc:/mirror.tfrc:ro -e TF_CLI_CONFIG_FILE=/mirror.tfrc"
TF_DOCKER_FLAGS ?=
# The stacks of the infrastructure: the base of the account (D-178), the data that outlives
# the sessions (D-189) and the system turned on and off (D-186). A recipe runs in the stack
# named by the shell variable STACK, in the base when it is unset.
INFRA_STACKS := bootstrap data system
TF_RUN := docker run --rm $(TF_DOCKER_FLAGS) -v $(CURDIR)/infra:/infra -w /infra/$${STACK:-bootstrap}
TERRAFORM := $(TF_RUN) $(TERRAFORM_IMAGE)
# tflint --init asks the GitHub API for the plugin: with GITHUB_TOKEN set (CI), it is not
# limited to the 60 anonymous calls an hour shared by every job of the runner's address (E-074).
TFLINT := $(TF_RUN) -e TFLINT_PLUGIN_DIR=/infra/.tflint.d/plugins -e GITHUB_TOKEN $(TFLINT_IMAGE) --config /infra/.tflint.hcl
# Loads .env into the environment of a recipe line (the Python settings read it from there).
LOAD_ENV := set -a && . ./.env && set +a

.PHONY: help install lint format test build test-image up down test-integration test-e2e test-web test-reproducibility infra-check infra-drift aws-check aws-data aws-system-apply aws-system-outputs aws-system-destroy clean audit check data synthetic publish test-data migrate ingest snapshot diff-cover coverage notebooks train advance replay rollback exam exam-level exam-level-report calibrate features business-value scan readme-images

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

readme-images: ## Draw the pictures of the README again from docs/images/source/ and web/
	$(UV) --with imagequant==1.1.6 python docs/images/source/draw.py

format: ## Fix what can be fixed automatically (lint fixes and formatting)
	$(UV) ruff check --fix .
	$(UV) ruff format .

test: ## Run the unit tests with branch coverage (no Docker needed); the data stays in .coverage.unit for 'make coverage'
	COVERAGE_FILE=.coverage.unit $(UV) pytest tests/unit --cov --cov-report=term-missing --cov-fail-under=0

SOURCE := data/raw/accepted_2007_to_2018Q4.csv.gz
# Schema migrations (D-048): dbmate from its official image, pinned by version and digest
# in its FROM line of the Dockerfile, where Dependabot updates it (D-209).
DBMATE_IMAGE := $(shell sed -n 's|^FROM \(amacneil/dbmate:[^ ]*\) AS dbmate$$|\1|p' Dockerfile)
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
	@test -n "$(DBMATE_IMAGE)" || { echo "no 'FROM amacneil/dbmate:... AS dbmate' line in the Dockerfile"; exit 1; }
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

business-value: ## The single measurement of the business value (D-305, D-311): run ONCE on the system that lived to 2018-12; writes reports/business_value/result.json, the README block and an MLflow run, and refuses if the result exists
	$(LOAD_ENV) && $(UV) python -m credit_risk.simulator.business_value

features: up ## Experiment of engineered features at T0 (D-159 to D-164) on the exam's database; writes reports/features and the tables of docs/features.md
	$(LOAD_ENV) && POSTGRES_DB=threshold_exam $(UV) python -m credit_risk.selection

notebooks: ## Run the audit notebook top to bottom; fails if its outputs differ from the committed ones (D-065)
	$(UV) --group notebooks jupyter nbconvert --to notebook --execute --inplace notebooks/00_data_audit.ipynb
	git diff --exit-code --stat -- reports/data_audit ':(exclude)*.png'

scan: ## The gate of Trivy on the three images built by `make build`, as in CI (D-135, E-134)
	sh ci/scan.sh

build: ## Build the images: serve and train (D-078), and Grafana with its provisioning (D-195)
	docker build $(DOCKER_BUILD_FLAGS) --target serve -t $(SERVE_IMAGE) .
	docker build $(DOCKER_BUILD_FLAGS) --target train --build-arg CREDIT_RISK_COMMIT=$$(git rev-parse HEAD) -t $(TRAIN_IMAGE) .
	docker build $(DOCKER_BUILD_FLAGS) -t $(GRAFANA_IMAGE) grafana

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

test-web: ## The demo site (web/) in a real browser, on its official data files (T70, D-252); no Docker
	$(UV) pytest -m web

infra-check: ## Infrastructure without AWS (T39.1, T39.2, T42, T45.1): format, then in every stack validate, tflint and terraform test with a simulated provider, and Trivy on all (HIGH and CRITICAL block)
	$(TERRAFORM) fmt -check -recursive -diff /infra
	set -e; for STACK in $(INFRA_STACKS); do \
		echo "== infra/$$STACK"; \
		$(TERRAFORM) init -backend=false -input=false; \
		$(TERRAFORM) validate; \
		$(TFLINT) --init; \
		$(TFLINT) --format compact; \
		$(TERRAFORM) test; \
	done
	docker run --rm $(TF_DOCKER_FLAGS) -v $(CURDIR)/infra:/infra:ro $(TRIVY_IMAGE) config --severity HIGH,CRITICAL --exit-code 1 $(foreach stack,$(INFRA_STACKS),--skip-dirs /infra/$(stack)/.terraform) --skip-dirs /infra/system/.build --skip-dirs /infra/.tflint.d /infra

infra-drift: ## Drift of the base (T39.4): read-only plan with the role of GitHub, must show no change (needs AWS_ACCOUNT_ID, AWS_WEB_IDENTITY_TOKEN_FILE and TF_VAR_alert_email)
	@test -n "$$AWS_ACCOUNT_ID" || { echo "set AWS_ACCOUNT_ID"; exit 1; }
	@test -f "$$AWS_WEB_IDENTITY_TOKEN_FILE" || { echo "set AWS_WEB_IDENTITY_TOKEN_FILE to the OIDC token of the run"; exit 1; }
	$(TF_RUN) -v "$$AWS_WEB_IDENTITY_TOKEN_FILE:/token:ro" -e AWS_WEB_IDENTITY_TOKEN_FILE=/token \
		-e AWS_ROLE_ARN=arn:aws:iam::$$AWS_ACCOUNT_ID:role/credit-risk-bootstrap/credit-risk-github-plan \
		-e AWS_REGION=eu-north-1 -e TF_VAR_alert_email -e TF_IN_AUTOMATION=1 $(TERRAFORM_IMAGE) \
		init -input=false -backend-config=bucket=credit-risk-tfstate-$$AWS_ACCOUNT_ID
	$(TF_RUN) -v "$$AWS_WEB_IDENTITY_TOKEN_FILE:/token:ro" -e AWS_WEB_IDENTITY_TOKEN_FILE=/token \
		-e AWS_ROLE_ARN=arn:aws:iam::$$AWS_ACCOUNT_ID:role/credit-risk-bootstrap/credit-risk-github-plan \
		-e AWS_REGION=eu-north-1 -e TF_VAR_alert_email -e TF_IN_AUTOMATION=1 $(TERRAFORM_IMAGE) \
		plan -input=false -lock=false -detailed-exitcode

# The system in AWS (step 7.2): Terraform with the role the workflow took through OIDC
# (D-181), never a stored key. Run by the workflows aws-up, aws-down, aws-ttl and aws-data;
# they set AWS_ACCOUNT_ID, AWS_ROLE_ARN and AWS_WEB_IDENTITY_TOKEN_FILE. The folder of the
# token is mounted, not the file: ci/aws-token.sh renews it by renaming (E-100), and a file
# mount would keep showing the first token, which expires in minutes.
# Terraform runs in a container: a variable of the session reaches it only if it is named
# here, every one the workflows set (E-106, T43.14). An unset one is not passed at all.
TF_AWS = $(TF_RUN) -v "$$(dirname "$$AWS_WEB_IDENTITY_TOKEN_FILE"):/aws-token:ro" \
	-e AWS_WEB_IDENTITY_TOKEN_FILE="/aws-token/$$(basename "$$AWS_WEB_IDENTITY_TOKEN_FILE")" \
	-e AWS_ROLE_ARN -e AWS_REGION=eu-north-1 -e TF_IN_AUTOMATION=1 \
	-e TF_VAR_session -e TF_VAR_expires_at -e TF_VAR_image_tag -e TF_VAR_services_running \
	-e TF_VAR_photo_version -e TF_VAR_save_version -e TF_VAR_replay_to -e TF_VAR_replay_minutes \
	-e TF_VAR_telegram \
	$(TERRAFORM_IMAGE)
TF_INIT_AWS = init -input=false -backend-config=bucket=credit-risk-tfstate-$$AWS_ACCOUNT_ID
# Destroying needs the variables of the stack, not their values: these stand in.
TF_DESTROY_VARS = export TF_VAR_session=$${TF_VAR_session:-destroy} TF_VAR_expires_at=$${TF_VAR_expires_at:-2000-01-01T00:00:00Z} TF_VAR_image_tag=$${TF_VAR_image_tag:-sha-0000000}

aws-check:
	@test -n "$$AWS_ACCOUNT_ID" || { echo "set AWS_ACCOUNT_ID"; exit 1; }
	@test -n "$$AWS_ROLE_ARN" || { echo "set AWS_ROLE_ARN"; exit 1; }
	@test -f "$$AWS_WEB_IDENTITY_TOKEN_FILE" || { echo "set AWS_WEB_IDENTITY_TOKEN_FILE to the OIDC token of the run"; exit 1; }

aws-data: aws-check ## Create or update the data bucket in AWS (D-189); run by the workflow aws-data
	STACK=data && $(TF_AWS) $(TF_INIT_AWS)
	STACK=data && $(TF_AWS) apply -input=false -auto-approve

aws-system-apply: aws-check ## Create or update the system in AWS (TF_VAR_session, TF_VAR_expires_at, TF_VAR_image_tag, TF_VAR_services_running); its outputs go to infra/system/outputs.json
	STACK=system && $(TF_AWS) $(TF_INIT_AWS)
	STACK=system && $(TF_AWS) apply -input=false -auto-approve
	STACK=system && $(TF_AWS) output -json > infra/system/outputs.json

aws-system-outputs: aws-check ## Read the outputs of the system in AWS into infra/system/outputs.json, changing nothing (aws-golden, after a build)
	STACK=system && $(TF_AWS) $(TF_INIT_AWS)
	STACK=system && $(TF_AWS) output -json > infra/system/outputs.json

aws-system-destroy: aws-check ## Destroy the system in AWS, never the data (T43.4); nothing to do if its state is empty
	@# Never in the way of the destroy (E-081): if the tasks cannot be stopped, the destroy
	@# still runs, and fails on the cluster if one is left, which the alert reports.
	uv run --frozen python -m ci.aws stop-tasks || echo "::warning::the one-off tasks could not be stopped"
	STACK=system && $(TF_AWS) $(TF_INIT_AWS)
	@# A system never applied has no state file at all: only that message means "nothing to
	@# destroy", any other failure to read the state stops here (E-096).
	$(TF_DESTROY_VARS) && STACK=system && { resources="$$($(TF_AWS) state list 2>&1)" || \
		case "$$resources" in *"No state file was found"*) resources="";; *) echo "$$resources"; exit 1;; esac; } && \
	if [ -z "$$resources" ]; then \
		echo "the state of the system is empty: nothing to destroy"; \
	else \
		$(TF_AWS) destroy -input=false -auto-approve; \
	fi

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
