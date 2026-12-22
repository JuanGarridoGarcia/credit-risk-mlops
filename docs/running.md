# Running the system

Three ways, from the quickest to the full one: a made-up world on a laptop (the block of the [README](../README.md#run-it-yourself)), the real file on a laptop, and AWS. This page has the requirements, every command and the guide of AWS.

## Requirements

[uv](https://docs.astral.sh/uv/) at the exact version of `required-version` in `pyproject.toml` (`uv self update <version>`), Docker with docker compose, and `make`. On Windows, use WSL2.

## The made-up world

`make synthetic` writes a small source in the format of the real file and points the simulated world at it ([D-177](decisions.md#d-177)). The clock lives January to April 2012: each month the provider delivers, the data are validated and loaded, the investor scores the listings through the API and buys, the flow monitors and, in January and April, retrains and promotes. To go back to the real file, empty `SIM_SOURCE`, `SIM_SOURCE_SHA256` and `SIM_T0` in `.env` and start again from an empty database (`docker compose down -v`).

The commands of the README are the end to end test of every pull request, read from it and run as written (T38.3), so the guide cannot fall behind the code.

## The real world up to T0

`make data` downloads the real file of Kaggle with your token in the environment variable `KAGGLE_API_TOKEN`; the block of the README marked for it builds the system from nothing and lives up to T0, January 2014, where the first models are trained. Every pull request and every Monday a clean GitHub runner follows it and checks that the training set has the same hash, that the champions are the same and that every metric is the same to 4 decimals as [`reports/reproducibility/t0.json`](../reports/reproducibility/t0.json) (T38.5, [D-176](decisions.md#d-176)).

## Every command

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
make readme-images      # draw the pictures of the README again (docs/images/source/)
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

## In AWS, for a few hours

The system runs in AWS only while it is wanted, and turns itself off ([how it works](technical.md#step-72-cloud-and-infrastructure-as-code-the-system)). Once per account, the owner creates the base from AWS CloudShell (`infra/bootstrap/bootstrap.sh`, [steps](technical.md#step-72-cloud-and-infrastructure-as-code-the-base-of-the-account)), sets the GitHub variable `AWS_ACCOUNT_ID` and the secret `BUDGET_ALERT_EMAIL`, checks that the account may run 8 vCPU of Fargate at once (Service Quotas; every start checks it too), and runs the workflow **AWS data** once, then **AWS golden** once (about 15 hours and about 10 USD in December 2026) to build the photo of the system after 2014 to 2018. Then, from the Actions tab, on main:

| Workflow | What it does |
|---|---|
| **AWS up** | creates the system for the hours asked (1 to 12, 4 by default), restores the photo of the system at 2018-10 (or, with `start` = `t0`, lives up to T0), and writes its HTTPS addresses and the photo it started from in the summary of the run; the address of the API opens the demo site live, with the user `guest` and the password in Parameter Store, `/credit-risk/demo-password`; the password of MLflow, Prefect and Grafana is in `/credit-risk/web-password` |
| **AWS golden** | by hand, with the word `build`: one session lives 2014-01 to 2018-10 inside AWS, with a checkpoint every 90 minutes, and moves the demos to the new photo only if every step ended well; a failed build is resumed from its newest checkpoint |
| **AWS down** | destroys it, keeping the data |
| **AWS ttl** | every hour, destroys it once its hours are over |

A demo costs about 0.58 USD an hour from the photo, whose database is larger, and 0.47 from T0 ([D-229](decisions.md#d-229)). Every failure or cancelled run opens an issue for the owner, and a budget of 10 USD a month warns by e-mail.

`make help` lists every command; `make check` runs everything the CI runs. The data audit notebook needs a Kaggle token: see [`notebooks/00_data_audit.ipynb`](../notebooks/00_data_audit.ipynb).
