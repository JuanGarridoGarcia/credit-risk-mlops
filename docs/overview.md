# The project in one read

What the [README](../README.md) leaves out: the question, the parts and how they connect, the first results, the main decisions by theme and the limits. The whole story, step by step, is in the [technical document](technical.md).

## The problem

An investor on Lending Club decides, every time a loan is listed, whether to buy it, and holds it until it ends. Lending Club already shows a grade (A1 to G5) and an interest rate. The question this system answers: **does a model know more than the grade the investor already sees for free, enough to lose less money with the same budget?** Full definition in [`docs/problem.md`](problem.md).

There is no live Lending Club any more, so the system lives the past: a simulated provider delivers each month of the public file (2007 to 2018) as if it had just happened, and the system never sees a month before its time.

## How the parts connect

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

In AWS the system lives only while it is wanted: one workflow creates it, restores the photo of the world at October 2018 and gives back its HTTPS addresses; another destroys it, and a kill switch inside AWS turns it off if GitHub does not ([how it works](technical.md#step-72-cloud-and-infrastructure-as-code-the-system)).

## First results, at T0

First training, at T0 = January 2014 (36-month loans; validation: 4,324 loans, 429 defaults). Every model was judged against a grade-only baseline under the same promotion rules.

| Model | Validation result | Outcome |
|---|---|---|
| Probability of default | AUC 0.677 for the logistic regression against 0.636 for the baseline; LightGBM (0.680) is not better by more than the noise, so the simpler model wins ([D-068](decisions.md#d-068)) | Logistic regression promoted |
| Loss given default | No candidate beats the mean by grade (RMSE 0.216); every model was 5 points too low because losses rise year after year, so the level is now set on the most recent period ([D-094](decisions.md#d-094)) | Baseline stays |

Business result: an investor using the T0 models for the next 12 months (loans listed from February 2014 to January 2015, final outcomes, same budget each month) did not earn more than one using the grade alone.

| Cap (share of last month's loans) | Our models | Grade baseline |
|---|---|---|
| 5% | +8.99% | +8.95% |
| 10% | +8.46% | +8.95% |
| 20% | +7.49% | +8.70% |

Our investor is more selective, so more money stays idle, and the notes it buys do not default less. Better ranking did not become better choices under this buy rule; the result is reported as measured ([D-097](decisions.md#d-097)). The review of that rule was designed and pre-registered before any new result existed: an investor buying by our model against one buying by grade, with the same money, in dollars and annual return, a new rule, and a single measurement on loans nobody had looked at ([business value](business_value.md)). Details in the [technical document](technical.md#5-f3-model).

## Key decisions

One line per theme; each links to its full card with the alternatives considered. The full list is in the [decision log](decisions.md), and the whole story, step by step, in the [technical document](technical.md).

| Theme | Decision |
|---|---|
| Framing | The user is an investor deciding at listing time, judged on realised return at equal budget against the grade alone ([D-001](decisions.md#d-001), [D-004](decisions.md#d-004), [D-007](decisions.md#d-007)) |
| No leakage | A column is a feature only if it is proven visible at listing ([D-014](decisions.md#d-014)); training uses only loans whose outcome is fully known ([D-040](decisions.md#d-040)) |
| Fairness | State and zip code are not features, being proxies for protected attributes; the state is kept only to monitor ([D-018](decisions.md#d-018)) |
| Models | The simpler model wins unless the other is better by more than the noise ([D-068](decisions.md#d-068)); seven engineered features were offered and none passed its confirmation ([D-160](decisions.md#d-160)) |
| Architecture | One prediction path, the API, and every answer stored before it leaves ([D-008](decisions.md#d-008), [D-113](decisions.md#d-113)) |
| Orchestration | A simulated clock moves the system one month at a time, and running a month again changes nothing ([D-101](decisions.md#d-101), [D-107](decisions.md#d-107)) |
| Monitoring | Alerts by layers (drift is shown, early warning warns, a real drop is an error) with thresholds fixed at T0 and frozen ([D-147](decisions.md#d-147), [D-150](decisions.md#d-150)) |
| Retraining | Every quarter, and out of the calendar when an outcome alert shows the champion itself misses ([D-106](decisions.md#d-106), [D-165](decisions.md#d-165)) |
| Engineering | Tests approved before they are written ([D-057](decisions.md#d-057)); CI is the only way into `main` ([D-028](decisions.md#d-028)); everything from outside pinned by its fingerprint ([D-030](decisions.md#d-030)) |
| Delivery | Main publishes the images CI tested, never built again, and only after a scan and a smoke test ([D-131](decisions.md#d-131), [D-134](decisions.md#d-134)) |
| Cloud | AWS on demand, so only the hours of use are paid, with a budget, an expiry and a kill switch ([D-178](decisions.md#d-178), [D-197](decisions.md#d-197)); no access keys, only OpenID Connect ([D-181](decisions.md#d-181)) |
| Demo | Five years are lived once in AWS and kept as a photo that every session restores ([D-199](decisions.md#d-199), [D-214](decisions.md#d-214)) |
| Business value | One measurement, pre-registered, on loans nobody has looked at, with the criterion to win fixed in advance ([D-305](decisions.md#d-305), [D-308](decisions.md#d-308)) |

## Limits, in full

- **A simulation of the past.** Lending Club no longer sells notes to the public, so the system lives the public file of 2007 to 2018 month by month. The outcomes are real, but no investor ever traded on these answers.
- **The first models did not beat the grade on money.** They ranked better, but earned no more ([D-097](decisions.md#d-097)). The buying rule was designed again, and measured once on loans nobody had looked at ([business value](business_value.md)). Returns are not adjusted for risk.
- **The loss model never beat the mean by grade**, so that baseline serves.
- **The PD is one probability over the whole life of the loan**, not a curve in time; a survival model (a lifetime PD, as in IFRS 9) is a possible next step.
- **Fairness is watched, not measured on people.** The file has no protected attributes; the state is only monitored ([D-018](decisions.md#d-018)).
- **The cloud is on demand, not always on.** A session lasts 1 to 12 hours and starts from the photo of October 2018. The database has one zone and no backups, on purpose, so it can be destroyed without a hand.
- **The tools share one password** behind CloudFront, with no domain of its own ([D-188](decisions.md#d-188)); the live demo site has another ([D-261](decisions.md#d-261)).
- **The hourly expiry of GitHub does not always run** ([E-099](errors.md#e-099)); the kill switch inside AWS covers it at the end of each session.

## Repository map

| Path | Contents |
|---|---|
| `src/credit_risk/` | The system, as an installable Python package |
| `tests/` | `unit/` (no services) and `integration/` (Docker) |
| `docs/` | [Problem](problem.md), [data audit](data_audit.md), [decisions](decisions.md), [errors](errors.md), [validation rules](validation_rules.md), [test catalogue](tests.md), [alert thresholds](thresholds.md), [engineered features](features.md), [technical document](technical.md) |
| `grafana/` | Dashboards, data source and alert delivery, built into an image of the project |
| `infra/` | Terraform of AWS: `bootstrap/` is the base of the account (state bucket, trust in GitHub, budget), applied once from CloudShell; `data/` the bucket of the real file; `system/` the system, created and destroyed by the workflows |
| `ci/` | What the workflows decide, testable without GitHub or AWS: publication of the images, sessions in AWS |
| `notebooks/` | Exploration and report notebooks (never production code) |
| `reports/` | Tables and figures generated by the notebooks and by the study of the thresholds |
