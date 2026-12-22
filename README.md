<a href="https://juangarridogarcia.github.io/credit-risk-mlops/"><img src="docs/images/cover.png" alt="Autonomous Credit Risk. It trains, tests and deploys its own models. A credit risk system deployed on AWS with Terraform and CI/CD, by Juan Garrido García. Open the live demo."></a>

<p align="center">
<a href="https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/workflows/ci.yml"><img src="https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI"></a>
<a href="https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/workflows/site.yml"><img src="https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/workflows/site.yml/badge.svg?branch=main" alt="Site"></a>
<a href="https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/workflows/infra.yml"><img src="https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/workflows/infra.yml/badge.svg?branch=main" alt="Infrastructure"></a>
<a href="https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/workflows/aws-up.yml"><img src="https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/workflows/aws-up.yml/badge.svg?branch=main" alt="AWS up"></a>
<a href="https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/workflows/aws-down.yml"><img src="https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/workflows/aws-down.yml/badge.svg?branch=main" alt="AWS down"></a>
<a href="https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/workflows/infra-drift.yml"><img src="https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/workflows/infra-drift.yml/badge.svg?branch=main" alt="Infrastructure drift"></a>
<a href="https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/workflows/notebooks.yml"><img src="https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/workflows/notebooks.yml/badge.svg?branch=main" alt="Notebooks"></a>
</p>

<p align="center">
<a href="https://juangarridogarcia.github.io/credit-risk-mlops/"><img src="docs/images/buttons/demo.svg" alt="Open the live demo"></a>&nbsp;
<a href="#deployed-not-just-trained"><img src="docs/images/buttons/architecture.svg" alt="Architecture"></a>&nbsp;
<a href="#does-it-earn-more"><img src="docs/images/buttons/results.svg" alt="Results"></a>&nbsp;
<a href="#run-it-yourself"><img src="docs/images/buttons/run.svg" alt="Run it"></a>&nbsp;
<a href="docs/technical.md"><img src="docs/images/buttons/technical.svg" alt="Technical document"></a>
</p>

Lending Club was a US website where anyone could lend money to other people, loan by loan. This system plays the investor. For every loan it estimates the chance of default and the loss if it happens, decides whether to buy it, waits for the outcome, and learns from it. Every month, on its own, with a new model going live only when it beats the one in service.

<img src="docs/images/author.png" alt="I made the decisions. I orchestrated the AI agents that wrote the code. Nothing taken on trust. I led this project as its technical expert, from the first design to the cloud. Juan Garrido García, Data Scientist, PhD.">

<a id="deployed-not-just-trained"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/titles/deployed-not-just-trained-dark.svg"><img src="docs/images/titles/deployed-not-just-trained-light.svg" alt="Deployed, not just trained" width="388"></picture>

A model in a notebook helps nobody. This one is a service: it answers through an API, runs in the cloud, and is watched, retrained and rolled back like any other piece of software in production.

<img src="docs/images/architecture.png" alt="Architecture in three parts. CI/CD: pull request, quality gates in GitHub Actions, Docker images and Terraform. AWS: CloudFront and a load balancer in front of the API, the MLflow registry, Grafana, Prefect, the training worker and the clock on ECS Fargate, with RDS PostgreSQL, S3, Secrets Manager and a kill switch. The MLOps loop: new loans, validate, score, decide, monitor, retrain, challenge and deploy.">

