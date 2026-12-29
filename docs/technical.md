# Technical document

The full detail of the project, one section per step of the playbook: what was built, how, which numbers came out, which decisions and errors happened, and how it was checked. The README is the showcase, [the project in one read](overview.md) the summary and [running the system](running.md) the commands; this is the manual. Format decided in [D-035](decisions.md#d-035) and [D-266](decisions.md#d-266).

Related documents: [problem definition](problem.md), [data audit](data_audit.md), [decision log](decisions.md), [error log](errors.md), [validation rules](validation_rules.md), [test catalogue](tests.md).

## Contents

1. Tracking sheet
2. F0 Framing (steps 0.1, 0.2)
3. F1 Foundations (steps 1.1 to 1.4)
4. F2 Data (steps 2.1 to 2.4)
5. F3 Model (steps 3.1 to 3.5)
6. F4 Automation (step 4.1)
7. F5 Deployment (steps 5.1, 5.2 and old step 4.2)
8. F6 Monitoring (steps 6.1, 6.2 and 6.3)
9. F7 Closing (steps 7.1 to 7.3)

---

## 1. Tracking sheet

Status of every step of the playbook. Updated in every pull request.

| Phase | Step | Status | PR | Notes |
|---|---|---|---|---|
| F0 Framing | 0.1 Problem, metric, baseline and constraints | Done | #1 | [D-001](decisions.md#d-001) to [D-011](decisions.md#d-011) |
| | 0.2 Data audit | Done | #1 | [D-012](decisions.md#d-012) to [D-018](decisions.md#d-018); 9.4 to 9.6 decided in F2 ([D-040](decisions.md#d-040) to [D-042](decisions.md#d-042)) |
| F1 Foundations | 1.1 Repository, environment and code quality | Done | #2 | [D-019](decisions.md#d-019) to [D-024](decisions.md#d-024), [D-037](decisions.md#d-037) |
| | 1.2 Docker and docker compose | Done | #2 | [D-025](decisions.md#d-025) to [D-027](decisions.md#d-027) |
| | 1.3 Minimal CI | Done | #2 | [D-028](decisions.md#d-028) to [D-032](decisions.md#d-032), [D-038](decisions.md#d-038). Lint-failure check done; branch protection set on 2026-11-22 |
| | 1.4 Documentation skeleton | Done | #2 | [D-033](decisions.md#d-033) to [D-036](decisions.md#d-036) |
| F2 Data | 2.1 Idempotent ingestion | Done | #5 | [D-039](decisions.md#d-039) to [D-052](decisions.md#d-052); [E-013](errors.md#e-013) to [E-019](errors.md#e-019) |
| | 2.2 Data validation | Done | #5 | [D-053](decisions.md#d-053) to [D-057](decisions.md#d-057); [E-020](errors.md#e-020), [E-021](errors.md#e-021); rules in validation_rules.md; tests in tests.md |
| | 2.3 Data versioning | Done | #5 | [D-058](decisions.md#d-058) to [D-061](decisions.md#d-061); [E-022](errors.md#e-022) |
| | 2.4 Features | Done | #5 | [D-062](decisions.md#d-062), [D-063](decisions.md#d-063); cross-cutting: coverage minimum [D-064](decisions.md#d-064), audit notebook in CI [D-065](decisions.md#d-065) |
| F3 Model | 3.1 Baseline | Done | #7, PR 2 | [D-067](decisions.md#d-067), [D-069](decisions.md#d-069), [D-070](decisions.md#d-070), [D-090](decisions.md#d-090). Split per term ([D-069](decisions.md#d-069)) in the data PR; grade-only baselines for PD and LGD in PR 2 |
| | 3.2 Tracking and experiments | Done | #7, PR 2 | [D-068](decisions.md#d-068), [D-071](decisions.md#d-071) to [D-079](decisions.md#d-079), [D-087](decisions.md#d-087), [D-088](decisions.md#d-088), [D-091](decisions.md#d-091), [D-092](decisions.md#d-092), [D-094](decisions.md#d-094); [E-027](errors.md#e-027) to [E-036](errors.md#e-036) |
| | 3.3 Model tests and promotion rules | Done | PR 2 | [D-080](decisions.md#d-080), [D-081](decisions.md#d-081), [D-086](decisions.md#d-086), [D-093](decisions.md#d-093) |
| | 3.4 Model registry | Done | PR 2 | [D-082](decisions.md#d-082), [D-090](decisions.md#d-090) |
| | 3.5 Explainability and model card | Done | PR 3 | [D-083](decisions.md#d-083), [D-095](decisions.md#d-095); buy rule, budget and business result [D-084](decisions.md#d-084), [D-085](decisions.md#d-085), [D-096](decisions.md#d-096), [D-097](decisions.md#d-097) |
| F4 Automation | 4.1 Orchestrated training flow | Done | #10, #11 | [D-098](decisions.md#d-098) to [D-108](decisions.md#d-108); [E-037](errors.md#e-037) to [E-042](errors.md#e-042); #11: clock, cadence and alerts |
| | 4.2 Batch prediction flow | Done (in F5) | #13 | Replaced by the simulated investor calling the API ([D-008](decisions.md#d-008), [D-098](decisions.md#d-098)); [D-123](decisions.md#d-123) to [D-129](decisions.md#d-129); [E-047](errors.md#e-047) |
| F5 Deployment | 5.1 API | Done | #12 | [D-109](decisions.md#d-109) to [D-122](decisions.md#d-122); [E-043](errors.md#e-043) to [E-046](errors.md#e-046); API, predictions table, buy rule in MLflow; purchases endpoint in PR 2 ([D-124](decisions.md#d-124)) |
| | 5.2 Published image and CD | Done | #14 to #17 | [D-130](decisions.md#d-130) to [D-136](decisions.md#d-136); [E-048](errors.md#e-048) to [E-056](errors.md#e-056); serve and train published to GHCR after CI on main, smoke tested, Trivy before publishing; first publication `sha-ff1c554` on 2026-11-25 |
| F6 Monitoring | 6.1 Drift and metrics | Done | PR 1 of F6 | [D-137](decisions.md#d-137) to [D-146](decisions.md#d-146); [E-057](errors.md#e-057); drift, early warning and real performance stored every month in `monitoring` |
| | 6.2 Dashboard and alerts | Done | PR 2 of F6 (#20), its fixes (#21) and the result of the exam | [D-147](decisions.md#d-147) to [D-158](decisions.md#d-158); [E-058](errors.md#e-058) to [E-067](errors.md#e-067) (#21 fixed the publication of #20 on main, [E-064](errors.md#e-064), and two faults the exam found, [E-065](errors.md#e-065) and [E-066](errors.md#e-066); [E-067](errors.md#e-067) while running the exam); alert rules in the flow, thresholds calibrated at T0 and examined on 2014 to 2018 ([thresholds.md](thresholds.md)), three Grafana dashboards, delivery to Telegram |
| | Engineered features (before 6.3) | Done | PR after #24 | [D-159](decisions.md#d-159) to [D-164](decisions.md#d-164); [E-068](errors.md#e-068), [E-069](errors.md#e-069); a closed list of seven explainable candidates chosen at T0 by forward selection on the inner split and confirmed once on validation; none accepted: payment to income entered the PD selection but its confirmation interval touched zero ([features.md](features.md)) |
| | 6.3 Triggered retraining | Done | PR #26 | [D-165](decisions.md#d-165) to [D-173](decisions.md#d-173); an outcome alert out of the calendar retrains if the champion itself still misses the first year of recent cohorts; every retraining corrects the level of the PD with a factor on the odds, registered as a version of its own |
| F7 Closing | Before 7.1: CI under its time limit | Done | #27 | [D-174](decisions.md#d-174), [D-175](decisions.md#d-175) (scope: five pull requests); [E-070](errors.md#e-070); the unit tests run once in each place, coverage joined in its own job |
| | 7.1 End to end and reproducibility | Done | #28 | [D-176](decisions.md#d-176), [D-177](decisions.md#d-177); [E-072](errors.md#e-072), [E-073](errors.md#e-073); the README's commands are the test: on a made-up world in every pull request, on the real file up to T0 every week |
| | 7.2 Cloud and infrastructure as code: base of the account | Done | #33, #34 | [D-178](decisions.md#d-178) to [D-185](decisions.md#d-185); the state bucket, the trust in GitHub (OIDC) with a read-only and an apply role, the budget; applied once from CloudShell |
| | 7.2 Cloud and infrastructure as code: deployed system, on and off from T0 | Done | #35 | [D-186](decisions.md#d-186) to [D-198](decisions.md#d-198); the system in ECS Fargate, RDS and CloudFront, the data bucket, the workflows of on, off and expiry, the kill switch |
| | 7.2 Cloud and infrastructure as code: deployed system, golden state | Done | #38, #61 to #64, #66 to #72, #74, #76 | [D-191](decisions.md#d-191), [D-193](decisions.md#d-193), [D-199](decisions.md#d-199) to [D-220](decisions.md#d-220); [E-078](errors.md#e-078) to [E-115](errors.md#e-115); the photo of 2014 to 2018 built in one session driven inside AWS, with checkpoints, restored at each start; built and promoted on 2026-12-13 (run 49078162656) |
| | 7.3 Final documentation | Done | #79 | [D-221](decisions.md#d-221); [E-116](errors.md#e-116); the README for a first reader, with its limitations; one version of uv (T37.2); the review of the decision and error logs |
| | 7.2 in AWS: the photo restored, a month live | Done | #88, #89, #91 | T47.2 passed on 2026-12-14; T47.3 failed that day ([E-119](errors.md#e-119); [E-118](errors.md#e-118) and [E-120](errors.md#e-120) seen in the same demo; [D-222](decisions.md#d-222), [D-223](decisions.md#d-223)) and passed on 2026-12-20 ([E-131](errors.md#e-131) to [E-133](errors.md#e-133) seen then) |
| | Audit of the code by error family (F7c) | Done | #89 | [D-224](decisions.md#d-224) to [D-234](decisions.md#d-234); [E-121](errors.md#e-121) to [E-130](errors.md#e-130); the errors found until then grouped in eight families, the whole code searched for each, and guard tests; a full local rehearsal and the photo built again on 2026-12-20 (run 50524307247) |
| | The project frozen, and the errors of the demo in AWS | Done | #90, #91 | [D-235](decisions.md#d-235) to [D-238](decisions.md#d-238); [E-131](errors.md#e-131) to [E-133](errors.md#e-133) |
| F7b Business value | Design (pre-registration) | Done | #60 | [D-300](decisions.md#d-300) to [D-311](decisions.md#d-311) ([business_value.md](business_value.md)); four investors, dollars and annual return, same money for all, a new buy rule, a single measurement on 2015-02 to 2015-10 with a criterion fixed in advance |
| | Metric and ladder | Done | #60, with the design | `credit_risk.value`, tests T60 to T62 |
| | New rule in the system; single measurement | Done | #60, with the design | [D-312](decisions.md#d-312) to [D-314](decisions.md#d-314): the rule with `a`, `c` and the grade baseline (`buy_rule.py`), the threshold of each month (`thresholds.py`, `serving.thresholds`), the monthly table and the dashboard "Business" (`monitoring/ladder.py`), `make business-value` (`simulator/business_value.py`); tests T63 to T66 |
| | Where the measurement runs | Done | #65 | [D-315](decisions.md#d-315): the workflow `business-value`, by hand and once, restores the system's database of the photo of 2018-10 on a runner of GitHub with the read-only role and measures there; tests T67 |
| | The fingerprint of the decisions | Done | #73 | [D-316](decisions.md#d-316): before measuring, `business-value` compares the fingerprint of the photo's decisions with that of the local rehearsal (`simulator/fingerprint.py`); it measures only when they are equal, otherwise it opens an issue; tests T68 |
| | The aim of the threshold | Done | #75 | [D-317](decisions.md#d-317) to [D-319](decisions.md#d-319): the shortfall check stopped the first measurement on the golden photo ([E-203](errors.md#e-203)); the threshold aims at 1.4 x K (`value.AIM`, `thresholds.AIM`, from 2018-12 in the system), chosen from counts only (`reports/business_value/shortfall-diagnosis/`); the measurement recomputes the thresholds of the three investors from the scores of the photo and the files of the months whose pair changed (`simulator/pair_change.py`, `reports/business_value/pair-change/`), so the photo is not built again; tests T66.8 to T66.11 |
| | The result | Done | #77, #78, #80, #87 | [D-320](decisions.md#d-320); [E-205](errors.md#e-205) to [E-207](errors.md#e-207); the workflow `business-value` once (run 49238507434): the model earns 4.82% a year and the grade 3.93%, ahead in the 9 months; `reports/business_value/result.json` and the README block |
| F8 Public demo | 8.1 Story, screens, costs and security | Done | (design, outside the repository) | [D-246](decisions.md#d-246): a layered story, a static page on GitHub Pages at no cost, the full system in AWS on request with a call to action, everything in English, no free text |
| | 8.2 The API of the demo and its file | Done | #93 | [D-241](decisions.md#d-241) to [D-245](decisions.md#d-245); [E-135](errors.md#e-135); read-only demo endpoints (`api/demo.py`), the models of each loan's month beside the champion, five values to change; the file of the static demo made by the real system on the photo in the workflow `demo-file` (`simulator/demo_file.py`); tests T69 |
| | 8.3 The interface: the page of one loan | Done | #94 | [D-247](decisions.md#d-247): the system against the grade on each loan, with the bar of the month and why each bought or skipped it, from the purchases of the measurement; tests T69.16 to T69.18 |
| | 8.3 The demo site | Done | #95 | [D-248](decisions.md#d-248) to [D-252](decisions.md#d-252); [E-136](errors.md#e-136) to [E-142](errors.md#e-142); five pages in `web/` (plain HTML, CSS and JavaScript, no build, nothing from other sites), the official files in `web/data/`; the workflow `site`; tests T70 |
| | 8.4 The site on GitHub Pages | Done | #96 | [D-253](decisions.md#d-253): the job `deploy` of the workflow `site` publishes `web/` on main after the browser tests and checks the live data file; tests T39.3 (changed), T70.12 |
| | 8.4 Review of the live site | Done | #97 | [D-254](decisions.md#d-254), [E-143](errors.md#e-143): the real path up to T0 on every pull request (job `reproducibility` of `ci.yml`, tests T38.5 changed, T38.6, T22.2 changed); [D-255](decisions.md#d-255) to [D-257](decisions.md#d-257): the visit in four numbered steps, the signed band of the author, the gold ring of the loans where the system and the grade disagreed; tests T70.3, T70.6, T70.7 changed, T70.13 |
| | 8.4 Second review of the live site | Done | #98 | [D-258](decisions.md#d-258): the blue ring "Disagreed" with its filter and the frame of the grade on single loans, the band without signature, small titles only where they lead back, no buttons in the hero; tests T70.3, T70.4, T70.5, T70.7, T70.13 changed |
| | 8.4 Review by first readers | Done | #99 | [D-259](decisions.md#d-259): the band of the author right after the opening of the first page, with "orchestrated" in its title, "Data Scientist, PhD"; "the minimum return" instead of "the bar"; Lending Club explained at its first mention; tests T70.4, T70.5, T70.7, T70.13 changed |
| | 8.5 The full demo in AWS | Done | #100, #101 | [D-260](decisions.md#d-260) to [D-263](decisions.md#d-263): the API serves the site live, with a password of its own; Telegram in AWS, only with the alerts of the session; tests T71.1 to T71.5, T32.11, T42.17, T43.18 new, and T32.4, T42.2, T42.13, T43.3, T43.4, T69.8, T70.6 changed. Measured in AWS on 2026-12-29 ([the photo of the system](#step-72-the-photo-of-the-system)) |
| | 8.6 The README | Done | #103 | [D-266](decisions.md#d-266): a visual showcase, with the commands in `docs/running.md` and the summary in `docs/overview.md`; its pictures drawn by `make readme-images`; every mention of a decision or an error is a link; no test changed |
| | 8.6 The publisher tries again | Done | #104 | [D-267](decisions.md#d-267), [E-147](errors.md#e-147): a failure of the registry that passes by itself no longer leaves main without images; test T22.8 |
| | 8.6 The message of the phone | Done | #105 | [D-268](decisions.md#d-268), [E-148](errors.md#e-148): a headline and one plain sentence for every alert that is delivered; tests T30.5 new, and T30.4, T32.4, T32.5, T32.11 changed |
| | 8.6 The video, and what runs without AWS | In review | #106 | The video of the system in AWS, under "It watches itself". [D-269](decisions.md#d-269): the README says that its commands need no AWS, and that the system in AWS is private and opened on request; no test changes |

---

## 2. F0 Framing

### Step 0.1 Problem, metric, baseline and constraints

Full detail in [`problem.md`](problem.md), approved on 2026-11-20. In short: an investor decides whether to buy each Lending Club loan when it is listed ([D-001](decisions.md#d-001)); the system serves PD, LGD and expected loss ([D-002](decisions.md#d-002)) through a single path, the API ([D-008](decisions.md#d-008)); the PD target is lifetime default, with the 12-month default rate as an early-warning signal ([D-003](decisions.md#d-003)); baselines use only the grade ([D-004](decisions.md#d-004), [D-005](decisions.md#d-005)); models are judged on ranking and calibration ([D-006](decisions.md#d-006)) and the business on realised return at equal budget ([D-007](decisions.md#d-007)).

### Step 0.2 Data audit

Full detail in [`data_audit.md`](data_audit.md), produced by `notebooks/00_data_audit.ipynb`. Source pinned by SHA-256 ([D-012](decisions.md#d-012)); leakage rule: only fields proven visible at listing ([D-014](decisions.md#d-014)); label mapping ([D-013](decisions.md#d-013)), free text ([D-015](decisions.md#d-015)), late-starting fields ([D-016](decisions.md#d-016)), LGD label maturity ([D-017](decisions.md#d-017)) and the proxy review of `addr_state` and zip code ([D-018](decisions.md#d-018)). Errors [E-001](errors.md#e-001) to [E-007](errors.md#e-007).

---

## 3. F1 Foundations

The decisions of F1 were taken on 2026-11-22, and every test was approved before it was written.

### Step 1.1 Repository, environment and code quality

**Layout** ([D-021](decisions.md#d-021))

```
credit-risk-mlops/
  src/credit_risk/          the system, as an installable package
    __init__.py             __version__, read from the installed metadata
    __main__.py             default command of the image (prints the version)
    settings.py             configuration from environment variables
  tests/
    unit/                   no external services
    integration/            need Docker (Postgres, the built image)
  config/                   parameters in files (from F2)
  docs/                     problem, audit, decisions, errors, this document
  notebooks/                exploration and report notebooks, never production code
  reports/                  generated tables and figures
  data/                     downloaded data, git-ignored
```

**Environment** ([D-019](decisions.md#d-019), [D-020](decisions.md#d-020), [D-024](decisions.md#d-024)). `pyproject.toml` declares three kinds of dependencies, all resolved together into `uv.lock`:

| Group | Contents | Where it is installed |
|---|---|---|
| main | `psycopg[binary]`, `pydantic-settings` | Everywhere, including the image |
| `dev` (default) | ruff, mypy, pytest, pytest-cov, pre-commit, pip-audit | Development and CI |
| `notebooks` | Exact F0 audit versions (polars 2.1.0, pandas 3.1.1, scikit-learn 1.9.1...) | Only to run notebooks |

Python 3.12 is fixed in `.python-version`, `requires-python` and the base image. All commands use `--frozen`, so the lock is never re-resolved silently; `make lint` checks the lock matches `pyproject.toml`.

**Version** (test B1). The only place where the version is written is `pyproject.toml`; the package reads it from its installed metadata. Every prediction stored from F5 on will carry this version.

**Settings** (test B2). `credit_risk.settings.Settings` (pydantic-settings) reads `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER` and `POSTGRES_PASSWORD` from the environment. Missing required variables fail at start-up with their name; the password is a `SecretStr`, so it never appears in `str()`, `repr()` or JSON dumps.

**Code quality** ([D-022](decisions.md#d-022), [D-023](decisions.md#d-023)). ruff with the rule sets E, W, F, I, B, UP, SIM, C4, PT, RUF, S (security), N, BLE, PTH, TID; line length 100. mypy strict on `src/`, with the pydantic plugin; tests are type-checked without requiring annotations. pre-commit hooks: see [D-023](decisions.md#d-023). Pytest runs with `--strict-markers`, `--strict-config` and warnings as errors.

**Makefile**

| Command | What it does |
|---|---|
| `make install` | Environment from `uv.lock` (all groups), git hooks, `.env` from `.env.example` if missing |
| `make lint` | `uv lock --check`, ruff check, ruff format check, mypy |
| `make format` | Automatic fixes and formatting |
| `make test` | Unit tests with branch coverage |
| `make build` | Application image |
| `make test-image` | Unit tests inside the image, against the installed package |
| `make up` / `make down` | Start (and wait for healthy) / stop the services; data stays in the volume |
| `make test-integration` | Integration tests; the destructive one last and alone |
| `make audit` | pip-audit over every locked dependency |
| `make check` | Everything CI runs on a pull request |

**Audit notebook moved to the uv environment** ([D-024](decisions.md#d-024)). Re-run with the `notebooks` group: every number identical to F0. Two problems found and fixed on the way: outputs had no total order ([E-010](errors.md#e-010)) and a variable was deleted while a function still read it ([E-011](errors.md#e-011)). After the fix, two consecutive runs produced byte-identical outputs (2 min 18 s each, including the data download).

**Checks of the step**

| Check | Result |
|---|---|
| Trivial test runs in the test infrastructure | B1 passes locally, in CI and inside the image |
| `make lint` and `make test` work | Yes |
| pre-commit blocks a badly formatted file | Yes: a file with an unused import and bad formatting was rejected by `ruff check`, `ruff format` and `mypy`; the commit was not created |
| A clean clone installs with one command and passes lint and tests | Yes, see "Clean clone" below |

### Step 1.2 Docker and docker compose

**Image** ([D-025](decisions.md#d-025), [D-026](decisions.md#d-026)). `Dockerfile` with four stages:

```
  uv        astral/uv:0.13.9 (by digest)       only to copy the uv binary
  builder   python:3.12.16-slim-trixie         uv sync --frozen --no-dev
              1) dependencies only  -> cached layer while the lock does not change
              2) the project, non-editable
  test      builder + dev tools, src/ deleted  unit tests against the installed package
  runtime   python:3.12.16-slim-trixie         /opt/venv only, user app (uid 10001)
```

The build context is limited by `.dockerignore` to `pyproject.toml`, `uv.lock`, `README.md`, `src/` and `tests/`: `.env`, data and git history never enter the build. Size: 211 MB.

**Services** ([D-027](decisions.md#d-027)). `docker-compose.yml` runs Postgres 18.7 (pinned by digest), with credentials from `.env`, the port bound to `127.0.0.1`, a `pg_isready` healthcheck every 2 seconds and the named volume `pgdata` mounted on `/var/lib/postgresql` ([E-009](errors.md#e-009)). `make up` waits until the healthcheck passes.

**Tests**

| Test | File | What it checks |
|---|---|---|
| B3 | `tests/integration/test_postgres.py` | Our settings connect and `SELECT 1` returns 1; the server's major version is 18 |
| B4 | `tests/integration/test_persistence.py` | A random value in a table with a random name survives `docker compose down` + `up` (a new container, checked by its id); the table is dropped afterwards, pass or fail. Marked `destructive`, it runs last and alone |
| B5 | `tests/integration/test_image.py` | The image runs as non-root; no `.env*` file anywhere in it; no password, secret, token, Kaggle or AWS variable in its configuration or build history; the default command prints the right version; size at most 300 MB (measured 211 MB); raised to 500 MB in F2 ([D-052](decisions.md#d-052), 456 MB with polars) |

Each integration test opens its own database connection, so B4 cannot break another test's connection. Integration tests never skip: if Docker or Postgres is missing they fail.

**Building on the cloud machine** ([E-008](errors.md#e-008)): `DOCKER_BUILD_FLAGS="--network host --build-arg HTTPS_PROXY=... --secret id=extra_ca,src=<proxy CA>"`. Not needed in CI or on a normal PC.

**Checks of the step**

| Check | Result |
|---|---|
| Postgres healthcheck | Healthy about 5 seconds after `make up` |
| Integration test connects to the database | B3 passes |
| `make up` starts everything from scratch | Yes, on a machine with no image or volume |
| Data survives restarting the containers | B4 passes |
| No secrets in the image or the repository | B5 passes; gitleaks finds nothing in the full history (12 commits) |

### Step 1.3 Minimal CI

**Pull requests and `main`** ([D-028](decisions.md#d-028)): `.github/workflows/ci.yml`, four parallel jobs.

| Job | Steps |
|---|---|
| quality | `uv sync --frozen`, `make lint` |
| tests | `make test`, coverage report in the run summary |
| secrets | gitleaks over the whole git history |
| integration | Build `runtime` and `test` images (GitHub Actions layer cache), unit tests inside the image, `make test-integration` with the development values of `.env.example`, Postgres logs if something fails |

**Scheduled** ([D-029](decisions.md#d-029)): `.github/workflows/security.yml` every Monday at 06:00 UTC: pip-audit (also on PRs that change `uv.lock`) and Trivy on the image (HIGH and CRITICAL). Since the project was frozen ([D-235](decisions.md#d-235)) both only report: a finding marks its job, never the run. Dependabot was removed then; before, it proposed uv, Docker, docker compose and GitHub Actions updates weekly ([D-213](decisions.md#d-213), [E-092](errors.md#e-092), [D-027](decisions.md#d-027)). The gate of `publish` still blocks on HIGH and CRITICAL findings that have a fixed version ([D-135](decisions.md#d-135), [D-265](decisions.md#d-265)), so a change merged later must face the scan. Since [E-134](errors.md#e-134) the same gate (`ci/scan.sh`, `make scan`) also runs on every pull request, in the integration job, and scans the three images before it fails ([D-240](decisions.md#d-240)); the base image still takes the official patches of Debian, checked bit for bit against the photo ([D-239](decisions.md#d-239)).

**First Trivy scan** (2026-11-22): 0 CRITICAL, 13 distinct HIGH findings, all in Debian packages of the base image. 12 have no fix in Debian yet; 1 (zlib, CVE-2026-85091) is fixed in Debian but not yet in the official Python image. All 13 are listed in `.trivyignore.yaml` with a reason and an expiry date: 2026-12-22 for the unfixed ones, 2026-12-06 for zlib ([D-038](decisions.md#d-038)). pip-audit: no known vulnerabilities.

**Supply chain** ([D-030](decisions.md#d-030)): actions pinned by commit hash, Docker images by digest, pre-commit hooks by commit hash, workflows read-only.

**Branch protection** ([D-032](decisions.md#d-032)): ruleset `protect-main`, set up on 2026-11-22 after the first CI run.

**Checks of the step**

| Check | Result |
|---|---|
| A PR with a lint error fails | Commit `345f076` added an unused import, committed with `--no-verify` to skip pre-commit on purpose. The quality job failed with ruff F401 ([run 45060339393](https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/runs/45060339393)) |
| The same PR, fixed, passes | Commit `ab6db44` removed it; all four jobs green ([run 45060408197](https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/runs/45060408197)) |
| CI takes a few minutes | 1 min 25 s on the first run and 1 min 18 s with warm caches (the integration job is the slowest; the other three take 10 to 16 s) |
| CI blocks failing PRs on `main` | Ruleset of [D-032](decisions.md#d-032) set on 2026-11-22; the four CI jobs show as required on this PR |

### Step 1.4 Documentation skeleton

- `README.md`: the showcase ([D-035](decisions.md#d-035), [D-266](decisions.md#d-266)).
- `docs/technical.md`: this document.
- `docs/decisions.md`: index and one card per decision ([D-033](decisions.md#d-033)); [D-001](decisions.md#d-001) to [D-018](decisions.md#d-018) converted with their text unchanged (checked automatically: every cell of the old table appears in the new file).
- `docs/errors.md`: index and one card per error ([D-034](decisions.md#d-034)).
- `docs/tests.md` (added in step 2.2, [D-057](decisions.md#d-057)): every test with its functions, where it runs and its change history; test B6 keeps it in step with the code.

**Check of the step**: the review of this pull request.

### Clean clone

Run on 2026-11-22 in a new directory, from `git clone` to green tests:

```
git clone https://github.com/JuanGarridoGarcia/credit-risk-mlops.git && cd credit-risk-mlops
make install
make lint
make test
make build
make test-image
make test-integration
```

---

## 4. F2 Data

The decisions of F2 were taken on 2026-11-23, and every test was approved before it was written. The three decisions of the audit deferred to the simulation design were taken first: training labels from matured cohorts ([D-040](decisions.md#d-040)), first training in 2014-01 with replay to 2018-12 ([D-041](decisions.md#d-041)) and an out-of-time validation of the last 6 listing months ([D-042](decisions.md#d-042)).

### Step 2.1 Idempotent ingestion

**Flow**

```
 data/raw/accepted_2007_to_2018Q4.csv.gz         the 2019 snapshot (D-012)
        │  only the simulator reads it (D-043)
        v
 credit_risk.simulator                           plays Lending Club
        │  make publish PERIOD=YYYY-MM
        v
 data/landing/YYYY-MM/listings.csv.gz           loans listed that month (D-039)
 data/landing/YYYY-MM/outcomes.csv.gz           loans resolved that month
        │  make ingest PERIOD=YYYY-MM
        v
 raw.listings, raw.outcomes                      text as delivered (D-044)
        │  credit_risk.cleaning (D-045, D-051); validation goes here in step 2.2
        v
 clean.listings, clean.outcomes                  typed
 ops.ingest_log                                  one row per load (D-049)
```

**Delivery contract** (`credit_risk.contracts`). `listings`: the 107 columns visible at listing (audit dictionary, [D-014](decisions.md#d-014)) plus `issue_d` and `mths_since_recent_bc_dlq`, 109 in total. `outcomes`: `id` plus the 42 post-listing columns. Deliveries are gzip CSV, all text ([D-050](decisions.md#d-050)). The system depends on the contract, never on the simulator.

**Simulator** (`credit_risk.simulator`). Checks the SHA-256 of the source and its columns; drops the 33 summary rows, which sit between the 16 concatenated Lending Club files (two totals after each plus one section title), and stops on any other row that is not a loan; places each loan in its listing month and, if resolved, in its resolution month: the last payment month for good loans, last payment + 5 months for bad ones (issue + 5 if they never paid), capped at the snapshot 2019-03 (data_audit 4.2, [E-013](errors.md#e-013)); loans still running produce no outcome; an unknown `loan_status` stops it. Rows are written in numeric id order, gzip level 6 with no timestamp, so the same input gives the same bytes. The prepared snapshot is cached as Parquet keyed by the source hash and read lazily, one month at a time ([E-016](errors.md#e-016)). Publishing everything (2007-06 to 2019-03, 142 months, 284 files, 350 MB) takes 60 s ([E-015](errors.md#e-015)).

**Cleaning** (`credit_risk.cleaning`, [D-051](decisions.md#d-051)). One rule per column, six kinds; the API will call the same functions on a single listing.

| Rule | Conversion | Columns |
|---|---|---|
| Integer | digits to a 64-bit integer | `id` |
| Number | text to a float; odd values such as -1, 999 or 0 stay as they are | 87 in listings, 25 in outcomes |
| Month | `Dec-2015` to 2015-12-01 | 3 in listings, 8 in outcomes |
| Term | `" 36 months"` to 36, `" 60 months"` to 60 | `term` |
| Employment length | `"< 1 year"` to 0 ... `"10+ years"` to 10 | `emp_length` |
| Flag | `Y`/`y` to true, `N`/`n` to false | `pymnt_plan`, `hardship_flag`, `debt_settlement_flag` |
| Text | unchanged, spaces included | categories, free text, statuses (16 in listings, 6 in outcomes) |

A value that does not fit stops the load with the column, the loan id and the value; a missing value stays missing. No column is removed, not even `member_id` (always empty) or `url`. Checking `annual_inc = 0` and `dti = 999` against related columns before writing the rules changed the audit's proposal ([E-014](errors.md#e-014)): both stay as they are and go to validation.

**Postgres** (migrations in `db/migrations`, applied by dbmate from its image pinned by digest, [D-048](decisions.md#d-048)). Schemas `raw`, `clean` and `ops`. Raw and clean tables hold `period`, `load_id` and the contract columns, with `id` as primary key (a loan in two months is rejected). Deliveries are read strictly with the standard `csv` module (exact header, exact number of fields per record, [E-018](errors.md#e-018)), then loaded with `COPY`. Each load of a period runs in one transaction: open a row in `ops.ingest_log`, delete the period, `COPY`, check rows loaded = rows in file, close the row ([D-049](decisions.md#d-049)). The same file again is logged as `unchanged`; a different one as `replaced`; a failure is rolled back and logged as `failed` with the error. Clean is always rebuilt from raw, never from the files. Ingestion requires an autocommit connection, so that each load is its own transaction and a failure record is never rolled back with it. SQL lives in `src/credit_risk/sql/`; names are composed with `psycopg.sql.Identifier`, values are always parameters ([D-047](decisions.md#d-047)).

**Commands**: `make data` (download), `make publish PERIOD=YYYY-MM`, `make migrate`, `make ingest PERIOD=YYYY-MM`, `make test-data` (tests on the real file, not in CI).

**Tests**

| Group | File | Tests |
|---|---|---|
| T1 Simulator (12) | `tests/unit/simulator/test_simulator.py`, `tests/data/test_simulator_data.py` | 1 wrong hash rejected; 2 each loan listed once, in its month; 3 listing columns exactly the dictionary's, none of the outcome; 4 outcome columns; 5 resolution month by hand (paid, bad, never paid, capped, Default, old policy); 6 running loans produce no outcome (and an unknown status stops it); 7 text unchanged; 8 identical bytes twice, no gzip timestamp; 9 summary rows dropped wherever they are, no loan lost, count reported, any other odd row stops it; 10 no outcome before its listing, nothing after the simulated date; 11 system code never imports the simulator or names the source file; 12 real file: 2,260,668 listings, 1,348,099 outcomes, 33 summary rows, snapshot 2019-03 |
| T2 Cleaning (11) | `tests/unit/test_cleaning.py`, `tests/data/test_cleaning_data.py` | 1 to 6 each rule with values that fit and values that must fail; 7 every contract column has exactly one rule; 8 the error names column, loan and value; 9 rows and order kept; 10 one row at a time equals a whole month ([D-045](decisions.md#d-045)); 11 the 284 real deliveries clean with no error and the same missing values per column |
| T3 Loading (15) | `tests/integration/test_ingest.py`, `tests/data/test_ingest_data.py` | 1 migrations up, down, up on an empty database; 2 rows and log of a load; 3 same file twice changes nothing; 4 corrected delivery replaces the month with no ghost row; 5 a failure (truncated record at the end; a primary key violation during `COPY`) leaves the month as it was and is logged; 6 deleting a month leaves the others; 7 text survives Postgres; 8 SQL injection stored as text; 9 clean equals the cleaned delivery, with Postgres types; 10 clean rebuilt from raw without the delivery file; 11 missing delivery names the file; 12 a loan in two months rejected; 13 real data: all 142 months load with the audit counts; 14 ingestion refuses a connection without autocommit; 15 real data: `COPY` faster than row-by-row `INSERT` (14 and 15 numbered in step 2.2, [D-057](decisions.md#d-057)) |

**Measurements** (2026-11-23, cloud machine, 4 CPUs)

| What | Result |
|---|---|
| Publish all deliveries | 60 s (5 min 40 s with gzip level 9, [E-015](errors.md#e-015)) |
| Clean the 284 real deliveries | 7 s |
| Load all 142 months into raw and clean | 194 s |
| 10,000 rows of the largest month into a table | `INSERT` row by row 2.83 s, `COPY` 0.05 s (57 times faster, [D-047](decisions.md#d-047)) |
| Largest month (2016-03) | 61,992 listings |

**Checks of the step**

| Playbook criterion | Result |
|---|---|
| Any period can be loaded, reloaded or deleted with no side effects | T3.2 to T3.6, T3.12 |
| The raw data is stored as it is | T1.7, T3.7, T3.10 |
| Loading a period twice does not duplicate rows | T3.3 |
| Rows loaded equal the source | T3.2 (per load, also enforced by a check in `ops.ingest_log`), T3.13 |

### Step 2.2 Data validation

Every month is validated before it enters the clean layer. The full catalogue of rules, with the reason and the failing rows of each, is in [validation_rules.md](validation_rules.md); this section explains how it is built. Decisions [D-053](decisions.md#d-053) to [D-057](decisions.md#d-057); errors [E-020](errors.md#e-020) and [E-021](errors.md#e-021). Every test of the project, with its functions and its history, is in [tests.md](tests.md) ([D-057](decisions.md#d-057)).

**Flow**

```
raw (both streams) ──> strict cleaning ──> pandera rules on the typed month (in memory)
                         (formats)          + rules against history: missing values, volume
                                                     │
                                                     v
          one transaction: stage tables ──> SQL rules ──> replace the clean month
                                               │          + warnings + missing-value profile
                                               └─ a critical failure: rollback, nothing enters
```

- **The month is the unit** ([D-055](decisions.md#d-055)). `build_clean(conn, period)` cleans and validates both streams, then writes both in one transaction. A critical failure in either stream leaves the clean month as it was (or empty), records `failed` for both streams in `ops.ingest_log` with the failing rule ids, and raises `ValidationFailed` with the path of the report. Raw keeps the delivery as it arrived.
- **Levels** ([D-054](decisions.md#d-054)). Critical stops the month; a warning is reported and stored in `ops.validation_warnings` (one row per month, stream, rule and column, with up to 20 examples), replaced together with the month.
- **Dated contract** ([D-056](decisions.md#d-056), `validation/contract.py`). The base is what was known up to 2013-12; changes C1 to C9 enter into force on their month; `contract_at(period)` builds the contract of a month. Reviewed exceptions (5 rows) pass only their rule, loan and month and are listed in every report.
- **pandera** ([D-053](decisions.md#d-053), `validation/rules.py`). Two schemas per stream and month, critical and warning, built from the contract in force, validated in lazy mode. Every check is named by its rule id. Missing values pass every check except the required-column ones.
- **SQL** (`sql/validate_month.sql`). Both streams are copied with `COPY` into temporary stage tables (`CREATE TEMP TABLE ... (LIKE clean.x) ON COMMIT DROP`) inside the load transaction; one query returns every failing value of R1.3, R1.5, R1.6, R2.13, R3.11, R3.12 and R3.15 against the clean history plus the stage. Only if nothing critical fails is the month moved from the stage into clean.
- **History rules** (`validation/report.py`). R4.6 compares the missing-value share of each column with the previous month's profile, stored in `ops.column_profile` on every load. R5 compares the volume with the median of the 12 previous live clean loads in `ops.ingest_log`; it is not applied with fewer than 12 months or a median below 1,000 (R5.3), and the report says so.
- **Cleaning** now reports every failing column of a month at once (`CleaningError.failures`), as pandera does.
- **Report** ([D-053](decisions.md#d-053)). Every run writes `validation/<YYYY-MM>/validation_<timestamp>.json` and a `.md` summary next to the landing folder (`data/validation`): status, rows per stream, contract changes in force, every finding with rule, level, stream, column, count and examples, and notes on rules not applied.

**Postgres**: new migration `20261123130000_create_validation_tables.sql` with `ops.validation_warnings` and `ops.column_profile` (both with checks on period, stream and counts, and a foreign key to the load). `delete_period` also removes them.

**Commands**: unchanged. `make ingest PERIOD=YYYY-MM` now validates; a failure exits with the report path.

**Tests**

| Group | File | Tests |
|---|---|---|
| T4 Validation (16) | `tests/unit/test_validation.py`, `tests/integration/test_validation.py`, `tests/data/test_ingest_data.py`, `tests/data/test_validation_data.py` | 1 a valid month passes every rule; 2 each critical pandera rule fails on a valid row with one change and names itself, the loan and the value (36 cases, and a check that every rule has one); 3 each warning lets the month pass and is counted (7 cases); 4 three broken rules reported at once; 5 limits inclusive (amount, rate, money tolerance, FICO, `dti`, volume ratios and the 1,000 minimum, missing-share 10 points); 6 each dated change fails the month before and passes from its month (C1 to C9); 7 reviewed exceptions pass only their rule, loan and month; 8 cleaning reports every failing column; 9 every rule in the code is in the catalogue and back; 10 each SQL and history rule has a failing case in Postgres; 11 a critical failure stops the whole month and rolls back a failing SQL rule; 12 warnings stored once per month; 13 a failed month enters once fixed; 14 every run writes its JSON and summary report; 15 real data: no critical failure, the 5 exceptions, and every warning count and month of the catalogue; 16 real data: the base contract alone stops exactly at the months of C1 to C9 |

Tests T3 were kept as approved; their fixtures now start from rows that pass validation (`tests/valid_rows.py`) and `build_clean` builds a month instead of one stream, because the month became the unit.

**Measurements** (2026-11-23, cloud machine, 4 CPUs)

| What | Result |
|---|---|
| pandera rules over the 284 real deliveries | 28 s listings, 10 s outcomes |
| Load all 142 months into raw and clean, with validation | 383 s (194 s without validation in step 2.1) |
| Full real load | 0 critical failures; 5 reviewed exceptions; warnings: R2.10 2,563 rows, R2.11 3, R2.12 20, R2.13 21 months, R3.14 4, R3.15 433, R4.6 153 column-months (4 months in 2014 to 2018), R5.2 4 months |
| Application image | 466 MB (pandera adds 10 MB; budget 500 MB, [D-052](decisions.md#d-052)) |

**Checks of the step**

| Playbook criterion | Result |
|---|---|
| Every run validates the data and a critical failure stops the pipeline | T4.2, T4.10, T4.11 |
| Rules are explicit, with level and reason | `docs/validation_rules.md`; T4.9 keeps code and catalogue equal |
| Each failure says what, where and why | T4.2, T4.14 |
| Warnings are kept for monitoring | T4.12 |
| The rules hold on the real data | T4.15, T4.16 |

### Step 2.3 Data versioning

A model must be reproducible months later, but `clean` changes when a corrected delivery replaces a month ([D-049](decisions.md#d-049)). So the training set at a cutoff month T is built once and kept as an immutable version. Decisions [D-058](decisions.md#d-058) to [D-061](decisions.md#d-061); error [E-022](errors.md#e-022).

**Flow**

```
clean (every month up to T, checked) ──SQL──> loans of the set at T ──COPY──> two frames
                                               matured, labelled, split        features / evaluation
                                                                                     │
                       content hash of the data (the name of the version) <──────────┘
                                     │
           new: write both Parquet files to training_sets/<hash>/, then the manifest
           known: write nothing, check the stored files against their checksums
```

- **The set at T** (`sql/training_ids.sql`). Matured cohorts: listed at least `term + 5` months before T ([D-040](decisions.md#d-040)). The label comes only from outcomes delivered by T: Fully Paid 0, Charged Off and Default 1 ([D-013](decisions.md#d-013)); old-policy loans and matured loans with no outcome yet are left out and counted. Validation is taken per term ([D-069](decisions.md#d-069), which replaced [D-042](decisions.md#d-042) in F3): the last 6 matured listing months of each term, 36-month loans listed T-46 to T-41 and 60-month loans T-70 to T-65; earlier matured loans are training. The LGD label `lgd` ([D-088](decisions.md#d-088)) is computed here: `(funded - principal repaid - (recoveries - collection fee)) / funded`, only for bad loans resolved at least 12 months before T ([D-017](decisions.md#d-017)), empty for every other loan.
- **Before anything**, every month and stream from 2007-06 to T must have a live clean load whose last attempt did not fail; otherwise the build stops and names the months.
- **Two files** ([D-060](decisions.md#d-060)). `features.parquet`: every column of `clean.listings`, `label`, `lgd` (since F3) and `split`, with the types of the cleaning rules. `evaluation.parquet`: the outcome columns of the same loans and the month each was resolved. Training reads only the first.
- **Two hashes** ([D-061](decisions.md#d-061), `snapshot.content_hash`). The content hash is SHA-256 over the data in one fixed text form (rows sorted by `id`, column names and types, floats with 17 significant digits, text always quoted, missing values marked apart), so it changes only when the data change. The checksum of each file goes in the manifest and is checked on every read and rebuild.
- **Store** ([D-059](decisions.md#d-059), `storage.py`). A version is the folder `data/training_sets/<hash>/`, filled under a temporary name and renamed in one step; it is never overwritten. The S3 store comes with the AWS phase behind the same interface.
- **Manifest** ([D-058](decisions.md#d-058)). `ops.training_sets`: version, cutoff, git commit (`-dirty` if the tree has changes; `CREDIT_RISK_COMMIT` in an image), path, counts, exclusions, checksums. `ops.training_set_loads`: the clean load of every month and stream used. `python -m credit_risk.snapshot stale` lists the versions built on a load that has since been replaced.
- **One consistent view**: the build runs in one `REPEATABLE READ` transaction, so clean cannot change halfway.

**Postgres**: new migration `20261123150000_create_training_sets.sql` with `ops.training_sets` and `ops.training_set_loads` (foreign keys to `ops.ingest_log`).

**Commands**: `make snapshot T=YYYY-MM` builds the version at T and prints its hash.

**Tests**

| Group | File | Tests |
|---|---|---|
| T5 Training set versions (14) | `tests/unit/test_snapshot.py`, `tests/integration/test_snapshot.py`, `tests/data/test_snapshot_data.py` | 1 maturity at 41 and 65 months; 2 label and old policy; 3 outcome unknown at T left out; 4 last 6 months are validation; 5 no outcome column in the training file; 6 a missing or failed month stops the build; 7 manifest; 8 content hash follows the data, not the file; 9 a rebuild writes nothing; 10 a corrected month gives a new version and flags the old; 11 a changed file is refused; 12 SQL equals an independent polars version on 2,000 random loans; 13 and 14 real data at T0 |

Every test, with its functions, is in [tests.md](tests.md). The SQL was also checked by mutation: moving the maturity by one month, reading outcomes after T, a 7-month validation window or another label mapping each make T5 tests fail. In F3 (2026-11-24) the same check for the new rules: a 7-month window, a window taken from the 36-month term for both terms, an LGD age of 11 months, or recoveries without the collection fee each make T5 tests fail.

**Measurements** (2026-11-23, cloud machine, 4 CPUs; all 142 months in clean)

| Cutoff | Train (defaults) | Validation (defaults) | Old policy left out | No outcome yet | Build | Size |
|---|---|---|---|---|---|---|
| 2014-01 (T0) | 7,733 (1,019) | 4,324 (429) | 2,226 | 25 | 1.3 s | 2.6 MB |
| 2016-01 | 34,613 (4,089) | 19,060 (2,700) | 2,587 | 9 | 2.6 s | 8.2 MB |
| 2018-12 | 394,952 (56,404) | 127,952 (19,208) | 2,749 | 80 | 13.2 s | 67 MB |

**Measurements after F3's split per term and LGD label** (2026-11-24, same machine; full load 371 s). By term: 36 / 60 months.

| Cutoff | Train (defaults) | Validation (defaults) | With `lgd` (train / validation) | Mean `lgd` | Build | Size |
|---|---|---|---|---|---|---|
| 2014-01 (T0) | 7,733 (1,019): 36 only | 4,324 (429): 36 only | 992 / 344 | 0.605 | 1.4 s | 2.6 MB |
| 2016-01 | 33,237 (3,795): 36 only | 20,436 (2,994): 19,060 (2,700) / 1,376 (294) | 3,731 / 2,509 | 0.589 | 2.5 s | 8.5 MB |
| 2018-12 | 381,111 (52,877): 359,189 (47,339) / 21,922 (5,538) | 141,793 (22,735): 127,952 (19,208) / 13,841 (3,527) | 52,163 / 19,450 | 0.551 | 12.7 s | 70 MB |

T0 is unchanged: no 60-month loan is matured then. At 2016-01 every matured 60-month loan falls in validation (the first ones were listed in 2010-05, inside the window T-70 to T-65), so 60-month loans have no training loan yet and stay out of coverage ([D-070](decisions.md#d-070)) until a cutoff of about 2016-04. Mean `lgd` falls with later cutoffs; the reason is studied with the LGD model (second F3 pull request).

The version at T0 built from a database loaded only up to 2014-01 (data test) and from one loaded with all 142 months has the same hash: the build never reads past T. A rebuild at 2018-12 with no change takes 13.0 s and writes nothing. The audit's 12,078 loans at T0 included 21 resolved after T0 ([E-022](errors.md#e-022)).

**Checks of the step**

| Playbook criterion | Result |
|---|---|
| Any training set can be rebuilt exactly | T5.8, T5.9; same hash from two independent loads |
| A version records where it came from | T5.7 |
| Changes in the data are detected, not silently absorbed | T5.10, T5.11 |
| No information from after T, no leakage into training | T5.3, T5.5, T5.12 |

### Step 2.4 Features

The model receives 30 features computed by `credit_risk.features.build_features`, the same function in training, in the API (F5) and in monitoring (F6). Decisions [D-062](decisions.md#d-062) and [D-063](decisions.md#d-063).

**Two layers** ([D-062](decisions.md#d-062))

```
cleaned listing(s) ──> build_features (fixed, no state) ──> model pipeline (F3)
                       id + 30 features, gaps kept          learned: fill gaps, encode,
                                                            scale; fitted on train only
```

- **Fixed layer** (`features.py`): pure polars expressions on each row; nothing depends on other rows, so one listing and a whole month give the same values (T6.6).
- **Learned layer** (F3): inside the model pipeline, fitted on the training split of a version (step 2.3) and saved with the model.

**v1 features** ([D-063](decisions.md#d-063)). 20 listing columns used as they are, the FICO midpoint, the credit history in months, and 8 categorical columns. Left out: `installment` (funded-amount leak, decided in F3), `pub_rec_bankruptcies` (filled only from 2009, [D-016](decisions.md#d-016)), free text ([D-015](decisions.md#d-015)), state and zip code ([D-018](decisions.md#d-018)), the bureau fields reported from 2012 and 2015 and the second-applicant fields ([D-016](decisions.md#d-016)). Engineered features (ratios, logarithms, `sub_grade` as a number) are F3 experiments, each kept only if it beats the metric noise.

Checked on the real deliveries before writing the code: the credit history goes from 6 to 999 months and is never negative; `fico_range_high` is `fico_range_low` + 4 in 2,260,227 loans and + 5 in 441.

**Tests**

| Group | File | Tests |
|---|---|---|
| T6 Features (8) | `tests/unit/test_features.py`, `tests/data/test_features_data.py` | 1 credit history by hand; 2 FICO midpoint by hand; 3 `id` and the 30 features with their types; 4 no forbidden column reaches the output; 5 every source visible at listing and reported since 2007; 6 one row equals a whole month in any order; 7 no gap filled; 8 real data: the version at 2018-12 in range |

The full real load of the data tests now runs once per session (`tests/data/conftest.py`) and is shared by T3.13, T3.15, T4.15 and T6.8.

**Checks of the step**

| Playbook criterion | Result |
|---|---|
| Features are computed the same way in training and serving | One function for both; T6.6 |
| No feature uses information from after the listing | T6.4, T6.5; outcomes live in another file of the version ([D-060](decisions.md#d-060), T5.5) |
| What is learned is fitted on training data only | By design ([D-062](decisions.md#d-062)): nothing learned in `features.py`; T6.7 |

### F2 cross-cutting: coverage minimum

[D-064](decisions.md#d-064) closes [D-031](decisions.md#d-031). `make test-integration` runs the unit tests and the non-destructive integration tests under one coverage measurement and fails below 85% of branches; `make diff-cover` fails when less than 90% of the lines changed against `origin/main` are covered. Both run in the CI integration job, which also writes the two reports to the run summary (since [D-174](decisions.md#d-174), in the job `coverage`, which joins the coverage of the jobs `tests` and `integration`). Measured on 2026-11-23: unit tests alone 58%, unit and integration 89%.

### F2 cross-cutting: the audit notebook in CI

[D-065](decisions.md#d-065) closes the open point of [D-021](decisions.md#d-021). `make notebooks` runs `notebooks/00_data_audit.ipynb` top to bottom with nbconvert and fails if any file of `reports/data_audit` differs from the committed one: byte for byte with `git diff --exit-code`, except the PNG figures ([E-024](errors.md#e-024)): a figure only draws a table that is compared, such as `loans_per_month.csv`. The notebook resets matplotlib to its built-in defaults, so a figure does not depend on the machine's settings. A failed run keeps its outputs as a workflow artifact for 14 days. The `Notebooks` workflow runs it every Monday at 05:00 UTC, by hand, and on pull requests that touch the notebook, its outputs, `uv.lock` or the workflow, with the secret `KAGGLE_API_TOKEN`, which must exist twice: as an Actions secret and as a Dependabot secret, because workflows started by Dependabot only see Dependabot secrets ([E-026](errors.md#e-026)). Run here on 2026-11-23: 1 min 53 s, every output byte-identical.

---

## 5. F3 Model

The decisions of F3 (2026-11-23 and 2026-11-24) are [D-066](decisions.md#d-066) to [D-089](decisions.md#d-089). F3 is delivered in three pull requests ([D-089](decisions.md#d-089)): data, training, explanation and business.

**The design in one page**

| Topic | Decision |
|---|---|
| What F3 fixes | A training procedure, not a model, designed with the T0 snapshot only ([D-067](decisions.md#d-067)) |
| Split | Validation per term: the last 6 matured months of each term ([D-069](decisions.md#d-069), replaces [D-042](decisions.md#d-042)) |
| Terms not yet seen | A term is scored only with at least 200 defaults in its training and 200 in its validation ([D-070](decisions.md#d-070)) |
| PD candidates | Regularised logistic regression and LightGBM; within the noise the simpler wins ([D-068](decisions.md#d-068), [D-072](decisions.md#d-072)) |
| Features | The 30 v1 inputs; `installment` never; recomputed instalment and instalment to income as experiments ([D-071](decisions.md#d-071)) |
| Tuning | On an inner time split of the training set; Optuna TPE with 50 seeded trials for LightGBM, a grid over `C` for the logistic regression ([D-073](decisions.md#d-073), [D-074](decisions.md#d-074)) |
| Better than another model | 95% paired bootstrap interval of the difference above zero ([D-075](decisions.md#d-075)) |
| Calibration | Platt scaling fitted on validation; no refit on training plus validation ([D-076](decisions.md#d-076), [D-077](decisions.md#d-077)) |
| Images | `serve` (800 MB) and `train` (1.5 GB) from one Dockerfile ([D-078](decisions.md#d-078)) |
| Tracking | MLflow server in compose, metadata in Postgres, artefacts in object storage ([D-079](decisions.md#d-079)) |
| Model tests | Monotone constraints and signs ([D-080](decisions.md#d-080)); key segments ([D-081](decisions.md#d-081)); behavioural battery ([D-086](decisions.md#d-086)) |
| Promotion | Automatic when every rule passes, with evidence, alert and tested rollback ([D-082](decisions.md#d-082)) |
| Explanations | Four main reasons in the API; full SHAP vector stored ([D-083](decisions.md#d-083)) |
| LGD | Linear and LightGBM against the mean by grade, same machinery ([D-087](decisions.md#d-087)); label computed in the snapshot ([D-088](decisions.md#d-088)); level corrected on validation ([D-094](decisions.md#d-094)) |
| Buy rule | Expected return above a minimum chosen on validation; 25 dollar notes, monthly cap of 10% of last month's listings ([D-084](decisions.md#d-084), [D-085](decisions.md#d-085)) |

### First pull request: data

The two changes to the training set that training depends on, in `sql/training_ids.sql`: the validation split per term ([D-069](decisions.md#d-069)) and the LGD label `lgd` in `features.parquet` ([D-088](decisions.md#d-088)). Both are described with step 2.3, where they live, together with their measurements on the real data. Tests: T5.4, T5.5, T5.12 and T5.13 changed, T5.15 added.

### Second pull request: training

Tests approved before any code was written (2026-11-24). They are now catalogued, with their functions, in [tests.md](tests.md); the tables below are the wording approved then.

**T7 Training** (approved 2026-11-24)

| ID | What it checks |
|---|---|
| T7.1 | Learned preparation sees training only ([D-062](decisions.md#d-062)): the fill value of `dti` and the known categories of `purpose` equal what is computed by hand on training; extreme values in validation change nothing |
| T7.2 | An odd row does not break prediction: an unseen category, every field empty and extreme values give a finite probability between 0 and 1, for both candidates |
| T7.3 | The inner split for tuning ([D-073](decisions.md#d-073)) is the last 6 matured months of each term inside training, edges tested as in T5.4; the search never receives a validation id (every id used to fit or score a trial is recorded and checked) |
| T7.4 | Same seed, same result ([D-074](decisions.md#d-074)): two trainings give the same hyperparameters and predictions; the budget is counted, 50 trials for LightGBM and 20 values of `C` for the logistic regression |
| T7.5 | Coverage rule ([D-070](decisions.md#d-070)): 200 defaults in training and 200 in validation is covered; 199 in either is not; a loan of an uncovered term gets "not covered", never a PD |

**T8 Tracking** (approved 2026-11-24)

| ID | What it checks |
|---|---|
| T8.1 | The MLflow server starts in compose and answers; its metadata are in the `mlflow` database of our Postgres, not in a file inside the container |
| T8.2 | A run with a small artefact survives recreating the MLflow container. Marked `destructive`, like B4 |
| T8.3 | No run without its required fields: one function logs every run and refuses, naming the field, if the commit, snapshot hash, seed, library versions or metrics with intervals are missing (one case per field); a small real training read back from the server carries all of them |
| T8.4 | The model is rebuilt from what a run records (snapshot version, seed, hyperparameters) and gives the same predictions as the stored model |

**T9 Model comparison** (approved 2026-11-24)

| ID | What it checks |
|---|---|
| T9.1 | The paired bootstrap ([D-075](decisions.md#d-075)) on cases with a known answer: a clearly better model wins, an identical one does not (difference zero in every resample), a clearly worse one loses; every resample keeps the number of defaults; same seed, same interval; the sign is reversed for a metric where lower is better (Brier) |
| T9.2 | The choice rule ([D-068](decisions.md#d-068)): LightGBM is chosen only if its interval against the logistic regression lies entirely above zero; if it touches zero the logistic regression wins, even with a higher mean AUC |
| T9.3 | The segments ([D-081](decisions.md#d-081)): F and G merged, covered terms only, quarters of validation; a segment with 49 defaults is merged with its neighbour and one with 50 is not; a model better overall but clearly worse in grade A fails; a tie in a segment passes; clearly worse but within the margin of [D-093](decisions.md#d-093) passes (case added 2026-11-24 |
| T9.4 | The signs ([D-080](decisions.md#d-080)): the nine coefficients of the logistic regression have the expected sign, and made-up data where a higher `int_rate` lowers risk make the check fail; LightGBM is trained with exactly the fixed list of constraints, logged in the run |

**T10 Behaviour** (approved 2026-11-24). The battery ([D-086](decisions.md#d-086)) is a function run on every model before promotion ([D-082](decisions.md#d-082)); these tests check that it does its job.

| ID | What it checks |
|---|---|
| T10.1 | Invariance: changing fields the model does not use (`id`, `emp_title`, `addr_state`) leaves the PD unchanged; a loan scored alone or in a batch gets exactly the same PD |
| T10.2 | Direction: on real validation loans, raising each of the nine features of [D-080](decisions.md#d-080) in its risk direction never lowers the PD, and the reverse for the protective ones |
| T10.3 | Minimum cases: a clearly good profile (grade A, FICO 800, `dti` 5, no delinquencies) gets a lower PD than a clearly bad one; every PD is between 0 and 1; empty optional fields are scored without error; an uncovered term gets no PD |
| T10.4 | Time: one prediction takes under 50 ms (p95) in process. Measured without the explanation here; extending it to include SHAP in the third pull request needs approval |
| T10.5 | Bad models fail: a constant model and a random model fail the battery |
| T10.6 | Data test: the model trained at T0 on the real data passes the whole battery |

**T11 Registry** (approved 2026-11-24). Integration tests against the MLflow of compose.

| ID | What it checks |
|---|---|
| T11.1 | Only a challenger that passes every rule is promoted: the alias `champion` moves to it; one case per rule where only that rule fails (noise, a segment, a sign, the battery) leaves the alias where it was; the promotion function has no option to skip a rule |
| T11.2 | Every decision leaves evidence in the challenger's run, promoted or not: intervals, segments, battery results and, if rejected, the reason. Small values as tags and metrics (Postgres), the 1,000 differences, segment table and battery report as artefacts |
| T11.3 | Every promotion alerts: until Grafana (F6), a WARNING log message with the previous and new champion, plus a tag in MLflow |
| T11.4 | Rollback in one command (`make rollback MODEL=pd`): the alias returns to the previous champion, read from the tag written on each promoted version; predictions are again exactly those of that model; the rollback leaves evidence and alerts; with no previous champion it fails clearly and changes nothing |
| T11.5 | The first champion ([D-090](decisions.md#d-090)): with no champion, the chosen model is compared with the grade-only baseline under the same rules; if it does not beat it, the baseline is the champion |

**Images** (approved 2026-11-24), in group B where the image already lives.

| ID | What it checks |
|---|---|
| B5 (changed) | Both images, each against its own budget: `serve` at most 800 MB, `train` at most 1.5 GB ([D-078](decisions.md#d-078)); the rest of B5 (non-root, no `.env`, no secrets, right version) applies to both. If the measured images do not fit, the budgets are reviewed first |
| B7 | `serve` carries nothing of training: importing Optuna, SHAP or the full MLflow server fails inside it |
| B8 | A small model trained in `train`, saved and loaded in `serve` gives identical predictions |

**T12 LGD** (approved 2026-11-24)

| ID | What it checks |
|---|---|
| T12.1 | Only defaults with a known LGD enter: training and validation use only the rows with `lgd` of their split; good loans, unresolved loans and charge-offs younger than 12 months never enter (ids recorded, as in T7.3) |
| T12.2 | The baseline: the mean by grade equals the one computed by hand on training and is applied as it is to validation |
| T12.3 | The baseline can win: with made-up data where LGD is pure noise no candidate beats the mean by grade on RMSE with the paired bootstrap, and the baseline is the champion; with data where LGD clearly depends on a feature, the candidate wins |
| T12.4 | The level by segment rules: a candidate with a good RMSE but a clearly wrong mean LGD in one grade fails the segment rule of [D-081](decisions.md#d-081) |
| T12.5 | Always between 0 and 1: extreme inputs give a prediction in [0, 1] (the label can fall outside, as the -0.6 of T5.15, and the linear regression extrapolates) |
| T12.6 | Data test at T0: trained on the 992 training rows and validated on the 344; logs the RMSE, the interval against the baseline and the champion; fixes no winner, but the mean predicted LGD in validation lies inside the interval of the observed mean |
| T12.6 (changed 2026-11-24, [D-094](decisions.md#d-094)) | Data test at T0: as above, with the level corrected on validation; logs the shift of each model and the gap before the correction; the champion's mean predicted LGD in validation is within 0.005 of the observed mean, and no shift exceeds 0.10 |
| T12.7 (added 2026-11-24, [D-094](decisions.md#d-094)) | The level correction on made-up data whose validation LGD is 0.10 above training: shift by hand, set by validation only, order unchanged, predictions in [0, 1], one shift per model, the baseline included |

#### How training works

```
training set version (features.parquet, T)
   |
   |  prepare_frame: the 30 fixed features + issue_d, label, lgd, split
   v
train_pd ------------------------------------------- train_lgd (defaults with lgd only)
   inner split of training (D-073)                      ridge over 20 alphas, LightGBM 50 trials
   logistic: 20 values of C, signs checked (D-092)      baseline: mean LGD by grade
   LightGBM: 50 Optuna trials, monotone (D-080)         level corrected on validation (D-094)
   Platt scaling on validation (D-076)                  chosen by RMSE with the paired bootstrap
   chosen: LightGBM only if clearly better (D-068)
   |                                                    |
   v                                                    v
log_run: one MLflow run per model, refused without commit, snapshot, seed,
         library versions or metric intervals (D-079)
   |
   v
register the chosen model as a new version of "pd" / "lgd"
   |
   v
promote: noise, segments (with margins, D-093), signs, battery (PD only)
   pass -> alias "champion" moves, WARNING alert, previous champion written on the version
   fail -> the champion stays; the reasons and the evidence stay in the run
```

| Module | Role |
|---|---|
| `model.py` | Learned preparation (`Prepare`), the PD and LGD model classes, coverage rule ([D-070](decisions.md#d-070)), signs and constraints ([D-080](decisions.md#d-080)) |
| `train.py` | The PD procedure: inner split, searches, Platt scaling, choice |
| `lgd.py` | The LGD procedure on the same machinery |
| `compare.py` | Metrics, paired bootstrap ([D-075](decisions.md#d-075)), segments and their margins ([D-081](decisions.md#d-081), [D-093](decisions.md#d-093)) |
| `battery.py` | The behavioural battery ([D-086](decisions.md#d-086)) |
| `explain.py` | The explanation of each PD: base value, one contribution per feature, the four main reasons ([D-083](decisions.md#d-083)); global importance |
| `card.py` | The model card of every registered version ([D-095](decisions.md#d-095)) |
| `business.py` | Buy rule, budget, choice of the minimum and realised return of F3 ([D-084](decisions.md#d-084), [D-085](decisions.md#d-085), [D-096](decisions.md#d-096)); kept as the history of F3 |
| `buy_rule.py` | The buy rule as a registered policy: the table of `a` and `c` and the grade baseline of a pair ([D-303](decisions.md#d-303), [D-309](decisions.md#d-309), [D-313](decisions.md#d-313)) |
| `value.py` | F7b business value: reconstructed cash flows of each note and annual return, the four investors and the monthly threshold (aimed at 1.4 x K, [D-317](decisions.md#d-317)), the shortfall of K, the paired bootstrap within months and the verdict ([D-300](decisions.md#d-300) to [D-311](decisions.md#d-311)) |
| `thresholds.py` | F7b: the threshold of the next month for the model, grade and random investors, from the month's listings and the champions ([D-304](decisions.md#d-304), [D-312](decisions.md#d-312)) |
| `monitoring/ladder.py` | F7b: the business value as the system knows it, month by month, in `monitoring.business` ([D-311](decisions.md#d-311), [D-314](decisions.md#d-314)) |
| `simulator/business_value.py` | F7b: `make business-value`, the single measurement with the final file ([D-305](decisions.md#d-305), [D-306](decisions.md#d-306), [D-310](decisions.md#d-310), [D-311](decisions.md#d-311)); run once by the workflow `business-value` on the photo ([D-315](decisions.md#d-315)), which it refuses if built before the new rule |
| `simulator/pair_change.py` | F7b: the scores of the month before rescored with a new champion pair, written as files on a system that still has its models and read by the single measurement ([D-318](decisions.md#d-318)) |
| `simulator/fingerprint.py` | F7b: the fingerprint of the system's decisions with no outcome, and its comparison with the local rehearsal, before the single measurement ([D-316](decisions.md#d-316)) |
| `simulator/demo_file.py` | F8: the file of the static demo, made by asking the live API about a fixed sample of the holdout, labelled with the decisions of the single measurement, checked against `result.json` and against the API ([D-244](decisions.md#d-244), [D-245](decisions.md#d-245)) |
| `tracking.py` | Run records and their check ([D-079](decisions.md#d-079)); the MLflow server of compose |
| `registry.py` | Storing, registering, promotion, alert and rollback ([D-082](decisions.md#d-082), [D-090](decisions.md#d-090)) |
| `pipeline.py` | `make train T=YYYY-MM`: the newest training set version at T, both targets, register and promote |

| Command | What it does |
|---|---|
| `make train T=2014-01` | Trains the PD and the LGD on the newest training set version at T, logs every model in MLflow, registers the chosen ones and tries to promote them |
| `make rollback MODEL=pd` | Puts back the champion before the current one ([D-090](decisions.md#d-090)); fails clearly if there is none. Then makes the buy rule match the new pair and writes the thresholds of the next month for it, as the end of the monthly flow would ([D-225](decisions.md#d-225), [E-121](errors.md#e-121)) |
| `python -m credit_risk.registry champion pd` | Prints the version of the current champion |

**MLflow** ([D-079](decisions.md#d-079), [D-091](decisions.md#d-091)). The server runs in compose from our own `train` image (`python -m credit_risk.tracking server`), with its metadata in a database `mlflow` of our Postgres (created on start if missing) and its artefacts in the named volume `mlartifacts`, served through the server (`--serve-artifacts`), so a client never needs the volume. UI at http://localhost:5000. A model is stored as `model/model.joblib` in the artefacts of its run and registered under `pd` or `lgd`; the alias `champion` names the model in use. Each promoted version carries the tags `previous_champion` and `promoted_at`; each decision writes on the challenger's run the tags `promotion.outcome`, `promotion.reasons` and `rule.<rule>`, the metrics `promotion.*`, and the artefact `promotion/evidence.json` (the 1,000 bootstrap differences, the segment table, the battery report).

**Images** ([D-078](decisions.md#d-078)). Built by `make build` from one Dockerfile:

| Image | Target | Content | Size (sum of layers, 2026-11-24) | Budget |
|---|---|---|---|---|
| `credit-risk:serve` | `serve` | The package with the main dependencies: polars, scikit-learn, LightGBM, mlflow-skinny | 752 MB | 800 MB |
| `credit-risk:train` | `train` | The same plus the group `train`: full MLflow (server), Optuna, SHAP | 1,229 MB | 1,500 MB |

Both share the `runtime` base, which adds the OpenMP runtime LightGBM needs (`libgomp1`, [E-027](errors.md#e-027)). B7 checks that nothing of training reaches `serve`; B8 trains a model in `train`, registers it in MLflow and loads it in `serve` with the same predictions.

**Measured at T0 = 2014-01** (real data, first training set version; 36-month loans only):

| | Value |
|---|---|
| Training / validation | 7,733 loans (1,019 defaults) / 4,324 loans (429 defaults) |
| PD, validation AUC | logistic regression 0.677, LightGBM 0.680, baseline (grade) 0.636 |
| PD, LightGBM against logistic | AUC difference interval [-0.013, +0.020]: touches zero, so the logistic regression is chosen ([D-068](decisions.md#d-068)) |
| PD, AUC interval width | about ±0.014, as estimated when the 200-default minimum was fixed ([D-070](decisions.md#d-070)) |
| PD, logistic regression signs | `pub_rec` and credit history came out with the wrong sign and were removed ([D-092](decisions.md#d-092)) |
| PD, promotion | The logistic regression beats the baseline on every rule and becomes the first champion ([D-090](decisions.md#d-090), [D-093](decisions.md#d-093)) |
| LGD, level before the correction | every model about 5 points too low: mean predicted 0.592 against 0.642 observed, interval [0.620, 0.664]; the LGD rises with the listing year, 0.50 (2007) to 0.64 (2010) |
| LGD, level correction ([D-094](decisions.md#d-094)) | ridge +0.050, LightGBM +0.054, baseline +0.050 |
| LGD, validation RMSE | before the correction: ridge 0.2216, LightGBM 0.2241, baseline 0.2214; after: 0.2157, 0.2176, 0.2156 |
| LGD, promotion | No candidate beats the baseline: the mean LGD by grade is the champion ([D-087](decisions.md#d-087)) |
| Whole retrain (both targets, every search, MLflow) | about 40 seconds |

### Third pull request: explanations and business

Tests approved before any code was written; catalogued in [tests.md](tests.md).

**T13 Explanations** (approved 2026-11-24)

| ID | What it checks |
|---|---|
| T13.1 | Additivity for the logistic regression, LightGBM and the baseline: base value plus contributions equals the log-odds of the calibrated PD (relative and absolute tolerance 1e-9), on validation loans and odd rows (every optional field empty, an unseen category, extreme values) |
| T13.2 | They are real SHAP values: our contributions equal those of the `shap` library (`LinearExplainer` with the training rows as background, `TreeExplainer`) within 1e-6. Runs where `shap` is installed (CI, the test and train images), never in `serve` |
| T13.3 | One contribution per original feature: one-hot columns and "was missing" columns are summed into their feature; the vector has exactly the 30 features; a feature the model does not use contributes 0 (the baseline: everything but the grade) |
| T13.4 | The four main reasons are the four largest contributions in absolute value, with their sign and the feature's value; ties keep the order of the features; a case by hand. A loan with no PD gets no reasons, and a feature with no contribution is no reason |
| T13.5 | The reasons make sense: for the clearly bad profile of the battery the main reason raises the PD, for the clearly good one it lowers it, for both candidates |
| T10.4 (changed) | One prediction **with** its explanation takes under 50 ms (p95) |

#### How explanations work

Each PD is explained as a base value plus one contribution per feature, in log-odds, computed without the `shap` library so that `serve` stays light ([D-078](decisions.md#d-078), B7):

| Model | Contribution of a column | Base value |
|---|---|---|
| Logistic regression, baseline | coefficient x (value - its mean on training) | intercept + coefficients x training means |
| LightGBM | LightGBM's own `pred_contrib` (the tree algorithm of `shap.TreeExplainer`) | the last column of `pred_contrib` |

Then Platt scaling (`a x raw + b`) multiplies every contribution by `a` and turns the base into `a x base + b`. The columns made from one feature (one-hot categories, the "was missing" column) are summed into that feature, so every explanation has the same 30 features and a feature the model does not use contributes 0. The four main reasons are the four largest contributions in absolute value; ties keep the order of the features, and a zero contribution is never a reason. For LightGBM the raw log-odds of the PD are now read directly from the model (`raw_score`), the exact sum of its contributions, instead of the log-odds of its probability.

**T14 Model card** (approved 2026-11-24)

| ID | What it checks |
|---|---|
| T14.1 | Every registered version has its `model_card.md` in the artefacts of its run, champion or not (the chosen model and the baseline of each target), with every section in order |
| T14.2 | A card missing any of its sections is refused, naming the section |
| T14.3 | The numbers of the card are those of the run: metrics with intervals, training set version, run, and the counts of loans and defaults, which also match a count by hand |
| T14.4 | The global importance is the mean absolute contribution on validation, by hand on a small case (covered terms only), largest first |
| T14.5 | Each card carries what is particular to its model: the features removed by [D-092](decisions.md#d-092) for the PD, the level shift of [D-094](decisions.md#d-094) for the LGD |
| T14.6 | Data test: the cards in `docs/model_cards/` are those of the T0 champions, generated by the same function (title, run and commit aside) |

#### Model cards

Every version registered by `make train` gets a `model_card.md` in its run ([D-095](decisions.md#d-095)), built by `credit_risk.card` from what the run recorded and from the stored model: the model and its training set, intended and not intended uses, counts, metrics with intervals, the promotion verdict, segments, battery, global importance (mean absolute SHAP contribution on validation), features left out on purpose and known limits. The runs now also record the counts of loans and defaults of each split (`rows.*`, `defaults.*`). The cards of the T0 champions are in [`docs/model_cards/`](model_cards/): the logistic regression for the PD and the grade-only baseline for the LGD.

**T15 Buy rule and business metric** (approved 2026-11-24)

| ID | What it checks |
|---|---|
| T15.1 | Scheduled interest with the amortisation formula, by hand: 36 months at 7% gives 0.111 and at 20% gives 0.338 (the examples of [D-084](decisions.md#d-084)); a rate of 0% gives 0 |
| T15.2 | Expected return = (1 - PD) x scheduled interest - PD x LGD, by hand on the two examples of [D-084](decisions.md#d-084) (0.083 and 0.103); a loan with no PD (term not covered) is never bought |
| T15.3 | Budget ([D-085](decisions.md#d-085)): K is 10% of the loans listed the month before, rounded down; loans that pass are bought in listing order until K and the rest are skipped; one 25 dollar note per loan |
| T15.4 | Realised return by hand: a paid loan, a defaulted one with recoveries and collection fee, and idle money counted as zero; return = (received - invested) / budget |
| T15.5 | The minimum is chosen on validation only, from a fixed grid, as the one with the highest realised return under the same budget (a tie goes to the smallest); the ids used are recorded |
| T15.6 | On made-up data where our PD is informative and the baseline's is not, our investor earns more with exactly the same budget every month |
| T15.7 | Data test ([D-096](decisions.md#d-096)): the T0 champions against the baseline on the loans listed from 2014-02 to 2015-01, with their final outcomes; records realised default rate, loss and net return at caps of 5%, 10% and 20%; fixes no winner; checks the same budget, that everything bought is covered and listed in that year, and that nothing of that year chose the minimum |

#### Buy rule and business metric

`credit_risk.business` ([D-084](decisions.md#d-084), [D-085](decisions.md#d-085), [D-096](decisions.md#d-096)). For each loan, scheduled interest from `int_rate` and `term` (amortisation), expected return `(1 - PD) x scheduled interest - PD x LGD`. Each month at most K notes of 25 dollars, K = 10% of the loans listed the month before; loans with an expected return at or above the minimum are bought in listing order (the order of their ids) until K. A note receives its share of `total_pymnt` less the collection fee; the net return is (received - invested) over the money available, so idle money counts as zero. It is the total over the life of the loans, not annualised (all are 36-month loans). The minimum is chosen from a grid from -0.10 to 0.30 in steps of 0.005, on validation only; the realised return is measured on the loans listed in the 12 months after T0.

Measured at T0 by T15.7 (2026-11-24), loans listed from 2014-02 to 2015-01, same budget for both investors every month:

| Cap | Investor | Minimum | Notes | Budget ($) | Default rate | Loss | Net return |
|---|---|---|---|---|---|---|---|
| 5% | model | +0.145 | 11,478 | 294,375 | 0.198 | 0.076 | +0.0899 |
| 5% | baseline | +0.105 | 11,775 | 294,375 | 0.176 | 0.067 | +0.0895 |
| 10% | model | +0.135 | 21,301 | 588,900 | 0.186 | 0.071 | +0.0846 |
| 10% | baseline | +0.105 | 23,556 | 588,900 | 0.177 | 0.067 | +0.0895 |
| 20% | model | +0.120 | 37,656 | 1,177,975 | 0.173 | 0.065 | +0.0749 |
| 20% | baseline | +0.100 | 45,942 | 1,177,975 | 0.166 | 0.063 | +0.0870 |

At T0 our model does not beat the grade baseline on realised return: about equal at 5%, worse at 10% and 20%. It picks a higher minimum on validation, buys fewer notes (idle money earns zero), and the notes it buys default more often, so the better ranking of the PD (AUC 0.677 against 0.636) does not turn into better choices under this rule. It is reported as measured, and the rule is reviewed in a later step ([D-097](decisions.md#d-097)).

---

## 6. F4 Automation

The decisions of F4 (2026-11-24) are [D-098](decisions.md#d-098) to [D-108](decisions.md#d-108). Scope ([D-098](decisions.md#d-098)): step 4.1 plus a simulated clock; step 4.2 moves to F5 as the replayer that calls the API ([D-008](decisions.md#d-008)). Two pull requests: (1) the flow and Prefect in docker compose; (2) the clock, the retraining cadence and the alerts.

**The design in one page**

| Topic | Decision |
|---|---|
| Orchestrator | Prefect 3: server and worker in compose ([D-099](decisions.md#d-099)) |
| Installation | `train` dependency group; FastAPI, python-dateutil and python-slugify downgraded, no known vulnerability; server and worker from the `train` image ([D-103](decisions.md#d-103)) |
| Tasks | Cut where the result is stored; only identifiers travel; PD and LGD apart ([D-100](decisions.md#d-100)) |
| Publishing | Not a task of the system: the simulator runs before the flow ([D-043](decisions.md#d-043), [D-105](decisions.md#d-105)) |
| Loading | Catches up every delivered month up to the one asked ([D-104](decisions.md#d-104)) |
| Idempotency | Key (model, training set version, commit) as tags of the registered versions; promotion in two phases ([D-101](decisions.md#d-101)) |
| Retries | Only transient failures: 3 attempts after 10, 30 and 90 s; anything else stops the flow ([D-102](decisions.md#d-102)) |
| Cadence | Every month is loaded; versioning and retraining in January, April, July and October; a parameter ([D-106](decisions.md#d-106)) |
| Clock | An `advance` flow of the simulated world: publishes the next month, runs the system's flow, then records the month in `sim.clock`; `replay` loops it; schedule paused by default ([D-107](decisions.md#d-107)) |
| Alerts | Table `ops.alerts`: failed flows, promotions, rejections, rollbacks; the channel comes with Grafana in F6 ([D-108](decisions.md#d-108)) |

### First pull request: the flow

```
 simulator (simulated world, D-043)         system (Prefect flow "monthly", D-100)
 make publish PERIOD=...                    load ---> version ---> train-pd ---> train-lgd
   writes data/landing/YYYY-MM/*.csv.gz       |          |             |              |
                                            Postgres   training      MLflow:         MLflow:
                                            raw, clean sets +        runs, registry, same for
                                            (D-104)    manifest      promotion       the LGD
```

`credit_risk.flows` holds only coordination: each task is one call to a function of `src/` (`ingest.catch_up`, `snapshot.build`, `pipeline.retrain_pd`, `pipeline.retrain_lgd`), and the tasks hand on a month, a training set version, a registered version and the covered terms. The flow's folders are a parameter (`Paths`, a pydantic model so the server can send it as JSON, [E-038](errors.md#e-038)). `python -m credit_risk.flows run 2014-01` runs it in process; `serve` registers the deployment `monthly/monthly` and waits for runs (the `worker` service); `server` creates the database `prefect` and starts the Prefect server (the `prefect` service, web interface on `localhost:4200`). `make flow PERIOD=2014-01` published with the simulator and then sent a run through the server (replaced in the second pull request by `make advance` and `make replay`, [D-107](decisions.md#d-107)).

**Compose.** Two services from the `train` image ([D-103](decisions.md#d-103)): `prefect` (server, metadata in the database `prefect` of our Postgres) and `worker` (environment pointing at `postgres`, `mlflow` and `prefect` inside the compose network). The worker reads the deliveries from `./data/landing`, read only, and writes reports and training sets to a volume of its own. The `train` image carries the commit of its code (`CREDIT_RISK_COMMIT`, a build argument passed by `make build` and CI), needed by the key of [D-101](decisions.md#d-101).

**Idempotency of training ([D-101](decisions.md#d-101)).** `pipeline.retrain_pd` and `retrain_lgd` first ask the registry for a challenger tagged with the same training set and commit. If there is one, nothing is trained: the version is reused and its promotion finished if needed. If not, any finished run of that key left by an earlier attempt is marked `FAILED` and `orphan`, and the model is trained. The baseline is registered before the challenger. `registry.promote` writes the verdict, evidence and what it was judged against first (`promotion.decision`), then moves the alias, then writes `promotion.outcome`; a second call returns the stored verdict.

**Retries ([D-102](decisions.md#d-102)).** `flows.is_transient` decides: `psycopg.OperationalError`, and MLflow requests that got no answer, timed out or got a 5xx answer. Every task has `retries=3`, `retry_delay_seconds=[10, 30, 90]` and `retry_condition_fn` built on it.

**Measured** (2026-11-24, cloud machine): on the made-up source of the tests (56 months, 3,300 matured loans, about 1,000 defaults), loading every month takes about 15 s, a second catch-up with nothing changed 0.2 s, PD and LGD with 3 search trials about 15 s; the whole flow about 30 s. The `train` image is 1,387 MB (budget 1,500 MB).

**Tests** (T16): retry classification and counts (T16.1, T16.2); the idempotency key, the orphan runs and the idempotent promotion (T16.3 to T16.5); PD and LGD apart give the same models (T16.6); the whole cycle on small data (T16.7); a critical validation failure stops the flow (T16.8); running again duplicates nothing (T16.9); the Prefect server, its database and a run through the deployment (T16.10). B7 also checks that `serve` cannot import Prefect. Unit tests run MLflow on a local SQLite store ([E-037](errors.md#e-037)).

| Error | What happened |
|---|---|
| [E-037](errors.md#e-037) | SQLAlchemy deprecation warning from MLflow's SQLite store, turned into an error; ignored for that message only |
| [E-038](errors.md#e-038) | A dataclass parameter could not be rebuilt from JSON by the server; now a pydantic model |
| [E-039](errors.md#e-039) | The first flow imported the simulator; T1.11 caught it; [D-105](decisions.md#d-105) |
| [E-040](errors.md#e-040) | T16.8 expected raw unchanged; raw keeps deliveries by design ([D-044](decisions.md#d-044)) |
| [E-041](errors.md#e-041) | Prefect could not create its home folder in the image (users without home); `PREFECT_HOME=/tmp/prefect` |

### Second pull request: the simulated clock, cadence and alerts

```
 simulated world (credit_risk.simulator)          system
 flow "advance" (deployment advance/advance,      flow "monthly" (subflow)
 every 10 min, paused; or make advance)             load                       every month
   1. sim.clock -> next month (2014-01 if empty)    if Jan, Apr, Jul, Oct (D-106):
   2. publish its delivery (history on first run)     version -> train-pd -> train-lgd
   3. run "monthly" for it  ----------------------->  verdicts -> ops.alerts (promoted, rejected)
   4. only then write the month in sim.clock        on failure -> ops.alerts (flow_failed)
 flow "replay" (make replay TO=YYYY-MM): advance until TO
```

**Clock ([D-107](decisions.md#d-107)).** `credit_risk/simulator/clock.py` keeps "now", the last completed month, in the one row of `sim.clock`, a schema of the simulated world that the system never reads (T17.3). `advance` publishes the next month (`publish(..., since=month)` writes only its own files; the first run writes the whole history), runs `flows.monthly` as a subflow and writes the month only after it succeeds: a failure leaves the clock where it was and the next `advance` repeats the month. A new compose service, `clock`, serves the deployments `advance/advance` (interval of 10 minutes, paused: switch it on in the Prefect UI to watch the system live on its own) and `replay/replay`. It reads the source file read only from `./data/raw` and writes the deliveries to the volume it shares with the worker, so the worker no longer mounts `./data/landing`. `make advance` and `make replay TO=2014-12` send runs through the server and wait for them.

**Cadence ([D-106](decisions.md#d-106)).** `flows.retrains(period, cadence)`; `monthly` takes `cadence` (default `quarterly`), loads every month and returns after `load` in the months that do not retrain. Its summary carries `retrained` and the flow run id.

**Alerts ([D-108](decisions.md#d-108)).** `credit_risk/alerts.py` writes `ops.alerts` (migration `20261124150000`): kind, severity, month, flow, task, model, version, previous champion, message and details as JSON. The train tasks read the champion before and after training and record `rejected` (with the failed rules) and `promoted`; a unique index on kind, model and version keeps a verdict from being recorded twice when a month runs again. The `on_failure` hook of `monthly` records `flow_failed` with the month, the failed task and the error; it waits up to 15 s for the server to record the failed task ([E-042](errors.md#e-042)). `python -m credit_risk.registry rollback pd` records `rolled_back`, and another for the buy rule when it follows the pair ([D-225](decisions.md#d-225)). The API records `no_threshold` (error) once per month and pair when it serves a month that has thresholds, none of them for the pair and rule in use ([E-121](errors.md#e-121)). A training whose hyperparameter search has no trial with a score keeps the champion for the month and records `training_skipped` (error, [D-226](decisions.md#d-226), [E-122](errors.md#e-122)). Until F6, the alerts are read with SQL: `SELECT at, kind, severity, period, task, model, version, message FROM ops.alerts ORDER BY at DESC;`.

**Measured** (2026-11-24, cloud machine): the clock story of the integration tests (four advances on the made-up source, two of them retraining, one failing) takes about 60 s. The real year of T17.9 (empty clock, 2014-01 to 2014-12, real file, real number of trials) took 25 min (1,487 s; the first month publishes and loads the whole history since 2007-06): 12 months, 4 training sets, no failed flow. Verdicts:

| Retraining | PD challenger | LGD challenger |
|---|---|---|
| 2014-01 | v2 promoted (against the baseline, [D-090](decisions.md#d-090)) | v2 rejected: not better than the noise; the baseline stays champion ([D-087](decisions.md#d-087)) |
| 2014-04 | v3 rejected: not better than the noise, a key segment clearly worse | v3 rejected: not better than the noise |
| 2014-07 | v4 promoted | v4 rejected: not better than the noise |
| 2014-10 | v5 promoted | v5 rejected: not better than the noise |

At the end of 2014 the PD champion is v5 and the LGD champion is still the mean by grade (v1): as at T0 ([D-087](decisions.md#d-087)), no LGD model beats it. Every verdict has its alert in `ops.alerts`.

**Tests** (T17): cadence (T17.1); the failure hook (T17.2); the system never touches `sim` (T17.3); advance from an empty clock (T17.4); a failed advance repeats its month (T17.5); only cadence months retrain (T17.6); every event in `ops.alerts` once (T17.7); the deployments and `replay` (T17.8); a real year, 2014 (T17.9).

| Error | What happened |
|---|---|
| [E-042](errors.md#e-042) | The failure hook asked for the task runs before the server had recorded the failed task; it now asks again for up to 15 s |

---

## 7. F5 Deployment

The decisions of F5 (2026-11-24 and 2026-11-25) are [D-109](decisions.md#d-109) to [D-136](decisions.md#d-136). Scope ([D-109](decisions.md#d-109)): step 5.1 (the API), the old step 4.2 as a replayer that sends each month to the API ([D-098](decisions.md#d-098)), and step 5.2 (a versioned image published by CD). Three pull requests: (1) the API and the predictions table; (2) the replayer in the simulated clock; (3) the published image.

**The design in one page**

| Topic | Decision |
|---|---|
| Models | The champions of the MLflow registry, by their alias `champion` ([D-110](decisions.md#d-110)) |
| New champions | The flow notifies `POST /admin/reload` after a promotion; the API also polls the aliases every 60 s; PD, LGD and buy rule are swapped as a whole, and a failed load keeps the set in use and alerts ([D-111](decisions.md#d-111)) |
| Answer | PD, LGD, expected loss in dollars (PD x LGD x EAD, EAD = amount funded) and as a rate, expected return, whether it passes the buy threshold, four main reasons, versions; the monthly cap stays with the investor ([D-112](decisions.md#d-112)) |
| Predictions table | `serving.predictions`: one row per prediction, columns for what is filtered, JSONB for the request, the features and the SHAP vector ([D-113](decisions.md#d-113)) |
| Duplicates | Unique (loan, PD version, LGD version); a repeat returns the stored answer ([D-114](decisions.md#d-114)) |
| Request log | One JSON line per request on stdout and one row in `serving.requests`; refused requests keep their body and errors ([D-115](decisions.md#d-115)) |
| Input | Listings as the provider delivers them (every column as text), cleaned with the code of the monthly load; 422 names the column ([D-116](decisions.md#d-116)) |
| Batch | Up to 1,000 loans, a result per loan; only a malformed batch is refused whole ([D-117](decisions.md#d-117)) |
| Access | API keys in `X-API-Key`, one list per permission (predict, admin), several valid at once; `/health` open ([D-118](decisions.md#d-118)) |
| Installation | FastAPI 0.150 and uvicorn in the main dependencies, one lock ([D-119](decisions.md#d-119)) |
| Buy threshold | The buy rule is registered in MLflow like a model, chosen again when the champion pair changes ([D-120](decisions.md#d-120)) |
| Writing | Each prediction is written before it is answered, in the request's transaction; database down gives 503 ([D-121](decisions.md#d-121)) |
| Load test | Open load of 20 requests a second, p95 under 200 ms; capacity measured apart ([D-122](decisions.md#d-122)) |
| Investor | The replayer is the simulated investor, a step of `advance` after publishing a month and before the system's flow ([D-123](decisions.md#d-123)); from the month after T0 ([D-127](decisions.md#d-127)) |
| Purchases | Reported to `POST /purchases` and stored in `serving.purchases` ([D-124](decisions.md#d-124)), each naming the `prediction_id` of its answer ([D-126](decisions.md#d-126)) and its amount in notes of 25 dollars ([D-128](decisions.md#d-128)), by the client's own order number ([D-129](decisions.md#d-129)) |
| Investor failures | The API not answering is retried 3 times, then the clock stops; a refused listing is not bought and is counted ([D-125](decisions.md#d-125)) |
| Registry | GitHub Container Registry, with the token of each CI run; ECR in F7 ([D-130](decisions.md#d-130)) |
| Published images | `credit-risk-serve` and `credit-risk-train`, from the same commit, public ([D-131](decisions.md#d-131), [D-136](decisions.md#d-136)) |
| Tags | `sha-abc1234` (never rewritten) and `main` on every merge; `X.Y.Z` on a release tag `vX.Y.Z`, without building again ([D-132](decisions.md#d-132)) |
| Publication | A fifth CI job after the four pass on main, with the images they tested ([D-133](decisions.md#d-133)); Trivy blocks HIGH and CRITICAL first ([D-135](decisions.md#d-135)) |
| Smoke test | The published images answer a real prediction before `main` moves to them ([D-134](decisions.md#d-134)) |

### First pull request: the API and the predictions table

```
 monthly flow (Prefect)                                API (credit_risk.api, serve image)
 load -> version -> train-pd -> train-lgd              POST /predict, /predict/batch  (predict key)
                       |           |                     1. validate the listing (pydantic, strict)
                       v           v                     2. clean + features (same code as the load)
                    buy-rule (D-120): minimum on         3. PD, LGD, SHAP, EL, expected return,
                    validation for the champion pair        threshold of the buy rule
                       |                                 4. INSERT request + predictions, one
                       v                                    transaction, ON CONFLICT do nothing
                    reload: POST /admin/reload ------->  POST /admin/reload  (admin key)
                    (if a champion or the rule moved)      loads pd + lgd + buy_rule by alias,
                    failure -> ops.alerts reload_failed    swaps them in one assignment
                                                         poll every 60 s: same, if an alias moved
 MLflow registry: pd, lgd, buy_rule @champion  <-------  GET /health/live (process), /health (ready)
```

**The package.** `credit_risk.api` has five modules. `settings` reads the keys and options (`API_*`). `champions` keeps the set in use: `Holder.refresh()` loads PD, LGD and buy rule from the registry, checks their types, and replaces the set in one assignment under a lock, so a request reads one set from start to end (T18.9). `scoring` turns typed listings into answers with the functions of F3: `features.build_features`, `PDModel.predict_pd`, `LGDModel.predict_lgd`, `explain.explain` and `business.scheduled_interest`; the PD's model matrix is built once and shared with its explanation. `store` writes to Postgres through a pool of connections. `app` holds the endpoints, the key checks and the middleware that times each request, writes its log line and records refused requests. `python -m credit_risk.api` serves it with uvicorn, one process per container: a reload has to reach the process that serves, so the API grows by adding containers, never workers inside one.

**Input ([D-116](decisions.md#d-116)).** The body is a listing with the columns of the delivery contract (`contracts.LISTING_COLUMNS`), every value as text or null, exactly as the replayer reads the monthly file. A pydantic model built from the contract refuses unknown fields and requires `id` and every column the model reads (`features.INPUTS`), even when empty. Then `cleaning.convert` applies the rules of the monthly load and `build_features` builds the 30 features; a value the cleaning cannot convert is a 422 naming its column. A term the PD does not cover is answered with `covered: false` and no risk ([D-070](decisions.md#d-070)), and stored.

**The answer.**

```json
{
  "request_id": "...",
  "prediction": {
    "loan_id": 12345, "covered": true, "note": null,
    "pd": 0.143, "lgd": 0.83, "ead": 10000.0,
    "expected_loss": 1186.9, "el_rate": 0.1187, "expected_return": 0.071,
    "threshold": {"available": true, "minimum": 0.135, "passes": false},
    "reasons": [{"feature": "grade", "value": "D", "contribution": 0.41}, "..."],
    "versions": {"pd": "5", "lgd": "1", "buy_rule": "2", "api": "0.1.0"},
    "stored_earlier": false
  }
}
```

If the buy rule in use was chosen for another PD and LGD pair, or there is none yet, the risk is served and `threshold.available` is false (T18.10). The batch endpoint answers `{"results": [...]}` in the order sent, each item either `prediction` or `errors`.

**Tables** (migration `20261124180000`). `serving.requests`: one row per request (id, time, endpoint, client name, status, latency, number of loans, refused, versions; body and errors only when refused). `serving.predictions`: one row per loan and pair of models, linked to its request: versions, `covered`, PD, LGD, EAD, expected loss, rate and return, minimum and `passes`, base value, the SHAP vector of the 30 features, the four reasons, the features and the request as JSONB. Checks in the database: PD and LGD in [0, 1], and a covered row has PD, LGD and contributions. The unique constraint `predictions_once (loan_id, pd_version, lgd_version)` makes a repeat return the stored row, marked `stored_earlier` (T18.6). Request and predictions are written in one transaction before the answer leaves; if Postgres is down the answer is 503 and nothing is predicted (T18.7). Migration `20261124180100` adds the alert kinds `model_load_failed` (the API could not load a champion) and `reload_failed` (the flow could not notify the API).

**Buy rule ([D-120](decisions.md#d-120)).** `credit_risk.buy_rule`: after training, the task `buy-rule` reads the champion pair; if no buy rule is registered for it (tags `pd_version`, `lgd_version`), it chooses the minimum expected return on the validation split of the current training set with `business.choose_minimum` ([D-084](decisions.md#d-084)), at the cap K of [D-085](decisions.md#d-085), with a bootstrap interval of the net return, logs a run with the required fields ([D-079](decisions.md#d-079)), registers it as the model `buy_rule` and moves its alias; if one exists (a rollback to an earlier pair), the alias goes back to it. Then the task `reload` notifies the API when a champion or the rule moved. A failed notice does not fail the flow: it records `reload_failed` and polling catches up within 60 s (T19.2).

**Keys ([D-118](decisions.md#d-118)).** `API_KEYS_PREDICT` and `API_KEYS_ADMIN` hold `name:key` pairs separated by commas; a key has at least 32 characters, compared in constant time; only the name reaches logs and tables. The flow sends `API_ADMIN_KEY`, the replayer `API_PREDICT_KEY`. Rotation by hand in compose, with no moment without a valid key: (1) add the new key to the list and restart the API (both valid); (2) give the client the new key; (3) remove the old one and restart. In AWS (F7) Secrets Manager does these steps on its own.

**Health.** `/health/live` answers while the process runs (the compose healthcheck). `/health` answers 200 only when the champions are loaded and Postgres answers, with the versions in use and the time of the last load; otherwise 503 (T18.8).

**Compose.** A new service `api` from the `serve` image, port `127.0.0.1:8000`, with Postgres and MLflow in its environment; the worker gets `API_URL=http://api:8000` and the admin key. The interactive documentation is at `http://localhost:8000/docs`.

**Measured** (2026-11-24, cloud machine, one API process). Scoring one loan with its explanation and storing it: about 12 ms of work (31 ms before the changes of [E-044](errors.md#e-044)). Open load of 20 requests a second for 60 s (T18.13): p95 30 ms. Capacity with 20 clients always waiting: about 70 answers a second per process. A batch of 1,000 loans: about 1 s. For scale, Lending Club listed at most about 40,000 loans a month in 2018, under one a minute. The real delivery of 2014-02 (15,269 loans, models trained at T0) through the API in batches of 1,000 gives exactly what scoring the month in process gives (T18.15): 10,943 covered (36 months), minimum expected return +0.135, 2,915 pass the threshold.

**Tests** (T18 and T19): the full answer (T18.1); uncovered terms (T18.2); invalid input (T18.3); batches (T18.4); keys (T18.5); duplicates (T18.6); synchronous writing (T18.7); start and readiness (T18.8); reload (T18.9); threshold of another pair (T18.10); what is stored (T18.11); logs (T18.12); load (T18.13, changed by [D-122](decisions.md#d-122)); compose and the `serve` image (T18.14); a real month (T18.15); the buy rule in the flow (T19.1) and the notice to the API (T19.2). T16.8 and T17.6 now expect the tasks `buy-rule` and `reload`.

| Error | What happened |
|---|---|
| [E-043](errors.md#e-043) | Starlette's test client asks for `httpx2`; httpx kept and the warning ignored by its message |
| [E-044](errors.md#e-044) | The load test missed its objective: 31 ms of work per loan; polars called once per column, the PD's matrix built three times |
| [E-045](errors.md#e-045) | The first load test ran its clients in the server's process (the GIL) |
| [E-046](errors.md#e-046) | The real-month test dropped empty columns; the API rightly refused the loans |

### Second pull request: the simulated investor and its purchases

```
 simulated world: flow "advance" for month M                    system
   1. publish M (and the history on the first run)
   2. investor (replayer, D-123), if M is after T0 (D-127)
        listings of M, 1,000 at a time -------------------------> POST /predict/batch
                                         <-- prediction_id, risk, passes threshold
        K = 10% of the listings of M-1 (D-085)
        those that pass, in listing order, up to K, 25 dollars each
        order "M-loan", prediction_id, 25 ---------------------> POST /purchases
                                                                   -> serving.purchases
        record M in sim.invested
   3. the system's flow "monthly" for M (load; retraining in the cadence months)
   4. write M in sim.clock
```

**The investor** (`credit_risk.simulator.replayer`). It belongs to the simulated world, as the clock: in production the investor is a client of the API. Each month after T0 it reads the month's listings as the provider delivered them and sends them to `/predict/batch` in batches of 1,000; keeps the answers that pass the buy threshold; applies its cap with `business.buy` (the same function as the business metric of F3: K is 10% of the loans listed the month before, in listing order, [D-085](decisions.md#d-085)); and reports the purchases to `/purchases`. Its key is a predict key (`API_PREDICT_KEY`, client name `replayer`). It runs before the system's flow, so in a retraining month its loans are decided by the champions of the month before (T21.3). The month is recorded in `sim.invested` (migration `20261125090100`) with its counts; a month the clock repeats because the system's flow failed is not sent again, since the investor already acted on it.

**Failures ([D-125](decisions.md#d-125)).** No connection, a timeout or a 5xx answer of the API raises `ApiUnavailableError`, retried by Prefect three times after 10, 30 and 90 s; then `advance` fails and the clock stays. A listing refused with 422 is counted (`refused`) and not bought. A refused purchase stops the month (`InvestorError`): it would be a bug. Repeating a month buys nothing twice: predictions are stored once per loan and pair ([D-114](decisions.md#d-114)) and purchases once per order number ([D-129](decisions.md#d-129)).

**Purchases ([D-124](decisions.md#d-124), [D-126](decisions.md#d-126), [D-128](decisions.md#d-128), [D-129](decisions.md#d-129)).** Every answer now carries `prediction_id`. `POST /purchases` takes up to 1,000 purchases:

```json
{"purchases": [{"order_id": "2014-02-12345", "prediction_id": 8812, "amount": 25}]}
```

and answers 200 with one result per purchase, in order: `created` or `stored_earlier` with the stored purchase, or `refused` with 409 (the order number was used for another purchase) or 422 (unknown prediction, an amount that is not a positive multiple of 25, a client's share above the loan's amount, or a malformed purchase). A malformed request (empty, more than 1,000, a wrong key) is a 422 for the whole request. Each purchase is marked against the rule of its answer: `passes`, `below_minimum`, `no_threshold` or `not_covered`; exceptions are recorded, never refused. `credit_risk.api.purchases.judge` decides; the store reads what it needs and writes what it decides in the request's transaction, under a lock on the client's order and one on its share of the loan (`pg_advisory_xact_lock`), so two requests at once cannot both create an order or overfill a loan (T20.5).

**Table** (migration `20261125090000`). `serving.purchases`: one row per order, linked to its request and its prediction: client, order number, loan, amount (numeric, checked to be a positive multiple of 25), policy, time. Unique (client, order number).

**Compose.** The `clock` service gets `API_URL=http://api:8000` and `API_PREDICT_KEY`, and starts after the API is healthy.

**Measured** (2026-11-25, cloud machine). On the made-up source of the tests (about 15 listings a month), the clock story with the investor takes about 80 s, as before. The real year of T17.9 with the investor took 32 min (1,906 s, with the unit tests running at the same time; 25 min without the investor in F4), with the same verdicts as in F4 (PD champion v5, LGD still the mean by grade). Every listing from 2014-02 went through the API, with no refusal:

| Month | Listings | Pass the threshold | K | Bought |
|---|---|---|---|---|
| 2014-02 | 15,269 | 2,899 | 1,562 | 1,562 |
| 2014-03 | 16,513 | 3,344 | 1,526 | 1,526 |
| 2014-04 | 19,071 | 3,841 | 1,651 | 1,651 |
| 2014-05 | 19,099 | 2,897 | 1,907 | 1,907 |
| 2014-06 | 17,179 | 2,108 | 1,909 | 1,909 |
| 2014-07 | 29,306 | 3,844 | 1,717 | 1,717 |
| 2014-08 | 18,814 | 4,934 | 2,930 | 2,930 |
| 2014-09 | 10,606 | 2,789 | 1,881 | 1,881 |
| 2014-10 | 38,783 | 10,186 | 1,060 | 1,060 |
| 2014-11 | 25,054 | 5,036 | 3,878 | 3,878 |
| 2014-12 | 10,307 | 1,964 | 2,505 | 1,964 |

December is the opposite case: fewer loans pass than K, so all of them are bought and the rest of the budget stays idle ([D-085](decisions.md#d-085)). The months after a large one (2014-08 after 2014-07, 2014-11 after 2014-10) have a large K; the cap follows last month's listings, as [D-085](decisions.md#d-085) decided.

**Tests** (T20, T21): a purchase recorded (T20.1); order numbers (T20.2); refusals (T20.3); exceptions recorded (T20.4); the database's constraint, locks and transactions (T20.5); the investor's rule by hand (T21.1); months after T0, every listing once (T21.2); the champions of the month before (T21.3); failures (T21.4); purchases equal to the rule on the predictions (T21.5). T17.9 also checks the investor on the real year. T17.4 to T17.8 run with the API in a process of its own.

| Error | What happened |
|---|---|
| [E-047](errors.md#e-047) | The clock story expected several batches a month with batches of 40; a made-up month has 15 listings |

### Third pull request: versioned images in a registry

Continuous integration checks every change; continuous delivery keeps every version that passed as a product ready to run. Each merge to main ends with two images in GitHub Container Registry, named by their commit, that anyone can download and start. Deploying them somewhere (continuous deployment) comes with AWS in F7.

```
 merge to main --> CI on main: quality, tests, secrets, integration
                     | integration keeps the serve and train images it tested (D-133)
                     v only if the four pass
                   publish (the only job that may write packages):
                     1. load those images; build nothing
                     2. Trivy: a HIGH or CRITICAL with a fix, not in .trivyignore.yaml -> stop (D-135, D-265)
                     3. push ghcr.io/juangarridogarcia/credit-risk-{serve,train}:sha-abc1234
                        (a commit tag that holds another image -> stop; never rewritten)
                     4. pull them back by digest; they must be the tested images
                     5. smoke test (tests/smoke.py) on what was pulled -> stop if it fails
                     6. tag main on the same digests, in the registry (D-134)

 git tag v0.2.0 --> CI on the tag, then publish:
                     pull sha-<commit> (it must exist: merged to main first), Trivy,
                     smoke test, tag 0.2.0 on the same digests; nothing pushed (D-132)
```

A tag is a name on an image, as a branch is a name on a commit. Moving `main` changes no image: it moves the name to the newest one that passed everything, so `docker pull ghcr.io/juangarridogarcia/credit-risk-serve:main` always gives the last good version and `:sha-abc1234` gives exactly that commit, for ever.

**Built once.** The job `integration` already builds and tests both images. On main it saves them (`docker save`, an artefact of the run kept one day) with their image ids in `tested.json`; `publish` loads them and checks each id before pushing and again after pulling back. Pulling back by digest checks the registry itself: the upload, the permissions, the package.

**The program** (`ci/`, outside the package: no image carries it). `ci/tags.py` turns the ref and commit of the run into a plan: repositories (owner lowercased, since GHCR refuses capitals), commit tag, tag to move, and whether to push. `ci/publish.py` carries it out through `docker` and `docker buildx imagetools`; the final tag is put in the registry on the very manifest that was smoke tested, without pulling or pushing again (`imagetools create --prefer-index=false`, a carbon copy, [E-051](errors.md#e-051)). A failure at any step leaves `main` and every version where they were; an image that failed its smoke test stays in the registry under its commit, to be looked at.

**The smoke test** (`tests/smoke.py`). Under a compose project of its own and on free ports, it starts Postgres, the MLflow server (from train) and the API (from serve) with the images given, never building or pulling; applies the migrations; registers made-up champions as the API tests do; and requires the commit and version inside train, `/health` 200 and one `/predict` with PD, LGD and expected loss in range. Everything it started is removed at the end. It found a real bug on its first run ([E-048](errors.md#e-048)).

**Runs on main wait their turn.** Runs of pull requests are still cancelled by a newer push; runs of main and of tags are not, because a cancelled publication could leave `main` moved on serve and not on train.

**The Monday scan** (`security.yml`) now pulls the published `main` images and scans them with Trivy, instead of rebuilding them: a vulnerability found after publishing shows up there.

**Visibility ([D-136](decisions.md#d-136)).** Both packages are public. The manual step planned (switching each package to public after the first publication) was not needed: the packages, published by a workflow of this public repository with its token, were linked to the repository and took its visibility. Checked after the first publication: both pull without logging in, with the digests the publish job printed. A public package cannot be made private again.

**Tests** (T22; T22.5 added when CI showed the brakes untested): names and tags (T22.1); the rules of the workflows (T22.2); the smoke test on the images of the pull request, passing and failing (T22.3); the whole publication rehearsed against a throwaway registry in a container (T22.4); the brakes of the program, each made to fire with a registry in memory, and its command line (T22.5); the admin key of the API in compose, only where the monthly flow runs (T22.6, added after [E-056](errors.md#e-056)).

| Error | What happened |
|---|---|
| [E-048](errors.md#e-048) | The API in compose could not load its champions: the MLflow server refused its Host name |
| [E-049](errors.md#e-049) | The unit tests of delivery failed inside the test image: `ci/` and the workflows were not in it |
| [E-050](errors.md#e-050) | The smoke test, run inside pytest, left MLflow pointing to its own server, and the tracking tests after it failed |
| [E-051](errors.md#e-051) | In CI, moving `main` gave a new digest: the registry tool wrapped the image in a new index |
| [E-052](errors.md#e-052) | The integration job ran past its 25 minute limit and GitHub cancelled it, with every test passed |
| [E-053](errors.md#e-053) | A log test failed at random on main: a random request id contained the word it looked for |
| [E-054](errors.md#e-054) | The first publication was stopped by Trivy: two new HIGH findings in the Debian base image |
| [E-055](errors.md#e-055) | The smoke test of the first real publication could not start Postgres: the fresh machine of the publish job had never pulled it |
| [E-056](errors.md#e-056) | In the demo from the published images, the investor of 2014-02 bought nothing: the clock could not tell the API about the new buy rule |

---

## 8. F6 Monitoring

The decisions of F6 start at [D-137](decisions.md#d-137). Scope ([D-137](decisions.md#d-137)): one pull request per step of the playbook, in order: (1) drift and metrics, (2) Grafana dashboards and alerts with thresholds calibrated on history, (3) retraining triggered by those thresholds. F8 (a public interface, after F7) is kept in mind: dashboards that can be shown, read-only access to be decided then.

### First pull request: drift and metrics

The question of 6.1 is "how do we know the models are getting worse?", and the difficulty of this project is that the answer (default or not) arrives 3 to 5 years after the decision. So the monitoring has three layers, each available sooner than the next:

```
 month M of the simulation (after load, before training: task "monitor", D-145)

 1. drift of the loans listed in M          known at once
    30 features + PD, LGD, expected loss rate, as received and answered by the
    models (serving.predictions, D-141), against the reference of the pair of
    champions that answered (D-138): PSI, missing share, new values, KS (D-139)

 2. early warning of the cohort M - 17      known 17 months later
    loans that stopped paying within 12 months of issue, against
    PD x share of first-year defaults (by term and grade, at the PD's cutoff);
    ratio with a 95% Wilson interval; AUC on that label (D-143)

 3. real performance of the cohorts         known at term + 5 months
    M - 41 (36 months) and M - 65 (60 months): the metrics of promotion overall
    and by grade, LGD error and level, realised return of the purchases (D-144)
```

**The reference ([D-138](decisions.md#d-138), [D-142](decisions.md#d-142)).** Each pair of champions gets, once, the listings of the 12 months before its cutoff (the later training cutoff of its PD and its LGD), exactly as the provider delivered them (`raw.listings`), cleaned and scored with the API's own `scoring.score`. The training set is not used as reference: it holds loans listed at least 41 months before the cutoff, and against it every month would drift. Only the bins are stored (`monitoring.reference`, one row per variable): cut points or categories, the share of the reference in each bin, the missing-value bin, the range, and a fixed sample of 5,000 values for the KS statistic. Nothing reaches `serving.predictions`: the reference is compared with, never used to decide, the second written exception to [D-008](decisions.md#d-008). The flow's task `reference` builds it after training when the pair changed; `monitor` builds it for any pair that answered and has none (after a rollback, for example).

**The PSI ([D-139](decisions.md#d-139)).** For each bin, `(month share - reference share) x ln(month share / reference share)`, summed; every share floored at 0.01%. Numeric variables are cut at the deciles of the reference (a repeated cut point is kept once, so a variable that is almost always 0 makes two or three bins); categorical ones have one bin per category of the reference and one for categories never seen; both have a bin for missing values. Shares, not counts: a month of 40,000 loans does not drift more than one of 10,000, unlike a p-value. Our own code ([D-140](decisions.md#d-140)), `credit_risk/monitoring/drift.py`.

**What is stored ([D-146](decisions.md#d-146)).** Schema `monitoring`, one table per kind, each with checks that refuse impossible rows:

| Table | One row per | Main columns |
|---|---|---|
| `reference` | pair of champions and variable | cutoff, months, bins, shares, range, KS sample |
| `drift` | month, pair and variable | PSI, KS, missing share, new values |
| `early_warning` | cohort, term and PD version | loans, early defaults, expected, ratio and interval, AUC |
| `performance` | cohort, term, pair and segment (`all`, `grade=X`) | AUC, Brier, calibration error, LGD RMSE and level, purchases and realised return |

`monitor` replaces the month's rows in one transaction, so a month run again changes nothing (T27.3). If it fails, the month fails, `ops.alerts` gets a `flow_failed` naming the task, and the clock does not move (T27.4). A month with no predictions (T0, before the investor starts) is noted in the flow's summary.

**What the simulation can show.** The investor starts in 2014-02 and the simulation ends in 2018-12: early warning from 2015-07, about 18 matured cohorts of 36 months from 2017-07, and no matured 60-month cohort (the first would be 2019-07). For 60-month loans only the early warning exists; a known limitation, written in [D-144](decisions.md#d-144).

**Code.** `credit_risk/monitoring/` with `drift.py` (bins, PSI, KS), `outcomes.py` (first-year shares, Wilson interval, early warning, performance; pure) and `store.py` (the reference, the month, the SQL in `sql/first_year.sql`, `sql/cohort_outcomes.sql`, `sql/month_predictions.sql`). Migration `20261126090000_create_monitoring.sql`. The flow gets the tasks `monitor` and `reference`.

**Tests** (T23 to T28): drift by hand and on made-up loans (T23); the reference in the clock story, equal to the API's answers (T24); the early warning and real performance on loans written into Postgres with the months that matter (T25, T26); the tables and the task in the flow (T27); the first-year share and the drift of the real year 2014 (T28, local).

| Error | What happened |
|---|---|
| [E-057](errors.md#e-057) | The Wilson interval of a cohort with no early default started a hair above zero, which the table refuses |

**For F8** (noted, not built): the dashboards of 6.2 will read these tables; a public demo will need read-only access to them.

### Second pull request: dashboards and alerts

The question of 6.2 is "who finds out, and when?". 6.1 stores the measures; 6.2 decides which of them are alerts, sets the thresholds, shows everything in Grafana and sends the alerts to a person.

```
 month M, task "monitor" (D-145)
   measures of M ──> rules of alerting.py ──> ops.alerts          (same transaction)
                     thresholds.toml           one row per signal and month

 Grafana (docker compose, read-only role, login)
   dashboards System / Data / Model  <── monitoring.*, ops.*, serving.requests
   rule every 10 s: warnings and errors of ops.alerts, last 7 days
     └─> one message per alert_id, never repeated ──> Telegram (if its secrets are set)
```

**Where the rule lives ([D-147](decisions.md#d-147)).** In Python, in the flow: `monitor` applies `credit_risk/monitoring/alerting.py` to what it just measured and writes the alerts in the same transaction. The rules run inside the simulated clock (Grafana's own rules evaluate on real time), they are tested like the rest, and the triggered retraining of 6.3 will read the same table. Grafana only shows and delivers.

**What alerts ([D-149](decisions.md#d-149)).** Input drift never alerts: before T0 `initial_list_status` reached a PSI of 2.4 and `int_rate` 1.5 against a fresh reference, so an alert on them would ring every month. Four new kinds of `ops.alerts`, ten in all (migration `20261126130000_alerts_for_monitoring.sql`):

| Kind | Severity | Fires when | Signal (recorded once per month) |
|---|---|---|---|
| `prediction_drift` | warning | PSI of the PD, LGD or expected loss rate above its threshold | prediction and pair |
| `early_warning` | warning | the whole interval of observed / expected first-year defaults above 1.0 | term, PD version and cohort |
| `performance_drop` | error | a matured cohort's whole AUC interval below validation minus 0.01, whole calibration interval above 0.01, or LGD level error beyond 0.15 (whole cohort; grades are for the dashboard) | metric, term, pair and cohort |
| `lgd_level_shift` | warning | a new LGD needed a level correction beyond 0.15; the verdict is left to the usual rules ([D-151](decisions.md#d-151)) | model and version |

A value equal to its threshold does not alert. The intervals of the AUC and of the calibration error of each cohort are now stored in `monitoring.performance` (bootstrap of `compare.interval`, as at promotion); the validation AUC of the champion is read from its MLflow run.

**The thresholds ([D-150](decisions.md#d-150), [D-156](decisions.md#d-156)).** In `src/credit_risk/monitoring/thresholds.toml`, each with its reason; loading refuses a missing section or value, a value out of its possible range or a missing reason. They were calibrated by a study that reads only what was known at T0 (up to 2013-12) with the pair of champions trained at T0, and they are frozen for the simulation 2014 to 2018, which is their exam. The study, its rules, its findings and the exam are in [thresholds.md](thresholds.md). The main finding: the T0 model underestimates the first-year defaults of the newer cohorts (observed / expected 1.2 to 1.4 on the cohorts of 2011-12 to 2012-07), so the early warning was expected to fire from the start of the exam.

**Commands.** `make exam` replays 2014-01 to 2018-12 from an empty clock on a database of its own (`threshold_exam`, models `exam-`), with the real number of trials; it resumes where it stopped (`FRESH=1` starts again). `make calibrate` runs the study on that database (about a minute) and writes `reports/thresholds/summary.json`, `reports/thresholds/exam.json` once the exam is over, and the tables of `docs/thresholds.md`.

**Task runs ([D-154](decisions.md#d-154)).** A decorator, `flows.recorded`, wraps every task function: it times the call and writes one row per attempt to `ops.task_runs` (month, flow, task, flow run, attempt, start, seconds, completed or failed with the error; migration `20261126130100_create_task_runs.sql`). A failure to write it is logged and never fails the task. `reference_task` now takes the month, like the others. Since [D-230](decisions.md#d-230) ([E-126](errors.md#e-126)) the row is written when the task starts, as `running`, and a thread updates its `seen` every 60 seconds until the task ends and the same row gets its state; a running row silent for 5 minutes is a process that died. The panel "Failed attempts" counts it at once, and the next task to start marks it failed and records one alert `task_killed` (migration `20261214140000_task_runs_running.sql`). The stat panel "Task running now" shows the live tasks and their month. Since [D-232](decisions.md#d-232) ([E-127](errors.md#e-127)) the clock's own tasks, `publish` and `invest`, are recorded too, with the flow `advance`, and the flows `advance` and `replay` write `flow_failed` when they fail: not for a refusal (another advance runs, the world has ended), and not when a flow inside them already alerted the same failure.

**Grafana ([D-152](decisions.md#d-152), [D-153](decisions.md#d-153), [D-155](decisions.md#d-155), [D-208](decisions.md#d-208)).** Image of the project built from `grafana/grafana:13.3.2`, pinned by digest, keeping only its Postgres data source plugin and never installing plugins at start ([D-208](decisions.md#d-208), T41.3), on `127.0.0.1:3000`. Everything is provisioned from `grafana/` when it starts:

| File | What it holds |
|---|---|
| `provisioning/datasources/postgres.yaml` | The Postgres source, as `grafana_reader` |
| `provisioning/dashboards/dashboards.yaml`, `dashboards/*.json` | The three dashboards, in the folder "Credit risk", not editable in the interface |
| `provisioning/alerting/rules.yaml`, `policies.yaml`, `templates.yaml` | The delivery rule, its policy and the text of the phone |
| `start.sh` | Writes the contact point of each channel that is set and deletes the others ([E-058](errors.md#e-058)), then starts Grafana |

The dashboards: **System** (months loaded, failed attempts, last month, open errors, seconds per task, latest alerts, training sets), **Data** (PSI of every input by month, one variable in detail: PSI, KS, missing and new values; the variables that moved most), **Model** (PSI of the predictions with their thresholds, early warning by term with the line at 1, AUC with its interval, calibration error and LGD level, realised return, by grade, champions). The time axis is the simulated month (2013-06 to 2019-01). Since F7c the p95 latency and the answers of the API, which carry real time, are in a fifth dashboard, **API**, over the last 7 days ([D-236](decisions.md#d-236)): Grafana ignores the time of a panel in a dashboard of fixed time ([E-131](errors.md#e-131)). `credit_risk.monitoring.grafana.queries` takes out the SQL of every panel; T32.2 runs each one.

The role `grafana_reader` is created by a migration with no login (`20261126130200_create_grafana_reader.sql`): SELECT on `monitoring.*`, `ops.alerts`, `ops.task_runs`, `ops.training_sets` and `serving.requests`, read-only by default, 30 s statement timeout. `make migrate` then gives it its login with `GRAFANA_DB_PASSWORD` (`python -m credit_risk.monitoring.grafana`), so no password is in a migration. Grafana asks for the admin login (`GRAFANA_ADMIN_PASSWORD`); anonymous access and sign-up are off until F8.

**Delivery ([D-147](decisions.md#d-147), [D-148](decisions.md#d-148)).** The rule queries every 10 seconds the warnings and errors of `ops.alerts` of the last 7 days, one instance per `alert_id` with its kind, severity, month and message as labels; the policy groups by `alert_id`, waits 0 s, repeats every 8,760 hours (never in practice) and sends no "resolved" message, so each alert is sent once. If Grafana was down for less than 7 days, it sends what is pending when it comes back. Nothing older than the start of the database server is sent, so a session in AWS never sends the history of its photo ([D-263](decisions.md#d-263)). `info` alerts (rejections) are only shown. The text is a headline, the month, one plain sentence and a short link to the dashboard that explains it ([D-268](decisions.md#d-268)): `credit_risk/phone.py` writes the words beside each alert, and `templates.yaml` puts them together. With `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` set, alerts go to the Telegram chat; without them, Grafana starts with no channel. The tests use a webhook (`GRAFANA_WEBHOOK_URL`) to a receiver in the test process; a new warning took about 50 s to arrive under load.

**Tests** (T29 to T33): the rules and the thresholds file (T29); an injected change of the PD raises the alert, once (T30); the task runs in the clock story (T31); Grafana: provisioning, every panel's SQL, the read-only role, delivery once, no Telegram, no anonymous access (T32); the study does not look at the future, is reproducible, and the file follows its rules, and the exam (T33, data tests apart from T33.3 and the unit part of T33.1). Two independent databases built by the clock up to T0 gave exactly the same study.

| Error | What happened |
|---|---|
| [E-058](errors.md#e-058) | Grafana kept sending to a channel no longer configured: provisioned contact points stay in its volume |
| [E-059](errors.md#e-059) | The study stopped at its first LGD cutoffs: no matured loan, and a temporary table left open |
| [E-060](errors.md#e-060) | A new helper of T31 had the name of one the clock story imports |
| [E-061](errors.md#e-061) | The receiver of the delivery test left its socket open |
| [E-062](errors.md#e-062) | The study read `sim.clock`; T17.3 caught it |
| [E-063](errors.md#e-063) | The summary of the study was not copied into the test image |

**After the merge: PR #21 and the exam.** The merge of #20 did not publish its images: the smoke test, which runs only on main, gave compose an environment without the two new Grafana passwords ([E-064](errors.md#e-064)). PR #21 fixed it, together with two faults the exam found: the inner search of the LGD scored a term the PD does not cover, so every score was NaN at 2016-04 ([E-065](errors.md#e-065), a fault the real monthly flow would have hit too), and a fresh start of the exam kept the models of the previous one ([E-066](errors.md#e-066)). The images of the merge of #21 were published; the commit of #20 has none, by design ([D-134](decisions.md#d-134)). Their prevention tests came in the pull request of the exam: T22.7 (every variable compose requires is set by the smoke test) and T12.8 (the LGD search with an uncovered term).

The exam then ran 2014-01 to 2018-12 from an empty clock: 60 months, 20 retrainings, no month failed. Two lessons on running it. The cloud machine is suspended when the session is idle, so a long job must run as a task the session follows. And two LightGBM trainings on the same 4 cores slow each other down many times over (one fit took 0.4 s alone and 7.7 s beside another), which is why the first attempts looked so slow. Stopping it with SIGTERM left its API running alone and writing false alerts ([E-067](errors.md#e-067)); the exam now stops its API on SIGTERM.

The result is in [thresholds.md, section 6](thresholds.md#6-the-exam-2014-to-2018-with-the-thresholds-frozen): no false alarm on predictions or LGD (largest PSI 0.066 to 0.098 against 0.15 to 0.25), 35 early warnings and 20 performance drops on a PD that underestimates default more and more. The early warning saw the five cohorts it flagged fail at maturity 24 months later. Retraining did not fix it, because the labels arrive 41 months late; that is the subject of step 6.3.

| Error | What happened |
|---|---|
| [E-064](errors.md#e-064) | The publication of the merge of #20 stopped: the smoke test lacked the Grafana passwords |
| [E-065](errors.md#e-065) | The exam stopped at 2016-04: the LGD search scored a term the PD does not cover |
| [E-066](errors.md#e-066) | A fresh exam kept the models of the previous one |
| [E-067](errors.md#e-067) | Stopping the exam left its API running alone, writing false alerts |
| [E-068](errors.md#e-068) | One listing and a whole month gave the new features with a different last digit |
| [E-069](errors.md#e-069) | The test image lacked `docs/features.md`, which T35.8 reads |

**After PR #22: the study in CI ([D-157](decisions.md#d-157)).** PR #22 left `calibrate.py` out of the coverage measure, since only the data tests ran it. That was corrected: leaving code out reads like a way around the rule. Now the dates of the study travel as a `Calendar` (the real one is the default, so `make calibrate` gives the same files), its command line takes the folder to write into, and two tests at the end of the clock story run it whole on the made-up history: T33.5 the study with T0 at 2012-01 (nothing after 2011-12 is read, every part has rows, two runs agree, and on 15 loans a month the rules refuse to choose a threshold: the PSI of the PD reaches 3.03 by chance alone) and T33.6 the command line on a copy of `docs/thresholds.md`. No line of the package is left out of the coverage now.

**After PR #23: a fresh start is not an error ([D-158](decisions.md#d-158)).** On an empty registry the API used to write a `model_load_failed` error at every start, delivered to Telegram although nothing was wrong. Now, while the API has never loaded a pair and the registry has no PD or no LGD champion, it records one `no_champion_yet` of severity info (never delivered) for the whole wait; any other failure to load stays an error. Migration `20261128120000` adds the kind; tests T34.1 to T34.3.

**After PR #24: engineered features ([D-159](decisions.md#d-159) to [D-164](decisions.md#d-164)).** Until now the models received the 30 listing features as they come; nothing was built from them. Before step 6.3, the PD and the LGD are offered a closed list of seven candidates, each with a meaning an analyst can explain (payment to income, DTI after the loan, sub grade as a number...), computed in `features.py` from the 30 (`CANDIDATES`, `with_candidates`). `selection.py` chooses among them once, at T0: forward selection on the inner split of the training data, a candidate entering a step when the 80% paired bootstrap interval of its improvement is above zero, then one confirmation on validation by the rule of [D-075](decisions.md#d-075). The training functions take the list of features (`features=FEATURES` by default), and the directions of six candidates join those of [D-080](decisions.md#d-080) in `model.DIRECTIONS`. What is accepted becomes `features.ENGINEERED`, part of `FEATURES` for every retraining. `make features` writes `reports/features/selection.json` and the tables of [features.md](features.md); tests T35.1 to T35.8. Result at T0 (6 minutes): nothing is accepted, so the features stay the 30 of [D-063](decisions.md#d-063). Payment to income entered the selection of the PD (AUC 0.627 to 0.647 on the inner validation), but on validation it gave 0.682 against 0.677 with an interval of [-0.0002, +0.0104], which touches zero; no candidate improved the LGD.

**For F8** (noted, not built): the Model dashboard is the base of the demo; publishing it needs a decision on anonymous, read-only access.

### Step 6.3 Retraining on alerts and the level of the PD

The exam of 6.2 left one question: the PD predicts fewer defaults every year, the early warning sees it 17 months after listing, and a retraining cannot fix it, because it learns only from loans listed more than 41 months before. Step 6.3 answers with two things ([D-165](decisions.md#d-165) to [D-172](decisions.md#d-172)).

**When it retrains ([D-165](decisions.md#d-165), [D-167](decisions.md#d-167), [D-172](decisions.md#d-172)).** The quarterly calendar stays. In any other month, an `early_warning` or a `performance_drop` of the month starts the same retraining, with the same promotion rules, but only if the champion in service also misses: its own factor (below), measured on the recent cohorts, must be clear of the noise. An alert is about the version that scored the cohort at listing, up to 17 or 41 months before, so after a correction the same alerts keep coming for months about a problem the new champion already corrects; asking the champion avoids a retraining every month. The drift of the predictions alone never retrains: there are no outcomes yet to correct with.

```
 load -> monitor --(quarter month)--------------------------> version -> train-pd -> level -> train-lgd -> buy-rule -> reference [-> reload]
                 \--(other month) -> trigger --(fires)------/
                                             \--(does not)--> end (the alert stays in ops.alerts)
```

**The level of the PD ([D-166](decisions.md#d-166), [D-168](decisions.md#d-168) to [D-170](decisions.md#d-170)).** Every retraining, scheduled or triggered, measures a factor on the champion that the usual promotion leaves. The window is the six newest cohorts whose first year is known, listed from `M - 22` to `M - 17`; the champion scores their loans again from the features the API received, and the factor `c` multiplies its odds of default so that the first-year defaults it expects (PD times the share of defaults that come in the first year, as the early warning counts them) are the ones observed. On the odds every PD stays between 0 and 1 and the order of the loans does not change, so the AUC is the same; it is the same as adding `log c` to the intercept of the Platt scaling, so a corrected model is an ordinary model for the API, the explanations and rollback. The factor applies only if its 95% interval (the Wilson interval of the early warning, turned into factors) excludes 1; otherwise it is 1.

**How it reaches production ([D-171](decisions.md#d-171)).** Found while designing: the promotion rules ask a challenger to beat the champion's AUC beyond the noise, and a factor does not change the AUC, so a corrected model could never be promoted. So there are two steps. The retrained model is judged without the factor, as always. The champion that comes out gets its factor and, if it applies, a new version is registered (the same model with the factor, role `level`, tagged with its base version, its month, the factor and its interval) and promoted by its own rule: the factor clear of the noise and built on the champion in service. Its evidence and its card are in MLflow, its promotion in `ops.alerts`, and rollback goes back to the version it corrects.

**Code.** `credit_risk/level.py` (window, factor, corrected model, level version, trigger), `store.window_loans` and `sql/level_loans.sql`, `registry.promote_level`, the level paragraph of the model card, and the tasks `trigger` and `level` of `flows.monthly`.

**Tests** (T36): the factor on made-up cohorts (T36.1); the window and what is known at the month (T36.2); the level version and its rollback (T36.3); the promotion in two steps (T36.4); the rule of the trigger and the flow around it (T36.5); the flow retraining out of turn on a seeded alert (T36.6) and not retraining after a failed validation (T36.7); the exam again with the trigger (T36.8, local).

**The exam again (T36.8, [D-173](decisions.md#d-173)).** `make exam-level` replayed 2014 to 2018 with 6.3 beside the first exam, in 5 h 50 min. The trigger retrained in 9 of the 40 months it was asked, each a whole cycle, and 19 level versions were promoted. The level is mixed: the cohorts 2016-11 to 2017-07 went from an early-warning ratio of 1.38 to 1.07, but the cohorts 2015-08 to 2016-10 went from 1.10 to 1.46, because the first factors were fitted on the 2014 cohorts, which defaulted less than expected, and lowered the PD just before the defaults rose. The factor follows the level 17 to 22 months late. The design was kept as decided before the exam; tables and reading in [level.md](level.md).

## 9. F7 Closing

### Before step 7.1: CI back under its time limit

Reviewing what was left for F7 found that CI on main had been cancelled after PR #26: the job `integration` reached its 35-minute limit, and the images of #26 were never published ([E-070](errors.md#e-070)). The unit tests ran three times in each pull request, twice of them in that job. Each run now has one place ([D-174](decisions.md#d-174)):

| Job | What it does | Coverage |
|---|---|---|
| tests | `make test` | keeps `.coverage.unit` |
| image | builds the `test` image and runs the unit tests inside it, against the installed package | none |
| integration | builds `serve` and `train`, `make test-integration` (integration tests only, destructive last) | keeps `.coverage.integration` |
| coverage | after `tests` and `integration`: `make coverage` (joins both, at least 85% of branches) and `make diff-cover` (90% of changed lines) | the two reports in the run summary |

`quality` and `secrets` are unchanged; `publish` waits for the six jobs. Locally `make check` runs the same steps in one command. Measured in the cloud machine on 2026-11-29: the integration tests take 13 minutes (18 on the runners of GitHub); the slowest are the delivery of a Grafana alert (91 s), the rehearsal of the publication (89 s, its setup) and the latency test of the API (84 s). Tests T22.2 (changed) and T37.1 (new).

### Step 7.1: End to end and reproducibility

Two levels ([D-176](decisions.md#d-176)), both following the README's own commands, read by the tests from two blocks marked in it, so the guide cannot fall behind the code:

| Run | When | World | Commands (README block) | Checks |
|---|---|---|---|---|
| `e2e` job of CI | every pull request, required | made up, 2012-01 to 2012-04 | `make install`, `make synthetic`, `make build`, `make up`, `make replay TO=2012-04` (`e2e`) | clock, data in `raw` and `clean`, champions, API and stored prediction, purchases, monitoring, task runs, Grafana (T38.3) |
| workflow `reproducibility` | Mondays 06:00 UTC and by hand | the real file up to T0 | `make install`, `make data`, `make build`, `make up`, `make replay TO=2014-01` (`repro`) | training set, champions and every metric to 4 decimals equal to `reports/reproducibility/t0.json` (T38.5) |

**The world as configuration ([D-177](decisions.md#d-177)).** `SIM_SOURCE`, `SIM_SOURCE_SHA256` and `SIM_T0` choose the source file, its hash and the first month; empty, the world is the real one. `make synthetic` writes the made-up source of the integration tests, now in the package (`credit_risk.simulator.synthetic`), and points `.env` at it. The hash is checked before anything is published (T38.1).

**The reference.** `reports/reproducibility/t0.json` was written by `python -m tests.e2e.reproducibility --write` after a run of the `repro` block in the cloud machine, and checked by hand against the published results of T0 (section "How training works"): PD AUC 0.6773 (logistic, champion), 0.6804 (LightGBM), 0.6357 (grade baseline); LGD RMSE 0.2157 (ridge), 0.2176 (LightGBM), 0.2156 (grade baseline, champion); training set of 2014-01 with 7,733 training and 4,324 validation loans.

**Measured on 2026-11-29 in the cloud machine.** The made-up path: 3 min 33 s (build 82 s, up 25 s, replay of four months 93 s). The real path up to T0: 2.5 min after the download. The first run of T38.5 found a race in `make up`: the clock and the worker counted as ready before registering their deployments, so `make replay` right after could find none ([E-072](errors.md#e-072)); both now have a healthcheck that asks Prefect for them. After the fix, from an empty system: T38.3 passed its 8 checks and T38.5 its 3 (replay up to T0 in 148 s). Tests T38.1 to T38.5.

### Step 7.2: cloud and infrastructure as code, the base of the account

The system lives in AWS on demand ([D-178](decisions.md#d-178)): created to be shown or tested, destroyed afterwards. What stays is the base, `infra/bootstrap/`, a small Terraform ([D-182](decisions.md#d-182)) in Stockholm ([D-180](decisions.md#d-180), [D-211](decisions.md#d-211)):

| Piece | What it is | Why |
|---|---|---|
| `credit-risk-tfstate-<account>` | S3 bucket of every Terraform state: versioned, encrypted, never public, HTTPS only, lock in S3 | [D-183](decisions.md#d-183) |
| OIDC provider of GitHub | AWS trusts the tokens of GitHub Actions, audience `sts.amazonaws.com` | [D-181](decisions.md#d-181) |
| Role `credit-risk-github-plan` | read only (`ReadOnlyAccess`), any run of this repository: plans and the drift check | [D-181](decisions.md#d-181) |
| Role `credit-risk-github-apply` | creates and destroys the system, runs of `main` only; Stockholm only; roles of the system only under `/credit-risk/` and with the boundary `credit-risk-workload-boundary`; cannot touch the state bucket or the budget | [D-181](decisions.md#d-181) |
| Budget `credit-risk-monthly` | 10 USD a month before credits, e-mails at 25, 50, 100 % actual and 100 % forecast | [D-184](decisions.md#d-184) |

The images come from GHCR, so there is no ECR ([D-185](decisions.md#d-185)). The containers will run on ECS Fargate with RDS, a load balancer and S3 ([D-179](decisions.md#d-179)), in the second pull request of 7.2, with the expiry that destroys a forgotten system ([D-184](decisions.md#d-184)).

**How the base is created.** It is the one thing GitHub cannot create for itself, so the owner of the account runs it once from AWS CloudShell, signed in to the console, with no access key:

```bash
git clone https://github.com/JuanGarridoGarcia/credit-risk-mlops.git
ALERT_EMAIL=you@example.com credit-risk-mlops/infra/bootstrap/bootstrap.sh
```

The script installs Terraform 1.17.2 checked against its published hash, applies with a local state, and moves the state into the bucket it just created. Then GitHub needs the variable `AWS_ACCOUNT_ID` and the secret `BUDGET_ALERT_EMAIL`. Run again after a change to `infra/bootstrap`, it shows the plan and asks. `bootstrap.sh destroy` is the last teardown: it brings the state back and deletes the base.

**Checks.** `make infra-check` (job `infra`, every pull request): format, validation, tflint with the rules for AWS, Trivy on the configuration and `terraform test` with a simulated provider (T39.1, T39.2). `make infra-drift` (workflow `infrastructure drift`, Mondays, by hand and on pull requests touching `infra/`): the read-only role plans the base against the real account and must find nothing to change (T39.4), which also proves that GitHub enters without a key. Trivy found two things on the first run: a policy allowing `s3:*` (HIGH), narrowed to the five actions the system uses; and the bucket without access log (LOW), written as an exception next to the code with its reason, like the encryption key of [D-183](decisions.md#d-183). Tests T39.1 to T39.4.

### Step 7.2: cloud and infrastructure as code, the system

The system itself, on demand ([D-178](decisions.md#d-178)), comes in two pull requests ([D-193](decisions.md#d-193)): this one turns it on from T0 and off; the next restores a golden state of 2014 to 2018 at each start ([D-191](decisions.md#d-191)). Every part of compose goes to AWS ([D-186](decisions.md#d-186)), in Stockholm, under two Terraform stacks besides the base:

| Stack | Lives | What it holds |
|---|---|---|
| `infra/bootstrap` | until the last teardown | the state bucket, the trust in GitHub, the budget (step above) |
| `infra/data` | until the last teardown | `credit-risk-data-<account>`: the real file and its prepared copy, and under `sessions/` what each session writes, deleted after 2 days ([D-189](decisions.md#d-189)); Terraform refuses to destroy it |
| `infra/system` | from `aws-up` to `aws-down` | everything below, tagged `Stack=system` and with the name of its session |

```
 internet ── HTTPS ──> CloudFront (4 distributions, *.cloudfront.net; password function on mlflow, prefect, grafana)
                          │ VPC origin, header X-Service
 ┌─ VPC 10.40.0.0/16 ─────┼────────────────────────────────────────────────────────────────────────┐
 │  public subnets        │                     NAT gateway (one) ── internet gateway              │
 │                        v                         ^                                              │
 │  private subnets   internal ALB ──> api, mlflow, prefect, grafana     worker, clock             │
 │  (tasks, Fargate)       one service each, names <service>.credit-risk.local (Cloud Map)         │
 │                        │                                   │                                    │
 │  database subnets      └──> RDS Postgres 18 (no route out) └──> S3 (gateway endpoint, free)     │
 └──────────────────────────────────────────────────────────────────────────────────────────────── ┘
```

| Piece | Choice | Why |
|---|---|---|
| Network | tasks in private subnets with no public address; out through one NAT gateway; the database in subnets with no route out; S3 through a free gateway endpoint | [D-187](decisions.md#d-187) |
| Entry | four CloudFront distributions with HTTPS, reaching an internal load balancer through a VPC origin; the load balancer chooses the service by the header `X-Service` and accepts only CloudFront; a CloudFront Function asks for a user and password on every address, comparing the SHA-256 of the header: one password for MLflow, Prefect and Grafana, another for the API, which serves the live demo site and keeps its keys; nothing is cached | [D-188](decisions.md#d-188), [D-261](decisions.md#d-261) |
| Secrets | RDS makes and keeps its master password; the keys of the API, those of Grafana and the web password are new in each session, SecureString in Parameter Store, given to the tasks as references | [D-190](decisions.md#d-190) |
| Containers | ECS on normal Fargate, x86, one task per service, from the images of GHCR tagged with the commit | [D-192](decisions.md#d-192), [D-185](decisions.md#d-185) |
| Files | landing zone, training sets, validation reports and the cache of the simulator in the data bucket, under the session, through local mirrors; MLflow keeps its artifacts there too | [D-194](decisions.md#d-194) |
| Grafana | the image of the project with its provisioning inside, the same one compose runs | [D-195](decisions.md#d-195) |
| Names | Cloud Map, `credit-risk.local`, names live 10 s | [D-196](decisions.md#d-196) |
| Roles | under `/credit-risk/` with the boundary of the base; only MLflow, the worker and the clock have a task role, and they reach only the data bucket (since PR 2b, also the one-off tasks that restore and save a photo, below) | [D-181](decisions.md#d-181) |
| Kill switch | a Lambda that sets the services to zero and deletes the database, the load balancer, the NAT and its address, called by a schedule when the session ends ([E-099](errors.md#e-099)) and by an alarm above 10 GiB an hour through the NAT | [D-197](decisions.md#d-197) |

Sizes of the tasks (CPU units / MiB): API 512/1024, MLflow 256/1024, Prefect 512/1024, worker 1024/2048, clock 4096/8192, Grafana 256/512. The clock trains inside its own process, and a month that retrains needs 3.7 GB, so it has the size of a build in every session ([D-229](decisions.md#d-229), [E-124](errors.md#e-124)). The database is a `db.t4g.micro` in one zone, encrypted, with no backups kept and no deletion protection, so it is destroyed without a hand. About 0.47 USD an hour in all. A demo from the photo has a `db.t4g.large`, like a build ([D-223](decisions.md#d-223)): about 0.58 USD an hour. The four services behind the load balancer have 5 minutes from the start of a task before a failed health check counts against it ([E-101](errors.md#e-101)). MLflow runs one process and no job runner, which together with three more processes passed its 1 GB; the worker and the clock wait for Prefect before they start, since ECS starts every service at once; and compose gives each service the memory of its task here, so what does not fit fails locally first ([E-103](errors.md#e-103)).

**The code, ready for AWS.** The migrations run from the `train` image: `python -m credit_risk.migrate` runs dbmate on `db/migrations` (copied from its pinned image) and then the setup of Grafana's reader; it asks for TLS unless `POSTGRES_SSLMODE` says otherwise. MLflow takes its artifact destination from `MLFLOW_ARTIFACTS_DESTINATION`. The clock reads its prepared copy from `SIM_CACHE` when it is set, and `python -m credit_risk.simulator.clock prepare` makes it, which `aws-data` runs once on its runner so the clock in AWS only reads.

**Turning it on and off.** Four workflows, all from main only, taking turns in one group that never cancels a run halfway, each clearing a lock of the state left by a job that was cut:

| Workflow | When | What it does |
|---|---|---|
| `aws-data` | by hand, once | creates the data bucket, uploads the real file if it is not there after checking its hash, makes the prepared copy |
| `aws-up` | by hand, `hours` from 1 to 12 (4 by default) | refuses if `aws-ttl` is disabled; writes when the session ends before creating anything; creates everything with no service running, and checks that Terraform received every variable of the session as asked ([E-106](errors.md#e-106)); migrates; starts the services, with the same check; waits until each runs its task, healthy by its own check in ECS three times in a row, and answers through CloudFront (API 200, the others 401 without the password); replays up to T0 (up to 30 minutes, [E-105](errors.md#e-105)) and prints when each of its tasks finished; writes the addresses in the summary of the run. If any step fails, it first writes what ECS and the logs say about the services ([E-101](errors.md#e-101)), then destroys what it made |
| `aws-down` | by hand | destroys the system, never the data |
| `aws-ttl` | every hour, minute 23 | destroys the system once its session has ended; no end, an end it cannot read or one more than 12 hours away counts as ended |

After every destroy, `python -m ci.aws sweep` looks for anything of the system left in Stockholm, by its tags and by the kinds that cost, and for its CloudFront distribution in `us-east-1` (the search by tags is not allowed there, [E-088](errors.md#e-088)), and fails if it finds any. The search by tags lags behind deletes, so each resource it lists is asked to its own service and dropped only when that service says it is gone ([E-098](errors.md#e-098), [E-102](errors.md#e-102)). Any failure opens or comments an issue, "AWS: the system may still be on", assigned to the owner. If GitHub cannot turn the system off, the kill switch does it when the session ends ([D-197](decisions.md#d-197), [E-099](errors.md#e-099)); the budget still warns ([D-184](decisions.md#d-184)). Locally, the same steps are `make aws-data`, `make aws-system-apply` and `make aws-system-destroy`, with the credentials of the run.

**Before the first run.** After `bootstrap.sh` (step above), GitHub needs the variable `AWS_ACCOUNT_ID`; the quota of vCPU of Fargate must allow 8 at once for a build ([D-207](decisions.md#d-207), the start checks it); the packages of the images on GHCR must be public, since ECS pulls them without credentials; then `aws-data` once, and `aws-up` when a demo is wanted.

**What the base had to change ([E-075](errors.md#e-075)).** Writing the system showed that the apply role of PR #33 could not reach CloudFront or Route 53, global services called outside its region, nor give roles to Lambda and EventBridge Scheduler. The base now allows them, and T39.5 fixes that list.

**Checks.** Without AWS, in every pull request: `terraform test` with a simulated provider on the three stacks (T42.1 to T42.6, T45.1), Python tests on the files (T42.7 to T42.9: the data is apart, a closed list of what may cost, everything destroyable), the workflows and `ci/aws.py` (T43), and the kill switch against moto's AWS (T45.2). In AWS, once the account exists: T44.1 to T44.5 and T45.3, approved on 2026-12-01, listed in [tests.md](tests.md). Tests T39.5, T40 to T43 and T45.1 to T45.2 approved on 2026-12-01.

### Step 7.2: the photo of the system

A demo starts where the interviewer can see the system at work: after it lived 2014-01 to 2018-10 ([D-191](decisions.md#d-191), [D-199](decisions.md#d-199)), with November and December left to advance live. Living those years takes hours, so they are lived once and kept as a photo.

**What a photo is** ([D-200](decisions.md#d-200), [D-201](decisions.md#d-201), [D-203](decisions.md#d-203)). A version under `golden/` in the data bucket, never expiring:

```
golden/
  current.json                       {"version": "v123", "commit": ..., "month": "2018-10"}: what the demos restore
  v123/
    db/credit_risk.dump              pg_dump, custom format, no owners; one per database
    db/mlflow.dump
    db/prefect.dump
    files/landing/... files/mlflow/... everything the session had in its folder
    manifest.json                    written LAST: commit, month, created_at, size of the
                                     databases, sha256 and size of each dump, size of each file
checkpoints/
  v123/2016-03/ ...                  the checkpoints of a build, same layout; deleted by S3 after 7 days
```

A version without its manifest, or with a file missing or of another size, is not whole and is never restored or promoted. `python -m credit_risk.simulator.golden` (in the simulator's package: the photo is of the simulated world, its clock included, which the system's code never touches, T1.11 and T17.3) does the work (`save`, `restore`, `check`, `promote`, `prune`, `pointer`, `resume-point`, `download`), with `pg_dump` and `pg_restore` 18 copied into the `train` image from the official Postgres image of the same major version (T46.5).

**Restoring, at each `aws-up`** ([D-204](decisions.md#d-204)). With `start` = `golden` (the default) the session first checks that the current photo is whole, before writing its end, so a missing photo creates nothing. Then, with no service running yet, a one-off task `restore` downloads the dumps, checks their hashes, checks that every database and the session's folder are empty, copies the files by S3 itself into `sessions/<session>/`, creates Grafana's role ([E-080](errors.md#e-080)) and restores each database. The migrations the photo lacks are applied on top, then the services start. With `start` = `t0` it replays up to T0 as in PR 2a.

**Measured in AWS on 2026-12-11** (seventh `aws-up`, 2 hours from T0, images `sha-31db1db`). Creating everything with no service running: 15 min 26 s. Migrations: 1 min 22 s. Starting the services: 26 s; healthy in ECS three times in a row and answering through CloudFront: 2 min 43 s. The replay up to T0: 12 min 50 s, of which the load of the history into Postgres (`db.t4g.micro`, over the network) took 538 s, the PD 54 s and the LGD 7 s ([E-105](errors.md#e-105)). From the dispatch to a system at T0: 33 minutes. At the end of the session the kill switch set the six services to zero and deleted the database, the NAT with its address and the load balancer with its rules (9 resources); `aws-down` then destroyed the other 104 in 13 minutes and the sweep found nothing. The hourly `aws-ttl` did not run in that hour ([E-099](errors.md#e-099)), so what the kill switch leaves (CloudFront with no traffic, an empty cluster, the network) stays until `aws-down`: cents.

**Building, by hand, in one session** ([D-214](decisions.md#d-214) to [D-220](decisions.md#d-220), which replaced the five yearly chunks of [D-202](decisions.md#d-202) and [D-206](decisions.md#d-206): from 2016 a year did not fit in the 135 minutes a chunk could give it). `aws-golden` asks for the word `build`, refuses to build again for the commit of the current photo unless forced, and refuses a second attempt of its run. Its jobs:

```
check ──> start ──> watch-1 ──> watch-2 ──> watch-3 ──> watch-4 ──> end (always) ──> promote
          aws-session:          each up to 5.5 h of watching;        diagnose,         only if every
          create, restore,      passes at once once the build        times, destroy,   watch and the
          migrate, start,       ended; the last fails if it still    sweep, alert      end ended well
          wait, launch build    runs
```

The start is the same reusable `aws-session` as a demo, with 20 hours ([D-218](decisions.md#d-218)), a database `db.t4g.large` instead of the micro ([D-215](decisions.md#d-215)) and the clock at 4 vCPU and 8 GB ([D-205](decisions.md#d-205)). Instead of the replay of a demo it launches the one-off task `build` (1 vCPU, 2 GB, `python -m credit_risk.simulator.build --version v<run> --final 2018-10`), which lives inside AWS on its own:

```
for each month after the clock, up to 2018-10:
    run the deployment replay/replay up to that month, waiting at most 120 min
        (past them the run is cancelled on the Prefect server and the build fails, D-219)
    check the clock reached the month                    "build: month 2016-03 done in 1520 s"
    if 90 min of work since the last photo, and not the last month:
        checkpoint checkpoints/v<run>/<month>            "build: saving the photo ..."
                                                         "build: photo ... saved in 160 s"
the photo golden/v<run>, then check it is whole and of 2018-10
```

A photo is consistent only between months, when no flow runs, which is when the driver takes it. Every photo is written once: a name that already holds files is refused, so the role of the task can write its checkpoints and its photo and delete nothing (T46.3, T46.4). Checkpoints expire by themselves after 7 days ([D-217](decisions.md#d-217)). Each watch reads the state of the task in ECS and the lines of the build in CloudWatch every minute; it fails when the task ended badly, when the build wrote nothing for 130 minutes after a line or 40 after the line that starts a photo, or when AWS keeps failing for 5 minutes (T46.18). Then, and on a cancel, the end writes what ECS and the logs say and destroys everything. A build that failed goes on in a new run with `resume` = the number of the failed run: it restores the newest whole checkpoint of that run made with the same commit, and its photo says from where it resumed ([D-220](decisions.md#d-220)). The pointer moves to `v<run>` only after the end, and pruning keeps it and the photo before. A photo stops the build when the databases fill more than 70 % of their 20 GB (T46.10).

**Time and money.** About 0.62 USD an hour while building (Fargate 7.5 vCPU and 15.5 GB, 0.41; the large database, 0.13; NAT, address and load balancer, about 0.08), 0.72 with the CPU credits of the database ([E-110](errors.md#e-110)). About 9 to 11 hours and 6 to 8 USD if the large database speeds up the slow months, about 16 hours and 10 to 12 USD if not; the session ends at 20 hours whatever happens, about 14.5 USD at worst. GitHub cuts a job at 6 hours: the start fits its steps, the destroy included, in 200 minutes, each watch in 350, and the end in 80 (T46.7). While a build runs, the shared group keeps `aws-ttl` waiting, and the kill switch is the guard at the end of the 20 hours.

**The quota of Fargate** ([D-207](decisions.md#d-207)). Before writing the end of the session, a step reads how many vCPU of Fargate the account may run at once and refuses below 8 for a build (its services with the clock of 4 vCPU, and the task build: 7.5 in all) or 5 for a demo, so a session that could never start is not paid for. Raising the quota is free, in Service Quotas.

**Errors found in review** (all before any use): the destroy ran only on a failure, not on a cancel or a cut ([E-078](errors.md#e-078)); the replay did not wait for itself ([E-079](errors.md#e-079)); Grafana's role is not in a dump ([E-080](errors.md#e-080)); a one-off task still running blocks the destroy, now stopped first, never the tasks of the services ([E-081](errors.md#e-081)); a watch that failed would have passed, its failure lost inside an echo ([E-111](errors.md#e-111)).

**Built in AWS on 2026-12-13** (T47.1, run 49078162656, images `sha-44330f7`). Two earlier runs had stopped in their first months and cleaned up after themselves ([E-106](errors.md#e-106), [E-107](errors.md#e-107)). Before this one, two full local rehearsals with the sizes of AWS lived 2014 to 2018-10 and gave the same fingerprint of decisions, byte for byte. In AWS the start took 22 minutes and the build 14.6 hours (2014: 33 min, 2015: 59, 2016: 140, 2017: 234, 2018 to October: 369; the slowest month, 2018-10, 72 of its 120 minutes), with 8 checkpoints; the destroy removed 117 resources and the sweep found nothing. The photo `v49078162656` holds a system database of 11.6 GB and became `golden/current.json`. The whole session: about 15.3 hours and 10 to 11 USD of credits, inside the estimate. Its fingerprint matched the local rehearsal ([D-316](decisions.md#d-316)). During the build, the log of GitHub showed no month, only CloudWatch did; fixed in [E-115](errors.md#e-115).

**Checks.** Without AWS, in every pull request: T46.1 to T46.18, T43.8, T43.16 and T43.17, listed in [tests.md](tests.md); the round trip runs against Postgres with the code inside the `train` image, and the driver runs from the `train` image against a Prefect server of its own, with a checkpoint after every month and a resume that must take the same decisions (T46.12). In AWS: T47.1 to T47.3 (the build, a restore, a live month timed).

### Step 7.3: Final documentation

The README is rewritten for a first reader ([D-221](decisions.md#d-221) is the only new decision of the step): five facts with their links, the problem, the final architecture, the results as measured, one line per key decision, how to run it, and its limitations (that README became [the project in one read](overview.md) and [running the system](running.md) in step 8.6, [D-266](decisions.md#d-266)). Everything else stays here and in the logs. The decision and error logs were reviewed for statuses, links and the index of each. The check of every stage of the MLOps guide against the project is kept outside the repository.

**One version of uv** ([D-221](decisions.md#d-221), [E-116](errors.md#e-116)). Reviewing Dependabot showed the three places of uv had drifted (workflows 0.13.9, image 0.13.13, `uv_build` 0.13.12): Dependabot moves the image and the backend but cannot see a variable of a workflow. Now `[tool.uv] required-version` in `pyproject.toml` is the one version: `setup-uv` reads it in every workflow, uv refuses to run with another, and T37.2 holds the image and `uv_build` on it.

**The photo in AWS (T47.2 and T47.3).** Run on 2026-12-14, after the single measurement of F7b, in session 49247804153 (`aws-up`, 2 hours, images `sha-7a83273`, the database a micro as then):

| Step | Time |
|---|---|
| Create the system | 14 min |
| Restore the photo (11.6 GB) | 17.6 min |
| Migrations | 1 min |
| Every service healthy | 4 min |
| In all, from the dispatch | 38 min |

T47.2 passed: `/health` served the champions of 2018-10 (PD 49, LGD 28, buy rule 23), and Grafana showed 58 months loaded, none failed. T47.3 failed: after publish (5 s), invest (6.6 min), load (77 s) and monitor (97 s) of 2018-11, ECS killed the worker and the clock in the business task, because their health checks asked a Prefect server that did not answer for about two and a half minutes ([E-119](errors.md#e-119)). The same demo showed two panels of Grafana empty ([E-118](errors.md#e-118), [E-120](errors.md#e-120)). The session was destroyed by `aws-down` and the sweep found nothing left; it cost about 0.5 USD. The fixes: no health check asks another service ([D-222](decisions.md#d-222)), and a demo from the photo has the database the photo was built on ([D-223](decisions.md#d-223)).

**T47.3, again.** Run on 2026-12-20 in session 50634461669 (4 hours, from the photo rebuilt on `sha-124aad5`, with its larger database): 2018-11 took about 17 minutes and 2018-12 about 20, with no retraining in either, and a third advance was refused because the world of the project ends in 2018-12 ([D-231](decisions.md#d-231)). The same session showed three errors of what a browser sees ([E-131](errors.md#e-131) to [E-133](errors.md#e-133)), fixed in #91. It lasted about 2.3 hours and cost about 1.5 USD.

**The full demo, first session (step 8.5).** Run on 2026-12-29 in session 52495006842 (4 hours asked, images of main, the photo of `sha-124aad5`, with the live site and the bot): healthy 33 minutes after the launch (creating 15.4, restoring the photo 12.4, migrations 1.4). 2018-11 took 15 min 45 s and 2018-12 14 min 50 s, with no failure and no retraining: scoring and buying is most of it (about 13.5 minutes), and the monthly flow takes less than 2. Each month raised one early warning and one drop of performance, and the four reached the phone within the minute, with a text nobody could read ([E-148](errors.md#e-148)). The site answered in about 1 second while a month was being scored and in less than 200 ms otherwise. MLflow, the requests in Grafana and the lines of the thresholds, broken in the session before, worked. `aws-down` destroyed 122 resources in 17 minutes and the sweep found nothing left. It lasted about 1 hour 45 minutes and cost about 1 USD.

**Housekeeping.** Issue #58, opened by the failed `aws-data` run of 2026-12-10, was closed: its cause, [E-094](errors.md#e-094), was fixed in #59.

## 10. F8 Public demo

### Step 8.2 The API of the demo and its file

The story, the screens and the texts of the page were decided in step 8.1 ([D-246](decisions.md#d-246)); the page itself is steps 8.3 and 8.4. This step gives the page its two sources of data, which must answer the same.

**The demo endpoints** ([D-241](decisions.md#d-241) to [D-243](decisions.md#d-243), `api/demo.py`). Two endpoints of the API, with no key, that only read:

| Endpoint | Answers |
|---|---|
| `GET /demo/loans/{loan_id}` | The first prediction stored for the loan (made when it was listed, with the models of then), the five values a visitor may change as the model sees them, and the current champion on the same listing |
| `POST /demo/what-if` | `{"loan_id": ..., "changes": {...}}`: the listing as delivered with up to five values changed (income, credit score, credit applications in the last 6 months, DTI, amount), scored with the models of then and with the champion, with every feature of the changed listing |

They use the same functions as `/predict` (cleaning with the rules of the delivery contract, features, models, explanations) and write only their row of `serving.requests`: no prediction, no threshold read, no alert. The models of then are loaded by version into a cache of their own (16 at most), apart from the champions; a version that cannot be loaded answers 503. On the photo the two answers already tell a story: a 2015 loan had a PD of 11.3% with the models of then and 17.1% with the champion of 2018, which learnt from the loans of 2015.

**The file of the static demo** ([D-244](decisions.md#d-244), [D-245](decisions.md#d-245), `simulator/demo_file.py`). The workflow `demo-file`, by hand and with the read-only role, restores on a runner of GitHub the system's database and MLflow's with its models (the current photo of 2018-10, hashes checked) and serves the system's own MLflow and API there. The export then:

```
the ladder of the measurement (checks + ladder of business_value)
   -> model and grade investors == result.json, to the last digit, or stop
   -> 4 labels for each loan of the holdout with a known outcome
      (good buy, bad buy, good skip, missed opportunity), with the gain of its note
   -> the two rivals of each loan, system and grade: the score each decided on, the bar of
      its month and why it bought or skipped (bought, below the bar, money of the month
      spent), from the purchases of the measurement, or stop
   -> the sample: grade x outcome x the two decisions, at least 3 per stratum, 300 in all, seed 8
   -> for each loan, over HTTP: the answer of then, the champion of now (and whether it
      learnt from the loan), the curves of the five values on a fixed grid plus the
      loan's own value; the four guaranteed directions held then and now, or stop
   -> the system's stored score == the expected return the API answers; the grade's
      chance of default and loss from the grade baseline of the month's rule, giving back
      its stored score; or stop
   -> the models of then trained before the loan's month, or stop
   -> the file: a closed list of keys, no free text, under 5 MB, sorted keys
   -> read back, every answer asked again of the live API: equal bit for bit, or fail
```

Why the system against the grade, and not the models of then against today's champion ([D-247](decisions.md#d-247), step 8.3): one loan cannot tell which chance of default is right, and the champion learnt from the loans of 2015. The system and the grade both knew only the loan's month; each had its own bar, and the bar aims at 1.4 x K with the notes bought in id order, so a loan at the bar or above can still be skipped when the month's K notes are already bought.

Only the file and its log leave the runner. It goes into the repository in a pull request, for the page of step 8.4.

**On the real data, before the pull request.** The export ran locally on the photo of the second rehearsal (commit 44330f7, the data of the official measurement), with its MLflow and the API served as in the workflow: the ladder gave back `result.json` exactly, every curve kept its direction, and the file read back was equal to the live API.

### Step 8.3 The demo site

The public face of the system ([D-248](decisions.md#d-248) to [D-252](decisions.md#d-252)): five static pages in `web/`, which step 8.4 publishes on GitHub Pages as they are.

```
web/
  index.html, loans.html, loan.html, try.html, how.html   pages: a shell; the script draws them
  assets/site.css                                         look of D-249, motion only without "reduced motion"
  assets/js/common.js                                     data, formats, frame of every page, motion
  assets/js/<page>.js                                     one script per page
  assets/fonts/                                           Fraunces, Inter, Caveat (SIL OFL), with licences
  data/loans.json                                         the file of the workflow demo-file (hash in site.json)
  data/result.json                                        copy of reports/business_value/result.json
  data/site.json                                          contact, example loan, hash and run of loans.json
```

Each page loads the three data files, draws itself and then marks `body[data-ready]`. No number of the result is written in the code (T70.2): the pages format what the files say. "Try it yourself" reads the answers stored for each step of each slider; it computes nothing, and one slider moves at a time because the file holds the answers to single changes.

To see the site locally: `python -m http.server -d web 8000`, then open `http://localhost:8000`.

**Tests.** `make test-web` serves `web/` with a static server of Python and opens it in Chromium (`tests/web/`, marker `web`; locally, `CHROMIUM_EXECUTABLE` can point at a copy of Chromium). The pages of the 300 loans and the 14,884 steps of the sliders are compared with the file one by one (T70.4, T70.5); axe-core checks accessibility (T70.8); every page is checked at 390 and 1280 pixels (T70.9). The guards over the files of the site run with the unit tests (T70.6, T70.7, T70.11). The workflow `site` runs the browser tests when the site, its tests or the dependencies change (about 4 minutes).

**A new export of the data.** When the workflow `demo-file` exports again, its file replaces `web/data/loans.json`, and its hash and run change in `site.json` and in [D-251](decisions.md#d-251); T70.11 fails until all three agree.

**Publication (step 8.4, [D-253](decisions.md#d-253)).** On main, the job `deploy` of the workflow `site` publishes `web/` on GitHub Pages once the browser tests of the same run pass, then downloads `data/loans.json` from the live site and compares its hash with `site.json`. The site lives at https://juangarridogarcia.github.io/credit-risk-mlops/. The source of Pages ("GitHub Actions") is set once in the settings of the repository.

**The visit ([D-255](decisions.md#d-255) to [D-257](decisions.md#d-257)).** The menu numbers the four steps (`common.js`, `steps`), and `site.next` draws the band that ends pages 1 to 3 (the page of a loan leads to trying that loan). The band of the author on the first page is marked `data-author`; it is the only text in the first person (T70.7 lists its sentences, T70.13 checks what a visitor reads). On The loans, `data-apart` and a blue ring mark the loans where the system and the grade disagreed ("Disagreed", with its own filter); the box of the grade has a blue frame on the page of such a loan and on its Try it yourself ([D-258](decisions.md#d-258)).

**The live site (step 8.5, [D-260](decisions.md#d-260) to [D-263](decisions.md#d-263)).** The image `serve` carries `web/`, and the API serves it (`api/site.py`, folder in `API_SITE_DIR`) with `live` set to true in `data/site.json`. `try.js` then asks `POST /demo/what-if` instead of reading the answers of the file, and `common.js` stops inviting to ask for a session. Nothing else changes: the other pages read the same files. The first question of a loan is asked when its page opens, so the models of its month are loaded before the first move (measured on the cloud machine: about 3 s that first time, about 45 ms after).

```
visitor ─ user guest, demo-password ─> CloudFront (api) ─┐
                                                          ├─> load balancer ─> API ─ web/ and /demo/what-if ─> models of the month
owner ── user credit-risk, web-password ─> CloudFront ───┘                 └─> MLflow, Prefect, Grafana ─ alerts of the session ─> Telegram
```

**The bot, once per account.** In Telegram, `/newbot` to @BotFather gives the token; one message to the new bot, and `https://api.telegram.org/bot<token>/getUpdates` shows the id of the chat. Both go by hand into Parameter Store in eu-north-1 as SecureString with the default key and no tags: `/credit-risk-telegram/bot-token` and `/credit-risk-telegram/chat-id`. The next session finds them (T43.18).
