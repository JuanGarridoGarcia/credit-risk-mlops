# credit-risk-mlops

[![CI](https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/workflows/ci.yml)

A production system (MLOps) for a Lending Club credit risk model. For every loan listed it serves the probability of default (PD), the loss given default (LGD) and the expected loss through an API, keeps every answer, and monitors and retrains its models while a simulated clock lives 2014 to 2018 one month at a time. The same system runs on a laptop with docker compose and in AWS, created and destroyed by Terraform.

## In 30 seconds

- **A real question, answered honestly.** Does a model know more than the grade Lending Club already shows for free, enough to lose less money with the same budget? At the first training it did not: better ranking, no better return ([D-097](docs/decisions.md#d-097)). The result stays in the README, and the next measurement was written down before anyone looked at the data ([business value](docs/business_value.md)).
- **The whole system lived five years in the cloud.** One session in AWS lived January 2014 to October 2018 on its own: 58 months of data, predictions, purchases, monitoring and retraining, in about 15 hours and about 10 USD. Every decision it took matched, month by month, a rehearsal run on another machine ([D-214](docs/decisions.md#d-214), [D-316](docs/decisions.md#d-316)).
- **Monitoring that found a real problem early.** The alert thresholds were fixed with what was known in January 2014 and then frozen. Over 2014 to 2018 they raised no false alarm, and they caught a PD that underestimated default more and more, two years before the loans matured ([thresholds](docs/thresholds.md#61-what-the-exam-found)).
- **Nothing skipped.** Data validated before it is used, every model tested against a grade-only baseline before promotion, every prediction explained with its reasons, no access key to AWS anywhere (GitHub enters by OpenID Connect), and every image scanned before it is published.
- **Every choice written down.** Over 240 decisions, each with its alternatives and why ([decision log](docs/decisions.md)), over 120 errors, each with its cause and how it is now prevented ([error log](docs/errors.md)), and over 330 tests, each approved before it was written ([test catalogue](docs/tests.md)).

## Authorship

Designed and directed by **Juan Garrido García**, implemented with AI agents. Every design decision was weighed against its alternatives ([decision log](docs/decisions.md)), and every test was approved before it was written ([test catalogue](docs/tests.md)).

## The problem

An investor on Lending Club decides, every time a loan is listed, whether to buy it, and holds it until it ends. Lending Club already shows a grade (A1 to G5) and an interest rate. The question this system answers: **does a model know more than the grade the investor already sees for free, enough to lose less money with the same budget?** Full definition in [`docs/problem.md`](docs/problem.md).

There is no live Lending Club any more, so the system lives the past: a simulated provider delivers each month of the public file (2007 to 2018) as if it had just happened, and the system never sees a month before its time.

## Architecture

```
  GitHub: CI on every pull request; images tested, scanned and published to GHCR on main;
  Terraform planned by a read-only role, applied only from main (OpenID Connect, no keys)
                                     |
                                     v  docker compose locally, or ECS Fargate + RDS in AWS
  +------------------------------------------------------------------------------------+
  |  simulated provider: one month of listings ---> landing zone                       |
  |        |                                            |                              |
  |        v                                            v                              |
  |  simulated investor ---> API (PD, LGD,       monthly flow (Prefect): load and      |
  |  buys up to K notes      expected loss,      validate, version the training set,   |
  |                          reasons, buy rule)  train, test against the baseline,     |
  |                                ^    |        promote, monitor                      |
  |                     champions  |    v                 |              |             |
  |                   MLflow registry   Postgres: loans, predictions,    |             |
  |                          ^          purchases, labels, monitoring    |             |
  |                          |                    |                      |             |
  |                          +---- retraining: every quarter, or when an outcome       |
  |                                alert says the champion misses                      |
  |                                               v                                    |
  |                          Grafana: system, data, model, business, API dashboards,   |
  |                          alerts to Telegram                                        |
  +------------------------------------------------------------------------------------+
```

In AWS the system lives only while it is wanted: one workflow creates it, restores the photo of the world at October 2018 and gives back its HTTPS addresses; another destroys it, and a kill switch inside AWS turns it off if GitHub does not ([how it works](docs/technical.md#step-72-cloud-and-infrastructure-as-code-the-system)).

## Results

First training, at T0 = January 2014 (36-month loans; validation: 4,324 loans, 429 defaults). Every model was judged against a grade-only baseline under the same promotion rules.

| Model | Validation result | Outcome |
|---|---|---|
| Probability of default | AUC 0.677 for the logistic regression against 0.636 for the baseline; LightGBM (0.680) is not better by more than the noise, so the simpler model wins ([D-068](docs/decisions.md#d-068)) | Logistic regression promoted |
| Loss given default | No candidate beats the mean by grade (RMSE 0.216); every model was 5 points too low because losses rise year after year, so the level is now set on the most recent period ([D-094](docs/decisions.md#d-094)) | Baseline stays |

Business result: an investor using the T0 models for the next 12 months (loans listed from February 2014 to January 2015, final outcomes, same budget each month) did not earn more than one using the grade alone.

| Cap (share of last month's loans) | Our models | Grade baseline |
|---|---|---|
| 5% | +8.99% | +8.95% |
| 10% | +8.46% | +8.95% |
| 20% | +7.49% | +8.70% |

Our investor is more selective, so more money stays idle, and the notes it buys do not default less. Better ranking did not become better choices under this buy rule; the result is reported as measured ([D-097](docs/decisions.md#d-097)). The review of that rule was designed and pre-registered before any new result existed: an investor buying by our model against one buying by grade, with the same money, in dollars and annual return, a new rule, and a single measurement on loans nobody had looked at ([business value](docs/business_value.md)). Details in the [technical document](docs/technical.md#5-f3-model).

<!-- business-value:begin -->
Result (2015-02 to 2015-10, loans nobody had looked at): **wins**. Model against grade: +0.88 points of annual return (95% interval +0.63 to +1.13), +883 dollars a year on 100,000; months won 9 of 9.

| Investor | Notes | Annual return | Dollars a year on 100,000 |
|---|---|---|---|
| grade | 28564 | +3.93% | 3,934 |
| model | 28327 | +4.82% | 4,818 |

Both buy the same number of notes each month. The measurement shows only what the model adds over buying by grade, the usual rule; returns are not adjusted for risk ([D-320](docs/decisions.md#d-320), the reference investors in [business value](docs/business_value.md#12-result)).
<!-- business-value:end -->

## Key decisions

One line per theme; each links to its full card with the alternatives considered. The full list is in the [decision log](docs/decisions.md), and the whole story, step by step, in the [technical document](docs/technical.md).

| Theme | Decision |
|---|---|
| Framing | The user is an investor deciding at listing time, judged on realised return at equal budget against the grade alone ([D-001](docs/decisions.md#d-001), [D-004](docs/decisions.md#d-004), [D-007](docs/decisions.md#d-007)) |
| No leakage | A column is a feature only if it is proven visible at listing ([D-014](docs/decisions.md#d-014)); training uses only loans whose outcome is fully known ([D-040](docs/decisions.md#d-040)) |
| Fairness | State and zip code are not features, being proxies for protected attributes; the state is kept only to monitor ([D-018](docs/decisions.md#d-018)) |
| Models | The simpler model wins unless the other is better by more than the noise ([D-068](docs/decisions.md#d-068)); seven engineered features were offered and none passed its confirmation ([D-160](docs/decisions.md#d-160)) |
| Architecture | One prediction path, the API, and every answer stored before it leaves ([D-008](docs/decisions.md#d-008), [D-113](docs/decisions.md#d-113)) |
| Orchestration | A simulated clock moves the system one month at a time, and running a month again changes nothing ([D-101](docs/decisions.md#d-101), [D-107](docs/decisions.md#d-107)) |
| Monitoring | Alerts by layers (drift is shown, early warning warns, a real drop is an error) with thresholds fixed at T0 and frozen ([D-147](docs/decisions.md#d-147), [D-150](docs/decisions.md#d-150)) |
| Retraining | Every quarter, and out of the calendar when an outcome alert shows the champion itself misses ([D-106](docs/decisions.md#d-106), [D-165](docs/decisions.md#d-165)) |
| Engineering | Tests approved before they are written ([D-057](docs/decisions.md#d-057)); CI is the only way into `main` ([D-028](docs/decisions.md#d-028)); everything from outside pinned by its fingerprint ([D-030](docs/decisions.md#d-030)) |
| Delivery | Main publishes the images CI tested, never built again, and only after a scan and a smoke test ([D-131](docs/decisions.md#d-131), [D-134](docs/decisions.md#d-134)) |
| Cloud | AWS on demand, so only the hours of use are paid, with a budget, an expiry and a kill switch ([D-178](docs/decisions.md#d-178), [D-197](docs/decisions.md#d-197)); no access keys, only OpenID Connect ([D-181](docs/decisions.md#d-181)) |
| Demo | Five years are lived once in AWS and kept as a photo that every session restores ([D-199](docs/decisions.md#d-199), [D-214](docs/decisions.md#d-214)) |
| Business value | One measurement, pre-registered, on loans nobody has looked at, with the criterion to win fixed in advance ([D-305](docs/decisions.md#d-305), [D-308](docs/decisions.md#d-308)) |

## How to run it

Requirements: [uv](https://docs.astral.sh/uv/) at the exact version of `required-version` in `pyproject.toml` (`uv self update <version>`), Docker with docker compose, and `make`. On Windows, use WSL2.

### The whole system in a few minutes, on a made-up world

Without the 1.6 GB file of Kaggle: `make synthetic` writes a small made-up source in the same format and points the simulated world at it ([D-177](docs/decisions.md#d-177)). These commands, exactly as written here, are the end to end test of every pull request (T38.3), so this guide cannot fall behind the code.

<!-- e2e:start -->
```bash
make install
make synthetic
make build
make up
make replay TO=2012-04
```
<!-- e2e:end -->

The clock lives January to April 2012: each month the provider delivers, the data are validated and loaded, the investor scores the listings through the API and buys, the flow monitors and, in January and April, retrains and promotes. Then open the API at http://localhost:8000/docs, MLflow at http://localhost:5000, Prefect at http://localhost:4200 and Grafana at http://localhost:3000 (user `admin`). To go back to the real file, empty `SIM_SOURCE`, `SIM_SOURCE_SHA256` and `SIM_T0` in `.env` and start again from an empty database (`docker compose down -v`).

### The real world up to T0, and the published results

With the real file of Kaggle (`make data` downloads it with your token in the environment variable `KAGGLE_API_TOKEN`), these commands build the system from nothing and live the simulation up to T0, January 2014, where the first models are trained. Every pull request and every Monday a clean GitHub runner follows them exactly as written and checks that the training set of T0 has the same hash, that the champions are the same and that every metric of every run is the same to 4 decimals as the reference in [`reports/reproducibility/t0.json`](reports/reproducibility/t0.json) (T38.5, [D-176](docs/decisions.md#d-176)). It takes the download and a few minutes more.

<!-- repro:start -->
```bash
make install
make data
make build
make up
make replay TO=2014-01
```
<!-- repro:end -->

### Every command

```bash
git clone https://github.com/JuanGarridoGarcia/credit-risk-mlops.git
cd credit-risk-mlops
make install            # environment from uv.lock, git hooks, .env from .env.example
make lint               # style, formatting, types, lock in sync
make test               # unit tests with coverage
make build              # the images: serve and train, and Grafana with its provisioning
make up                 # Postgres, MLflow (UI at http://localhost:5000), Prefect (UI at http://localhost:4200), its worker, the simulated clock, the API (http://localhost:8000/docs) and Grafana (http://localhost:3000, user admin)
make test-integration   # tests against Postgres, MLflow and the images
make coverage           # coverage of unit and integration tests together (at least 85% of branches)
make infra-check        # the Terraform without AWS: format, validate, tflint, Trivy and terraform test
make train T=2014-01    # train, register and try to promote the PD and LGD models
make advance            # simulated clock: publish the next month and run the monthly flow for it
make replay TO=2014-12  # advance month by month until December 2014
make rollback MODEL=pd  # put back the previous champion
make exam               # the simulation 2014 to 2018 with the thresholds frozen (hours; resumes)
make calibrate          # the study of the alert thresholds, and the tables of docs/thresholds.md
make features           # the experiment of engineered features at T0, and the tables of docs/features.md
make down               # stop; data stays in the volume
```

Alerts reach Telegram when `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` are set in `.env` (a bot made with @BotFather, and the id of your chat with it); without them Grafana only shows them.

Instead of `make build`, the stack can start from a published version (any commit of main: `:sha-abc1234`; the latest good one: `:main`):

```bash
docker pull ghcr.io/juangarridogarcia/credit-risk-serve:main
docker pull ghcr.io/juangarridogarcia/credit-risk-train:main
docker pull ghcr.io/juangarridogarcia/credit-risk-grafana:main
SERVE_IMAGE=ghcr.io/juangarridogarcia/credit-risk-serve:main \
TRAIN_IMAGE=ghcr.io/juangarridogarcia/credit-risk-train:main \
GRAFANA_IMAGE=ghcr.io/juangarridogarcia/credit-risk-grafana:main make up
```

### In AWS, for a few hours

The system runs in AWS only while it is wanted, and turns itself off ([how it works](docs/technical.md#step-72-cloud-and-infrastructure-as-code-the-system)). Once per account, the owner creates the base from AWS CloudShell (`infra/bootstrap/bootstrap.sh`, [steps](docs/technical.md#step-72-cloud-and-infrastructure-as-code-the-base-of-the-account)), sets the GitHub variable `AWS_ACCOUNT_ID` and the secret `BUDGET_ALERT_EMAIL`, checks that the account may run 8 vCPU of Fargate at once (Service Quotas; every start checks it too), and runs the workflow **AWS data** once, then **AWS golden** once (about 15 hours and about 10 USD in December 2026) to build the photo of the system after 2014 to 2018. Then, from the Actions tab, on main:

| Workflow | What it does |
|---|---|
| **AWS up** | creates the system for the hours asked (1 to 12, 4 by default), restores the photo of the system at 2018-10 (or, with `start` = `t0`, lives up to T0), and writes its HTTPS addresses and the photo it started from in the summary of the run; the address of the API opens the demo site live, with the user `guest` and the password in Parameter Store, `/credit-risk/demo-password`; the password of MLflow, Prefect and Grafana is in `/credit-risk/web-password` |
| **AWS golden** | by hand, with the word `build`: one session lives 2014-01 to 2018-10 inside AWS, with a checkpoint every 90 minutes, and moves the demos to the new photo only if every step ended well; a failed build is resumed from its newest checkpoint |
| **AWS down** | destroys it, keeping the data |
| **AWS ttl** | every hour, destroys it once its hours are over |

A demo costs about 0.58 USD an hour from the photo, whose database is larger, and 0.47 from T0 ([D-229](docs/decisions.md#d-229)). Every failure or cancelled run opens an issue for the owner, and a budget of 10 USD a month warns by e-mail.

`make help` lists every command; `make check` runs everything the CI runs. The data audit notebook needs a Kaggle token: see [`notebooks/00_data_audit.ipynb`](notebooks/00_data_audit.ipynb).


## Limitations

- **A simulation of the past.** Lending Club no longer sells notes to the public, so the system lives the public file of 2007 to 2018 month by month. The outcomes are real, but no investor ever traded on these answers.
- **The model does not yet beat the grade on money.** It ranks better, but at T0 it did not earn more than the grade alone ([D-097](docs/decisions.md#d-097)); the pre-registered measurement of the new buy rule gives the answer once. The LGD model never beat the mean by grade, so the baseline serves.
- **The PD is one probability over the whole life of the loan**, not a curve in time; a survival model (a lifetime PD, as in IFRS 9) is a candidate for a later phase.
- **Fairness is watched, not measured on people.** The file has no protected attributes; the state is only monitored ([D-018](docs/decisions.md#d-018)).
- **The cloud is on demand, not always on.** A session lasts 1 to 12 hours and starts from the photo of October 2018; a change of code that changes the system's decisions needs a new photo (about 15 hours, about 10 USD). The database has one zone and no backups, on purpose, so it can be destroyed without a hand.
- **The tools share one password** behind CloudFront, with no domain of its own ([D-188](docs/decisions.md#d-188)); the live demo site has another, which can be given to a visitor ([D-261](docs/decisions.md#d-261)). Alerts reach Telegram only once a bot is set ([steps](docs/technical.md#step-83-the-demo-site)).
- **The hourly expiry of GitHub does not always run** (scheduled workflows are best effort, [E-099](docs/errors.md#e-099)); the kill switch inside AWS covers it at the end of each session.

## Status

| Phase | Content | Status |
|---|---|---|
| F0 Framing | Problem, metrics, baselines, data audit | Done |
| F1 Foundations | Environment, code quality, Docker, CI, documentation | Done |
| F2 Data | Ingestion, validation, versioning, features | Done |
| F3 Model | Baselines, experiments, model tests, registry, explainability | Done |
| F4 Automation | Orchestrated monthly cycle and simulated clock | Done |
| F5 Deployment | API, simulated investor, published images, continuous delivery | Done |
| F6 Monitoring | Drift, dashboards, calibrated alerts, triggered retraining | Done |
| F7 Closing | End to end, AWS with infrastructure as code, the photo of 2014 to 2018, final documentation | Done, but for one check in AWS: a month lived live from the photo, which failed on its first run and is run again after its fixes ([E-119](docs/errors.md#e-119)) |
| F7b Business value | Four investors, dollars and annual return, a new buy rule, a single pre-registered measurement | Built; the measurement runs once on the photo |
| F8 Interface and public demo | A user-facing interface and a public demo | In progress |

Step by step detail, with the pull requests of each step, in the [tracking sheet](docs/technical.md#1-tracking-sheet).

## Repository map

| Path | Contents |
|---|---|
| `src/credit_risk/` | The system, as an installable Python package |
| `tests/` | `unit/` (no services) and `integration/` (Docker) |
| `docs/` | [Problem](docs/problem.md), [data audit](docs/data_audit.md), [decisions](docs/decisions.md), [errors](docs/errors.md), [validation rules](docs/validation_rules.md), [test catalogue](docs/tests.md), [alert thresholds](docs/thresholds.md), [engineered features](docs/features.md), [technical document](docs/technical.md) |
| `grafana/` | Dashboards, data source and alert delivery, built into an image of the project |
| `infra/` | Terraform of AWS: `bootstrap/` is the base of the account (state bucket, trust in GitHub, budget), applied once from CloudShell; `data/` the bucket of the real file; `system/` the system, created and destroyed by the workflows |
| `ci/` | What the workflows decide, testable without GitHub or AWS: publication of the images, sessions in AWS |
| `notebooks/` | Exploration and report notebooks (never production code) |
| `reports/` | Tables and figures generated by the notebooks and by the study of the thresholds |

The research phase of this work, which answers "which model and why", lives in [A Deep Dive into Expected Loss](https://github.com/JuanGarridoGarcia/A-Deep-Dive-into-Expected-Loss-through-Credit-Scoring-Industry-Standard-Machine-Learning). This repository answers "how that model is operated in production".