- **From a pull request to the cloud, one path.** The images that pass the tests are the ones published and deployed, never built again. [How it is delivered](docs/technical.md#third-pull-request-versioned-images-in-a-registry)
- **One click up, one click down.** Terraform creates the whole system in AWS and destroys it, and a kill switch turns it off if nobody does. [How it runs in AWS](docs/technical.md#step-72-cloud-and-infrastructure-as-code-the-system)
- **New models go live by themselves.** A challenger that wins is promoted in the registry and the API swaps to it without a restart. One command brings the old one back. [How the API serves](docs/technical.md#7-f5-deployment)
- **No access keys, anywhere.** GitHub enters AWS with OpenID Connect, and each service holds only the permissions it needs.
- **Same code on a laptop.** The system in the cloud is the one you can start with docker compose [in a few minutes](#run-it-yourself).

<a id="see-it-decide"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/titles/see-it-decide-dark.svg"><img src="docs/images/titles/see-it-decide-light.svg" alt="See it decide" width="184"></picture>

Real loans, with the decision the system took at the time and what happened next. Move a slider and the models answer again.

<a href="https://juangarridogarcia.github.io/credit-risk-mlops/try.html"><img src="docs/images/demo-what-if.gif" alt="Moving the yearly income and the credit score of a real loan: the chance of default, the loss and the decision change."></a>

| [How it works](https://juangarridogarcia.github.io/credit-risk-mlops/how.html) | [The loans](https://juangarridogarcia.github.io/credit-risk-mlops/loans.html) | [One loan, step by step](https://juangarridogarcia.github.io/credit-risk-mlops/loan.html?id=40198337) |
|---|---|---|
| <img src="docs/images/demo-how.png" alt="The monthly loop of the system"> | <img src="docs/images/demo-loans.png" alt="Map of real loans: what the system expected against what each loan paid"> | <img src="docs/images/demo-loan.png" alt="One loan: listed, judged, decided and its outcome"> |

The public demo is precomputed by the real system. The full one, with its training runs, registry, dashboards and alerts, opens in AWS on request: [contact me](https://www.linkedin.com/in/juan-garrido-garc%C3%ADa-phd/).

<a id="does-it-earn-more"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/titles/does-it-earn-more-dark.svg"><img src="docs/images/titles/does-it-earn-more-light.svg" alt="Does it earn more?" width="281"></picture>

Yes. The rival is the grade Lending Club shows every investor for free.

<img src="docs/images/result.png" alt="Yearly return from February to October 2015: 4.82% buying what the system picks, 3.93% buying by the grade of Lending Club.">

The rules, the period and what counts as winning were [written down before looking](docs/business_value.md), and the test was run once. Returns are not adjusted for risk.

<details>
<summary>The exact numbers</summary>

<!-- business-value:begin -->
Result (2015-02 to 2015-10, loans nobody had looked at): **wins**. Model against grade: +0.88 points of annual return (95% interval +0.63 to +1.13), +883 dollars a year on 100,000; months won 9 of 9.

| Investor | Notes | Annual return | Dollars a year on 100,000 |
|---|---|---|---|
| grade | 28564 | +3.93% | 3,934 |
| model | 28327 | +4.82% | 4,818 |

Both buy the same number of notes each month. The measurement shows only what the model adds over buying by grade, the usual rule; returns are not adjusted for risk ([D-320](docs/decisions.md#d-320), the reference investors in [business value](docs/business_value.md#12-result)).
<!-- business-value:end -->

</details>

<a id="it-watches-itself"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/titles/it-watches-itself-dark.svg"><img src="docs/images/titles/it-watches-itself-light.svg" alt="It watches itself" width="238"></picture>

- **Data.** Every delivery is checked against a contract before it touches a model. [Validation rules](docs/validation_rules.md)
- **Drift and outcomes.** Dashboards follow the inputs, the predictions and the loans that end, and alerts reach a phone. [Alert thresholds](docs/thresholds.md)
- **Retraining.** Every quarter, or sooner when real outcomes show the champion is missing.
- **Reasons.** Each prediction is stored with what moved it, and each model with its [card](docs/model_cards/pd_t0.md).

<a id="run-it-yourself"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/titles/run-it-yourself-dark.svg"><img src="docs/images/titles/run-it-yourself-light.svg" alt="Run it yourself" width="223"></picture>

With [uv](https://docs.astral.sh/uv/), Docker and `make`, on a small made-up world:

<!-- e2e:start -->
```bash
make install
make synthetic
make build
make up
make replay TO=2012-04
```
<!-- e2e:end -->

Then open the API at http://localhost:8000/docs, MLflow at http://localhost:5000, Prefect at http://localhost:4200 and Grafana at http://localhost:3000 (user `admin`). These commands, exactly as written, are tested on every pull request.

<details>
<summary>On the real file, up to the first trained models</summary>

It needs a Kaggle token in `KAGGLE_API_TOKEN`. A clean machine follows these commands on every pull request and checks that every metric comes out the same.

<!-- repro:start -->
```bash
make install
make data
make build
make up
make replay TO=2014-01
```
<!-- repro:end -->

</details>

Requirements, every command and the guide of AWS: [running the system](docs/running.md).

<a id="honest-limits"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/titles/honest-limits-dark.svg"><img src="docs/images/titles/honest-limits-light.svg" alt="Honest limits" width="202"></picture>

It lives the past: Lending Club no longer sells notes, so the system goes through its public file month by month, and never sees a month before its time. The outcomes are real, but nobody traded on these answers. The cloud is on demand, not always on. [Every limit, in full](docs/overview.md#limits-in-full).

<a id="read-more"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/titles/read-more-dark.svg"><img src="docs/images/titles/read-more-light.svg" alt="Read more" width="162"></picture>

| Document | What it answers |
|---|---|
| [The project in one read](docs/overview.md) | The question, the parts, the main decisions and the map of the repository |
| [Technical document](docs/technical.md) | What was built, how, and which numbers came out, step by step |
| [Decision log](docs/decisions.md) | Every design decision, with the options turned down and why |
| [Error log](docs/errors.md) | Every error, its cause and what keeps it from coming back |
| [Test catalogue](docs/tests.md) | What each test proves |

The research behind it, which model and why, is in [A Deep Dive into Expected Loss](https://github.com/JuanGarridoGarcia/A-Deep-Dive-into-Expected-Loss-through-Credit-Scoring-Industry-Standard-Machine-Learning).
