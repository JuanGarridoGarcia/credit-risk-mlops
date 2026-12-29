# Decision log

Every design decision of the project: when, what, which alternatives were considered, why, and what it implies. The format is [D-033](#d-033).

Rules: a decision is never deleted or rewritten. If it changes, a new decision supersedes it and the old one is marked `Superseded by D-0XX`. Statuses: `Active`, `Proposed` (not decided yet), `Superseded`.

## Index

| ID | Date | Step | Decision | Status |
|---|---|---|---|---|
| [D-001](#d-001) | 2026-11-20 | 0.1 | The user is an investor deciding at listing time | Active |
| [D-002](#d-002) | 2026-11-20 | 0.1 | Production serves PD, LGD and expected loss | Active |
| [D-003](#d-003) | 2026-11-20 | 0.1 | Lifetime default target; 12-month default rate as early warning | Active |
| [D-004](#d-004) | 2026-11-20 | 0.1 | PD baseline: logistic regression on `grade` | Active |
| [D-005](#d-005) | 2026-11-20 | 0.1 | LGD baseline: mean LGD by grade | Active |
| [D-006](#d-006) | 2026-11-20 | 0.1 | Model metrics: ranking and calibration | Active |
| [D-007](#d-007) | 2026-11-20 | 0.1 | Business metric: realised return at equal budget | Active |
| [D-008](#d-008) | 2026-11-20 | 0.1 | Single prediction path: the API | Active |
| [D-009](#d-009) | 2026-11-20 | 0.1 | Constraints: explainability, latency, cost, fairness, no future data | Active |
| [D-010](#d-010) | 2026-11-20 | 0.1 | Buy rule decided in F3 | Active |
| [D-011](#d-011) | 2026-11-20 | 1.4 (advanced) | Decision log created in F0 | Active |
| [D-012](#d-012) | 2026-11-21 | 0.2 | Data source: full Lending Club file pinned by SHA-256 | Active |
| [D-013](#d-013) | 2026-11-21 | 0.2 | PD label mapping; old-policy loans removed | Active |
| [D-014](#d-014) | 2026-11-21 | 0.2 | Only fields proven visible at listing can be features | Active |
| [D-015](#d-015) | 2026-11-21 | 0.2 | Free text not used in v1 | Active |
| [D-016](#d-016) | 2026-11-21 | 0.2 | Late-starting fields enter at a retraining | Active |
| [D-017](#d-017) | 2026-11-21 | 0.2 | LGD trained on charge-offs at least 12 months old | Active |
| [D-018](#d-018) | 2026-11-21 | 0.2 | `addr_state` and zip code are not features | Active |
| [D-019](#d-019) | 2026-11-22 | 1.1 | Dependency manager: uv | Active |
| [D-020](#d-020) | 2026-11-22 | 1.1 | Python 3.12 | Active |
| [D-021](#d-021) | 2026-11-22 | 1.1 | `src/` layout, package `credit_risk`, notebooks never hold production code | Active |
| [D-022](#d-022) | 2026-11-22 | 1.1 | Code quality: ruff + mypy | Active |
| [D-023](#d-023) | 2026-11-22 | 1.1 | pre-commit hooks | Active |
| [D-024](#d-024) | 2026-11-22 | 1.1 | Audit notebook dependencies move into a uv group with the exact F0 versions | Active |
| [D-025](#d-025) | 2026-11-22 | 1.2 | Docker base image: `python:3.12-slim`, two stages, pinned by digest, non-root | Active |
| [D-026](#d-026) | 2026-11-22 | 1.2 | Minimal image now, plus a test stage | Active |
| [D-027](#d-027) | 2026-11-22 | 1.2 | docker compose holds only Postgres 18 for now | Active |
| [D-028](#d-028) | 2026-11-22 | 1.3 | CI: four parallel jobs on every PR and push to main | Active |
| [D-029](#d-029) | 2026-11-22 | 1.3 | Scheduled security scans and Dependabot | Active |
| [D-030](#d-030) | 2026-11-22 | 1.3 | Actions pinned by commit hash; workflows read-only | Active |
| [D-031](#d-031) | 2026-11-22 | 1.3 | Coverage measured with branches; minimum set in F2 | Active |
| [D-032](#d-032) | 2026-11-22 | 1.3 | Branch protection of `main`, no bypass, no required approval | Active |
| [D-033](#d-033) | 2026-11-22 | 1.4 | Decision log format: index plus one card per decision | Active |
| [D-034](#d-034) | 2026-11-22 | 1.4 | Error log format; F0 errors moved into it | Active |
| [D-035](#d-035) | 2026-11-22 | 1.4 | README as showcase, `docs/technical.md` as manual | Active (amended by [D-266](#d-266)) |
| [D-036](#d-036) | 2026-11-22 | 1.4 | Repository documents in English | Active |
| [D-037](#d-037) | 2026-11-22 | 1.1 | Work branch named by the system | Active |
| [D-038](#d-038) | 2026-11-22 | 1.3 | Base image patch not yet published upstream: wait for the official image | Active |
| [D-039](#d-039) | 2026-11-23 | 2.1 | Simulated arrival: listings and outcomes as two separate streams | Active |
| [D-040](#d-040) | 2026-11-23 | 2.3 (audit 9.4) | Training labels: matured cohorts only | Active |
| [D-041](#d-041) | 2026-11-23 | 2.1 (audit 9.5) | Simulation window: first training 2014-01, replay 2014-01 to 2018-12 | Active |
| [D-042](#d-042) | 2026-11-23 | 2.3 (audit 9.6) | Validation split: out-of-time, last 6 listing months | Superseded by [D-069](#d-069) |
| [D-043](#d-043) | 2026-11-23 | 2.1 | A separate simulator is the only code that reads the 2019 file | Active |
| [D-044](#d-044) | 2026-11-23 | 2.1 | Two table layers: raw (text as delivered) and clean (typed) | Active |
| [D-045](#d-045) | 2026-11-23 | 2.1 | Cleaning in one Python module; batch-only logic in SQL | Active |
| [D-046](#d-046) | 2026-11-23 | 2.1 | polars in system code; conversion only at the model boundary | Active |
| [D-047](#d-047) | 2026-11-23 | 2.1 | Database access: psycopg 3 with SQL in `.sql` files, `COPY` for bulk loads | Active |
| [D-048](#d-048) | 2026-11-23 | 2.1 | Schema migrations with dbmate, plain SQL, never edited once merged | Active |
| [D-049](#d-049) | 2026-11-23 | 2.1 | Idempotent loads: replace the whole period in one transaction, plus a load log | Active |
| [D-050](#d-050) | 2026-11-23 | 2.1 | Deliveries written as gzip-compressed CSV, all text | Active |
| [D-051](#d-051) | 2026-11-23 | 2.1 | Cleaning is minimal and has no opinions | Active |
| [D-052](#d-052) | 2026-11-23 | 2.1 | Image size budget raised from 300 to 500 MB | Superseded by [D-078](#d-078) |
| [D-053](#d-053) | 2026-11-23 | 2.2 | Validation rules written with pandera on polars | Active |
| [D-054](#d-054) | 2026-11-23 | 2.2 | Two severity levels: a critical rule stops the run, a warning is reported and stored | Active |
| [D-055](#d-055) | 2026-11-23 | 2.2 | A critical failure stops the whole month; no row quarantine | Active |
| [D-056](#d-056) | 2026-11-23 | 2.2 | Allowed values come from a dated contract: the 2013-12 base plus dated changes | Active |
| [D-057](#d-057) | 2026-11-23 | 2.2 | Every test is listed in a catalogue kept in step with the code by a test | Active |
| [D-058](#d-058) | 2026-11-23 | 2.3 | A training set version is an immutable snapshot plus a manifest of where it came from | Active |
| [D-059](#d-059) | 2026-11-23 | 2.3 | Snapshots in object storage by content hash; manifests in Postgres | Active |
| [D-060](#d-060) | 2026-11-23 | 2.3 | A snapshot is two files: what training may see, and what only evaluation may see | Active |
| [D-061](#d-061) | 2026-11-23 | 2.3 | Two hashes: the content hash names a version, the file checksum guards the stored file | Active |
| [D-062](#d-062) | 2026-11-23 | 2.4 | Two layers of preparation: fixed transformations in the package, learned ones inside the model | Active |
| [D-063](#d-063) | 2026-11-23 | 2.4 | v1 features: the columns filled since 2007 plus two required transformations; engineered features are F3 experiments | Active |
| [D-064](#d-064) | 2026-11-23 | F2 (cross-cutting) | Coverage: 85% of branches over unit and integration tests, 90% of the lines each pull request changes | Active |
| [D-065](#d-065) | 2026-11-23 | F2 (cross-cutting) | The audit notebook runs in CI every week and on pull requests that touch it, and must reproduce its outputs | Active |
| [D-066](#d-066) | 2026-11-23 | F3 (cross-cutting) | uv, the uv_build backend and the uv Docker image move together, to 0.13.9 | Active (amended by [D-221](#d-221)) |
| [D-067](#d-067) | 2026-11-23 | 3.1 | F3 fixes a training procedure, not a model, using only data available at T0 | Active |
| [D-068](#d-068) | 2026-11-23 | 3.2 | PD candidates: logistic regression and one gradient boosting model; within the noise, the simpler wins | Active |
| [D-069](#d-069) | 2026-11-23 | 3.1 | Validation split per term: the last 6 matured listing months of each term | Active |
| [D-070](#d-070) | 2026-11-23 | 3.1 | Coverage rule: a term is scored only with at least 200 defaults in its training and 200 in its validation | Active |
| [D-071](#d-071) | 2026-11-23 | 3.2 | `installment` never enters; a recomputed instalment and its ratio to income are F3 experiments | Active |
| [D-072](#d-072) | 2026-11-23 | 3.2 | The gradient boosting candidate is LightGBM | Active |
| [D-073](#d-073) | 2026-11-23 | 3.2 | Hyperparameters are tuned on an inner time split of the training set; validation stays clean | Active |
| [D-074](#d-074) | 2026-11-23 | 3.2 | Search: Optuna TPE with 50 seeded trials for LightGBM, a grid over `C` for the logistic regression | Active |
| [D-075](#d-075) | 2026-11-23 | 3.2 | "Better by more than the noise": the 95% paired bootstrap interval of the difference lies above zero | Active |
| [D-076](#d-076) | 2026-11-23 | 3.2 | The PD is calibrated with Platt scaling fitted on the validation set | Active |
| [D-077](#d-077) | 2026-11-23 | 3.2 | No refit on training plus validation: the deployed model is exactly the one measured | Active |
| [D-078](#d-078) | 2026-11-23 | 3.2 | Two images from one Dockerfile: `serve` (budget 800 MB) and `train` (budget 1.5 GB) | Active |
| [D-079](#d-079) | 2026-11-23 | 3.2 | Tracking: an MLflow server in docker compose, metadata in its own Postgres database, artefacts in object storage | Active |
| [D-080](#d-080) | 2026-11-23 | 3.3 | Monotone constraints on nine features with an undisputed direction; sign test for the logistic regression | Active |
| [D-081](#d-081) | 2026-11-23 | 3.3 | Key segments: grade, covered term and listing quarter; a new model fails if it is clearly worse in any of them | Active |
| [D-082](#d-082) | 2026-11-23 | 3.4 | Automatic promotion when every rule passes, with evidence, an alert and a tested rollback | Active |
| [D-083](#d-083) | 2026-11-23 | 3.5 | The API returns the four main reasons of each prediction; the full SHAP vector is stored with it | Active |
| [D-084](#d-084) | 2026-11-24 | 3.x (buy rule, open since problem.md) | Buy rule: buy when the expected return beats a minimum chosen on validation | Superseded by [D-303](#d-303), [D-304](#d-304) (in force until F7b PR 2) |
| [D-085](#d-085) | 2026-11-24 | 3.x (buy rule) | Budget: one 25 dollar note per loan, a monthly cap of 10% of last month's listings, idle cash earns nothing | Partly superseded by [D-302](#d-302) (in force until F7b PR 2) |
| [D-086](#d-086) | 2026-11-24 | 3.3 | Behavioural model tests: invariance, direction, minimum cases, prediction time, and bad models that must fail | Active |
| [D-087](#d-087) | 2026-11-24 | 3.2 | LGD candidates: regularised linear regression and LightGBM against the mean by grade, with the PD machinery | Active |
| [D-088](#d-088) | 2026-11-24 | 3.2 (changes step 2.3) | The LGD label is a column of the training file, computed when the snapshot is built | Active |
| [D-089](#d-089) | 2026-11-24 | F3 (cross-cutting) | F3 is delivered in three pull requests: data, training, explanation and business | Active |
| [D-090](#d-090) | 2026-11-24 | 3.4 | With no PD champion yet, the first model must beat the grade-only baseline; otherwise the baseline is the champion | Active |
| [D-091](#d-091) | 2026-11-24 | 3.2 | The MLflow server of docker compose runs from our `train` image | Active |
| [D-092](#d-092) | 2026-11-24 | 3.2 | The logistic regression keeps the signs of [D-080](#d-080) by removing a wrong-signed feature and refitting | Active |
| [D-093](#d-093) | 2026-11-24 | 3.3 | A key segment blocks a promotion only if it is clearly worse by more than a margin | Active |
| [D-094](#d-094) | 2026-11-24 | 3.2 | The level of every LGD model is corrected on validation, like Platt scaling for the PD | Active |
| [D-095](#d-095) | 2026-11-24 | 3.5 | A model card is generated for every registered version and stored with it | Active |
| [D-096](#d-096) | 2026-11-24 | 3.5 | The realised return is measured on the 12 months after T0; validation only chooses the minimum of the buy rule | Active |
| [D-097](#d-097) | 2026-11-24 | 3.5 | The business result at T0 is reported as measured; improving the buy rule is a later decision | Active (the later decision: [D-300](#d-300) to [D-319](#d-319)) |
| [D-098](#d-098) | 2026-11-24 | F4 | Scope of F4: the orchestrated training flow and a simulated clock; batch prediction (step 4.2) moves to F5 | Active |
| [D-099](#d-099) | 2026-11-24 | 4.1 | Orchestrator: Prefect 3 | Active |
| [D-100](#d-100) | 2026-11-24 | 4.1 | Tasks are cut where their result is stored; only identifiers travel between them; PD and LGD apart | Active (amended by [D-105](#d-105)) |
| [D-101](#d-101) | 2026-11-24 | 4.1 | Training is idempotent by a key kept in MLflow: model, training set version and code commit | Active |
| [D-102](#d-102) | 2026-11-24 | 4.1 | Only transient failures are retried: 3 attempts after 10, 30 and 90 seconds | Active |
| [D-103](#d-103) | 2026-11-24 | 4.1 | Prefect in the `train` group, accepting three version downgrades; server and worker from the `train` image | Active |
| [D-104](#d-104) | 2026-11-24 | 4.1 | The load task catches up every delivered month up to the one asked | Active |
| [D-105](#d-105) | 2026-11-24 | 4.1 | Publishing deliveries is not a task of the system's flow ([D-043](#d-043) kept) | Active |
| [D-106](#d-106) | 2026-11-24 | 4.1 | Retraining every quarter (January, April, July, October); every month is loaded | Active |
| [D-107](#d-107) | 2026-11-24 | 4.1 | The simulated clock: an "advance one month" flow with its state in `sim.clock` | Active |
| [D-108](#d-108) | 2026-11-24 | 4.1 | Alerts recorded in `ops.alerts`; the channel that delivers them is chosen in F6 | Active (channel chosen in [D-148](#d-148)) |
| [D-109](#d-109) | 2026-11-24 | F5 | Scope of F5 and three pull requests: the API, the replayer, the published image | Active |
| [D-110](#d-110) | 2026-11-24 | 5.1 | The API loads the champions from the MLflow registry by their alias | Active |
| [D-111](#d-111) | 2026-11-24 | 5.1 | A new champion reaches the API by a notice from the flow, with polling as the safety net | Active |
| [D-112](#d-112) | 2026-11-24 | 5.1 | The API returns the risk, the expected return and whether it passes the buy threshold; the monthly cap stays with the investor | Active |
| [D-113](#d-113) | 2026-11-24 | 5.1 | `serving.predictions`: one row per prediction, columns for what is filtered, jsonb for what is audited | Active |
| [D-114](#d-114) | 2026-11-24 | 5.1 | A loan is stored once per pair of models (unique key in the database) | Active |
| [D-115](#d-115) | 2026-11-24 | 5.1 | Every request: a JSON log line and a row in `serving.requests`; rejected ones keep body and errors | Active |
| [D-116](#d-116) | 2026-11-24 | 5.1 | The API takes listings as the provider delivers them and cleans them with the code of the monthly load | Active |
| [D-117](#d-117) | 2026-11-24 | 5.1 | A batch answers each loan on its own; only a malformed batch is refused whole | Active |
| [D-118](#d-118) | 2026-11-24 | 5.1 | API keys, one list per permission, several valid at once for rotation | Active (its rotation in AWS superseded by [D-190](#d-190)) |
| [D-119](#d-119) | 2026-11-24 | 5.1 | FastAPI and uvicorn in the main dependencies, at the version Prefect allows | Active |
| [D-120](#d-120) | 2026-11-24 | 5.1 | The buy rule is registered in MLflow like a model, and chosen again when the champion pair changes | Partly superseded by [D-304](#d-304) (in force until F7b PR 2) |
| [D-121](#d-121) | 2026-11-24 | 5.1 | A prediction is written before it is answered, in the same transaction | Active |
| [D-122](#d-122) | 2026-11-24 | 5.1 (changes T18.13) | Latency is measured under an open load of 20 requests a second; capacity is measured apart | Active |
| [D-123](#d-123) | 2026-11-25 | 4.2 (in F5) | The replayer is the simulated investor: a step of `advance`, after publishing a month and before the system's flow | Active |
| [D-124](#d-124) | 2026-11-25 | 4.2 (in F5) | The investor reports what it bought to the API (`POST /purchases`, `serving.purchases`) | Active |
| [D-125](#d-125) | 2026-11-25 | 4.2 (in F5) | The investor retries an API that does not answer, then stops the clock; a refused listing is not bought and is counted | Active |
| [D-126](#d-126) | 2026-11-25 | 4.2 (in F5) | Every answer carries a `prediction_id`; a purchase names only that id; exceptions to the rule are recorded, not refused | Active |
| [D-127](#d-127) | 2026-11-25 | 4.2 (in F5) | The investor starts the month after T0 | Active |
| [D-128](#d-128) | 2026-11-25 | 4.2 (in F5) | A purchase carries its amount, in notes of 25 dollars, up to the loan's amount | Active |
| [D-129](#d-129) | 2026-11-25 | 4.2 (in F5) | The client's own order number makes a repeated purchase harmless and allows repurchases | Active |
| [D-130](#d-130) | 2026-11-25 | 5.2 | The images are published to GitHub Container Registry; ECR comes with AWS in F7 | Active (its ECR part superseded by [D-185](#d-185)) |
| [D-131](#d-131) | 2026-11-25 | 5.2 | Both application images, serve and train, are published; the test image stays in CI | Active |
| [D-132](#d-132) | 2026-11-25 | 5.2 | Tags: the commit (`sha-abc1234`) and `main` on every merge, the version `X.Y.Z` on a release tag `vX.Y.Z` | Active |
| [D-133](#d-133) | 2026-11-25 | 5.2 | Images are published by a fifth CI job, after the four pass on main, without building again | Active |
| [D-134](#d-134) | 2026-11-25 | 5.2 | The smoke test asks the published images for a real prediction; `main` moves only if it passes | Active |
| [D-135](#d-135) | 2026-11-25 | 5.2 | Trivy scans each image before it is published and blocks on HIGH or CRITICAL | Active (amended by [D-265](#d-265)) |
| [D-136](#d-136) | 2026-11-25 | 5.2 | The published images are public | Active |
| [D-137](#d-137) | 2026-11-25 | 6.1 | Scope of F6 and three pull requests: drift and metrics, dashboard and alerts, triggered retraining | Active |
| [D-138](#d-138) | 2026-11-26 | 6.1 | The drift reference is the 12 months of listings before the champions' cutoff, renewed with each promotion | Active |
| [D-139](#d-139) | 2026-11-26 | 6.1 | Drift is measured with the PSI, bins from the reference and a bin for missing and new values; KS for information | Active |
| [D-140](#d-140) | 2026-11-26 | 6.1 | Drift is computed with our own code, not with Evidently | Active |
| [D-141](#d-141) | 2026-11-26 | 6.1 | What is watched is what the models received and answered (`serving.predictions`) | Active |
| [D-142](#d-142) | 2026-11-26 | 6.1 | The reference is scored by the flow with the API's own scoring; only its bins are kept | Active |
| [D-143](#d-143) | 2026-11-26 | 6.1 | Early warning: the 12-month default rate of a cohort against PD x the first-year share of defaults | Active |
| [D-144](#d-144) | 2026-11-26 | 6.1 | A matured cohort is measured with the metrics of promotion, the LGD and the realised return | Active |
| [D-145](#d-145) | 2026-11-26 | 6.1 | Monitoring is a task of the system's flow, every month, after loading and before training | Active |
| [D-146](#d-146) | 2026-11-26 | 6.1 | One table per kind of measure, in a schema `monitoring` | Active |
| [D-147](#d-147) | 2026-11-26 | 6.2 | The rules that decide an alert run in Python in the monthly flow; Grafana shows and delivers | Active |
| [D-148](#d-148) | 2026-11-26 | 6.2 | Alerts are delivered by a Telegram bot; with no secrets Grafana starts with no channel | Active |
| [D-149](#d-149) | 2026-11-26 | 6.2 | Alerts by layers: input drift never alerts, prediction drift and early warning are warnings, a real drop is an error | Active |
| [D-150](#d-150) | 2026-11-26 | 6.2 | Thresholds calibrated by a study of the history known at T0; 2014 to 2018 is their exam | Active |
| [D-151](#d-151) | 2026-11-26 | 6.2 | A new LGD with a large level correction is promoted by the usual rules, with a warning | Active |
| [D-152](#d-152) | 2026-11-26 | 6.2 | Three linked dashboards: System, Data and Model, on the simulated time | Active |
| [D-153](#d-153) | 2026-11-26 | 6.2 | Dashboards as Grafana JSON in the repository, provisioned; a test runs the SQL of every panel | Active |
| [D-154](#d-154) | 2026-11-26 | 6.2 | Every attempt of every task is recorded in `ops.task_runs` | Active |
| [D-155](#d-155) | 2026-11-26 | 6.2 | Grafana reads with a read-only role and asks for a login; no anonymous access until F8 | Active |
| [D-156](#d-156) | 2026-11-26 | 6.2 | The values of the thresholds, by rules written before reading the study | Active |
| [D-157](#d-157) | 2026-11-26 | 6.2 | The study of the thresholds runs whole in CI, on the history of the clock tests with dates of its own | Active |
| [D-158](#d-158) | 2026-11-28 | 6.2 | A fresh start with no champion yet is an `info`, recorded and never delivered; a champion lost after serving stays an error | Active |
| [D-159](#d-159) | 2026-11-28 | 6.2 | Engineered features: a closed list of seven candidates, each with a meaning an analyst can explain, written before measuring | Active |
| [D-160](#d-160) | 2026-11-28 | 6.2 | The candidates are chosen on the inner split of the training data and confirmed once on validation by the rule of [D-075](#d-075) | Active |
| [D-161](#d-161) | 2026-11-28 | 6.2 | Forward selection, for the PD and the LGD apart, with the whole procedure each time | Active |
| [D-162](#d-162) | 2026-11-28 | 6.2 | A candidate passes a step if the 80% paired bootstrap interval of its improvement is above zero | Active |
| [D-163](#d-163) | 2026-11-28 | 6.2 | The new features of the PD keep fixed directions, as those of [D-080](#d-080); the instalment and the LGD have none | Active |
| [D-164](#d-164) | 2026-11-28 | 6.2 | The selection runs once, at T0; what it accepts is the second version of the features, fixed for every retraining | Active |
| [D-165](#d-165) | 2026-11-28 | 6.3 | Retraining is mixed: the quarterly calendar stays, and an outcome alert in another month starts the flow out of turn | Active |
| [D-166](#d-166) | 2026-11-28 | 6.3 | A triggered retraining also corrects the level of the PD with a factor on the odds, fitted on the first year of recent cohorts | Active |
| [D-167](#d-167) | 2026-11-28 | 6.3 | Only the outcome alerts start a retraining: an early warning or a drop of real performance | Active |
| [D-168](#d-168) | 2026-11-28 | 6.3 | The level of the PD is corrected in every retraining, scheduled or triggered | Active |
| [D-169](#d-169) | 2026-11-28 | 6.3 | The factor is fitted on the six newest cohorts whose first year is known, scored again by the model it corrects | Active |
| [D-170](#d-170) | 2026-11-28 | 6.3 | The factor applies only if its 95% interval excludes 1; otherwise it is 1 | Active |
| [D-171](#d-171) | 2026-11-28 | 6.3 | The retrained model is judged without the factor; the champion that comes out gets it as a new version, promoted by its own rule | Active |
| [D-172](#d-172) | 2026-11-28 | 6.3 | An outcome alert starts a retraining only if the factor of the current champion is also out of the noise | Active |
| [D-173](#d-173) | 2026-11-29 | 6.3 | After the exam, the level correction stays as it was designed and its result is recorded as it came | Active |
| [D-174](#d-174) | 2026-11-29 | F7 (before 7.1) | The unit tests run once in each place: their coverage is joined with that of the integration tests in a job of its own, and the tests inside the image get a job of their own | Active |
| [D-175](#d-175) | 2026-11-29 | F7 | Scope of F7: five pull requests, with step 7.2 in two (the base of the account, then the deployed system) | Active (the deployed system in two pull requests, [D-193](#d-193)) |
| [D-176](#d-176) | 2026-11-29 | 7.1 | The end to end test runs on a made-up world in every pull request, and the real file is followed up to T0 every week to reproduce the published results | Active (amended by [D-254](#d-254)) |
| [D-177](#d-177) | 2026-11-29 | 7.1 | The simulated world is configuration: source file, its hash and first month by environment variables, the real ones by default; the made-up source moves into the package | Active |
| [D-178](#d-178) | 2026-12-01 | 7.2 | The system lives in AWS on demand: one command creates it, another destroys it; only the base stays | Active |
| [D-179](#d-179) | 2026-12-01 | 7.2 | The system runs on managed services: ECS Fargate for the containers, RDS for Postgres, a load balancer and S3 for the artifacts | Active |
| [D-180](#d-180) | 2026-12-01 | 7.2 | One region, Ireland (eu-west-1) | Superseded by [D-211](#d-211) |
| [D-181](#d-181) | 2026-12-01 | 7.2 | GitHub enters AWS with OpenID Connect and no stored key; plans are read-only, only main applies, and the workflows may be launched while building | Active |
| [D-182](#d-182) | 2026-12-01 | 7.2 | The infrastructure is written in Terraform | Active |
| [D-183](#d-183) | 2026-12-01 | 7.2 | The Terraform states live in an S3 bucket of the account, versioned and encrypted, with the lock in S3 itself | Active |
| [D-184](#d-184) | 2026-12-01 | 7.2 | Spending is watched by a budget that warns and by an expiry that destroys the system by itself | Active (amended by [D-218](#d-218)) |
| [D-185](#d-185) | 2026-12-01 | 7.2 | AWS pulls the images straight from GitHub Container Registry; no copy in ECR | Active |
| [D-186](#d-186) | 2026-12-01 | 7.2 | Every part of the system goes to AWS | Active |
| [D-187](#d-187) | 2026-12-01 | 7.2 | The containers live in private subnets and reach the internet through one NAT gateway | Active |
| [D-188](#d-188) | 2026-12-01 | 7.2 | The system is reached through CloudFront, with HTTPS and a password in front of MLflow, Prefect and Grafana | Active |
| [D-189](#d-189) | 2026-12-01 | 7.2 | The real file is kept once in a data bucket that outlives the sessions, filled from GitHub | Active |
| [D-190](#d-190) | 2026-12-01 | 7.2 | RDS keeps the database password; the other secrets are new in each session, in Parameter Store | Active |
| [D-191](#d-191) | 2026-12-01 | 7.2 | A golden state of the system, lived once from 2014 to 2018, is restored at each start | Active |
| [D-192](#d-192) | 2026-12-01 | 7.2 | The containers run on Fargate, x86, on demand | Active |
| [D-193](#d-193) | 2026-12-01 | 7.2 | The deployed system comes in two pull requests: first on and off from T0, then the golden state | Active |
| [D-194](#d-194) | 2026-12-01 | 7.2 | The files the clock and the worker share live in S3, through local mirrors | Active |
| [D-195](#d-195) | 2026-12-01 | 7.2 | Grafana runs from an image of the project, with its provisioning inside | Active |
| [D-196](#d-196) | 2026-12-01 | 7.2 | The services find each other by private DNS names of Cloud Map | Active |
| [D-197](#d-197) | 2026-12-01 | 7.2 | A kill switch inside AWS stops what costs if GitHub did not turn the system off, or if the NAT moves too much | Active |
| [D-198](#d-198) | 2026-12-01 | 7.2 | Grafana stays on 12.4; the major version 13 of Dependabot is closed for now | Superseded by [D-208](#d-208) |
| [D-199](#d-199) | 2026-12-01 | 7.2 | The photo of the system lives up to 2018-10; the demo lives November and December live | Active |
| [D-200](#d-200) | 2026-12-01 | 7.2 | The databases of the photo are a pg_dump in the data bucket, restored by a one-off task at each start | Active |
| [D-201](#d-201) | 2026-12-01 | 7.2 | The files of the photo are read-only under golden/; each session gets a copy made by S3 in its own folder | Active |
| [D-202](#d-202) | 2026-12-01 | 7.2 | The photo is built in five chunks of a year, each a session of its own | Superseded by [D-214](#d-214) |
| [D-203](#d-203) | 2026-12-01 | 7.2 | Photos are versions with a manifest; a pointer moves to a new one only after the whole build, and the last two are kept | Active (amended by [D-220](#d-220)) |
| [D-204](#d-204) | 2026-12-01 | 7.2 | aws-up starts from the current photo by default, or from T0 | Active |
| [D-205](#d-205) | 2026-12-01 | 7.2 | While a photo is built, the clock has 4 vCPU and 8 GB | Active |
| [D-206](#d-206) | 2026-12-01 | 7.2 | Each chunk of a build saves its own version of the photo | Superseded by [D-216](#d-216) |
| [D-207](#d-207) | 2026-12-01 | 7.2 | Every session checks the quota of Fargate of the account before creating anything | Active |
| [D-208](#d-208) | 2026-12-01 | 7.2 | Grafana moves to 13.3.2 with only its Postgres data source plugin | Active |
| [D-209](#d-209) | 2026-12-03 | 7.2 | The base images of the Dockerfile go in FROM lines of their own, and dbmate has one source | Active |
| [D-210](#d-210) | 2026-12-03 | 7.2 | The account moves to the paid plan with the advanced features of AWS, and the system lives in its project account | Active |
| [D-211](#d-211) | 2026-12-03 | 7.2 | One region, Stockholm (eu-north-1), the region of the account | Active |
| [D-212](#d-212) | 2026-12-09 | 7.2 | Dependabot sends one pull request a week for every ecosystem together | Superseded by [D-213](#d-213) |
| [D-213](#d-213) | 2026-12-09 | 7.2 | Dependabot goes back to one group per ecosystem, majors one by one | Active |
| [D-214](#d-214) | 2026-12-12 | 7.2 | The photo is built in one long session, driven month by month by a task inside AWS | Active |
| [D-215](#d-215) | 2026-12-12 | 7.2 | While a photo is built, the database is a db.t4g.large; demos keep the db.t4g.micro | Active (amended by [D-223](#d-223)) |
| [D-216](#d-216) | 2026-12-12 | 7.2 | A checkpoint once 90 minutes of work have passed since the last photo | Active |
| [D-217](#d-217) | 2026-12-12 | 7.2 | Checkpoints live under checkpoints/, which S3 empties after 7 days | Active |
| [D-218](#d-218) | 2026-12-12 | 7.2 | A session that builds the photo lasts 20 hours at most; demos keep 1 to 12 | Active |
| [D-219](#d-219) | 2026-12-12 | 7.2 | A build gives up when a month does not end within 120 minutes | Active |
| [D-220](#d-220) | 2026-12-12 | 7.2 | A failed build is resumed by hand, from its newest whole checkpoint made with the same commit | Active |
| [D-221](#d-221) | 2026-12-14 | 7.3 | One version of uv, in pyproject.toml: every workflow reads it and a test holds the image and uv_build on it | Active |
| [D-222](#d-222) | 2026-12-14 | 7.3 | The worker and the clock are healthy by a file of their own, written once their deployments exist: no health check asks another service | Active |
| [D-223](#d-223) | 2026-12-14 | 7.3 | A demo from the photo has the db.t4g.large of a build; a demo from T0 keeps the micro | Active |
| [D-224](#d-224) | 2026-12-14 | F7c | The worker has a role of its own that reaches only its session; only the clock reaches the source of the world, in AWS as in compose | Active |
| [D-225](#d-225) | 2026-12-14 | F7c | A rollback puts the buy rule and the thresholds of the next month in step with the new pair, and the API alerts a month with thresholds but none for its pair | Active |
| [D-226](#d-226) | 2026-12-14 | F7c | A hyperparameter search keeps its best trial with a score; with none, the champion stays that month with an alert of error | Active |
| [D-227](#d-227) | 2026-12-14 | F7c | One advance of the clock at a time: an advisory lock of Postgres, and a second advance fails at once | Active |
| [D-228](#d-228) | 2026-12-14 | F7c | The reference of a new pair is scored without explanations: past loans are never explained again | Active |
| [D-229](#d-229) | 2026-12-14 | F7c | The clock has 4 vCPU and 8 GB in every session, so that a demo can retrain | Active |
| [D-230](#d-230) | 2026-12-14 | F7c | A task writes its row when it starts and beats every minute; a silent running row is a task that died, alerted once | Active |
| [D-231](#d-231) | 2026-12-14 | F7c | The simulated world ends in its last month with new loans, 2018-12 | Active |
| [D-232](#d-232) | 2026-12-14 | F7c | The clock records its own tasks and alerts its own failures, one alert per failure and none for a refusal | Active |
| [D-233](#d-233) | 2026-12-14 | F7c | A bootstrap with a resample that has no value fails loudly | Active |
| [D-234](#d-234) | 2026-12-14 | F7c | A process that serves deployments deletes its ready file first of all, through one shared start | Active |
| [D-235](#d-235) | 2026-12-20 | F7c | The project is frozen: no Dependabot, and the weekly scans only report | Active |
| [D-236](#d-236) | 2026-12-20 | F7c | The panels of the API, in real time, have a dashboard of their own; the other four keep the simulated months | Active |
| [D-237](#d-237) | 2026-12-20 | F7c | A drawn alert threshold always lies inside the axis of its panel | Active |
| [D-238](#d-238) | 2026-12-20 | F7c | MLflow in AWS takes changes from the browser only through its own CloudFront address | Active |
| [D-239](#d-239) | 2026-12-20 | F8 | During the freeze, the base image still takes the official patches of Debian, checked against the photo | Active |
| [D-240](#d-240) | 2026-12-20 | F8 | The gate of Trivy also runs on every pull request, and scans every image before it fails | Active (amended by [D-265](#d-265)) |
| [D-241](#d-241) | 2026-12-20 | F8 | The demo answers through read-only endpoints of the same API, which save nothing | Active |
| [D-242](#d-242) | 2026-12-20 | F8 | The demo answers each loan with the models of its month, beside the champion of now | Active |
| [D-243](#d-243) | 2026-12-20 | F8 | A visitor may change five values of a loan, inside the limits a person could have | Active |
| [D-244](#d-244) | 2026-12-20 | F8 | The demo's sample and labels come from the official measurement, with a fixed rule | Active |
| [D-245](#d-245) | 2026-12-20 | F8 | The file of the demo is made by the real system, on the photo, in a workflow of GitHub | Active |
| [D-246](#d-246) | 2026-12-20 | F8 | The public demo: a layered story, a static page at no cost, the full system on request | Active |
| [D-247](#d-247) | 2026-12-21 | F8 | Each loan of the demo shows the system against the grade: their expected return, the bar of the month and why each bought or skipped it | Active |
| [D-248](#d-248) | 2026-12-21 | F8 | The demo site is plain HTML, CSS and JavaScript, with no build step and nothing asked of other sites | Active |
| [D-249](#d-249) | 2026-12-21 | F8 | The look and the voice of the demo site: a notebook with hand notes, told in the third person | Active (amended by [D-256](#d-256)) |
| [D-250](#d-250) | 2026-12-21 | F8 | What each page of the demo site shows | Active |
| [D-251](#d-251) | 2026-12-21 | F8 | The site publishes copies of the official files, checked by their hash, and a closed list of files | Active |
| [D-252](#d-252) | 2026-12-21 | F8 | The tests of the site in a browser run in a workflow of their own | Active |
| [D-253](#d-253) | 2026-12-21 | F8 | The demo site is published on GitHub Pages by its own workflow, only after its browser tests | Active |
| [D-254](#d-254) | 2026-12-21 | F8 | The real path up to T0 runs on every pull request too, with the real file from the cache of Actions | Active (amends [D-176](#d-176)) |
| [D-255](#d-255) | 2026-12-21 | F8 | The site leads the visitor through four numbered steps, each page ending with a band to the next | Active |
| [D-256](#d-256) | 2026-12-21 | F8 | One band of the first page is in the author's voice and signed; the counts of decisions, errors and tests leave the site | Active (amends [D-249](#d-249)) |
| [D-257](#d-257) | 2026-12-21 | F8 | The loans where the system and the grade disagreed carry a gold ring, on the map and on the cards | Superseded in part by [D-258](#d-258) (blue, not gold) |
| [D-258](#d-258) | 2026-12-21 | F8 | Second review of the live site: a blue ring named "Disagreed" with its own filter, the band without signature, fewer small titles, no buttons in the hero | Active (amends [D-256](#d-256), [D-257](#d-257); amended by [D-259](#d-259)) |
| [D-259](#d-259) | 2026-12-21 | F8 | Review by first readers: the band of the author right after the opening, "the bar" becomes "the minimum return", Lending Club is explained where it first appears | Active (amends [D-256](#d-256), [D-258](#d-258)) |
| [D-260](#d-260) | 2026-12-22 | F8 | In a live session the API serves the demo site itself, and Try it yourself asks the running models | Active (extends [D-241](#d-241), [D-248](#d-248)) |
| [D-261](#d-261) | 2026-12-22 | F8 | The live demo site has a password of its own, apart from the one of MLflow, Prefect and Grafana | Active (amends [D-188](#d-188)) |
| [D-262](#d-262) | 2026-12-22 | F8 | The bot of Telegram is kept only in Parameter Store, written by hand once, and a session without it goes on | Active (completes [D-148](#d-148) in AWS) |
| [D-263](#d-263) | 2026-12-22 | F8 | The phone gets every warning and error of the session, and nothing older than its database | Active (amends [D-148](#d-148)) |
| [D-264](#d-264) | 2026-12-22 | F8 | The documents state facts and reasons, in an impersonal voice | Active (amends [D-033](#d-033)) |
| [D-265](#d-265) | 2026-12-22 | F8 | The gate of Trivy blocks only on findings that have a fixed version | Active (amends [D-135](#d-135), [D-240](#d-240)) |
| [D-266](#d-266) | 2026-12-22 | F8 | The README is a visual showcase; the commands and the summary of the project have their own documents | Active (amends [D-035](#d-035)) |
| [D-267](#d-267) | 2026-12-22 | F8 | The publisher repeats a call to the registry that fails for a reason that passes | Active |
| [D-268](#d-268) | 2026-12-29 | F8 | The message of the phone is a headline and one plain sentence, written by the code beside each alert | Active (amends [D-148](#d-148)) |
| [D-269](#d-269) | 2026-12-29 | F8 | The README shows real captures of a session in AWS, drawn from files of the repository | Active (extends [D-266](#d-266)) |
| [D-300](#d-300) | 2026-12-10 | F7b | The business value is measured on a ladder of four investors: random, grade, model, oracle | Active |
| [D-301](#d-301) | 2026-12-10 | F7b | The business value is given in dollars on 100,000 $ and as an annual return | Active |
| [D-302](#d-302) | 2026-12-10 | F7b | Every investor buys exactly K notes a month | Active |
| [D-303](#d-303) | 2026-12-10 | F7b | Loans are ranked by an expected return corrected for payments before default and prepayments | Active |
| [D-304](#d-304) | 2026-12-10 | F7b | The cap is filled with a threshold taken from the month before, loan by loan | Active |
| [D-305](#d-305) | 2026-12-10 | F7b | The result is measured once on the loans listed from 2015-02 to 2015-10 | Active |
| [D-306](#d-306) | 2026-12-10 | F7b | Bootstrap within months, months won, and one criterion to win fixed in advance | Active |
| [D-307](#d-307) | 2026-12-10 | F7b | The business value is shown in the README, in Grafana and in the F8 demo, from one source | Active |
| [D-308](#d-308) | 2026-12-10 | F7b | Phase F7b Business value: pre-registered design, then three pull requests before the golden photo | Active |
| [D-309](#d-309) | 2026-12-10 | F7b | The corrections of the score are two shares of the scheduled interest, by grade and term | Active |
| [D-310](#d-310) | 2026-12-10 | F7b | Shortfall of K: at most 5% for each investor, model and grade within 2%, a fallback fixed in advance | Partly superseded by [D-317](#d-317) (the aim of 1.1 x K) |
| [D-311](#d-311) | 2026-12-10 | F7b | A monthly table for the live view, and a single command for the final result, kept in the repository | Active (its MLflow run is not kept: [D-315](#d-315)) |
| [D-312](#d-312) | 2026-12-10 | F7b | The threshold of each month is computed by the monthly flow and stored | Active |
| [D-313](#d-313) | 2026-12-10 | F7b | The grade baseline of the investor by grade is fitted inside each buy rule | Active |
| [D-314](#d-314) | 2026-12-10 | F7b | Grafana shows only what the system knows at its date | Active |
| [D-315](#d-315) | 2026-12-10 | F7b | The single measurement runs in a GitHub workflow that reads the photo with the read-only role | Active |
| [D-316](#d-316) | 2026-12-12 | F7b | The photo is checked against the fingerprint of the rehearsal's decisions before the single measurement | Active |
| [D-317](#d-317) | 2026-12-13 | F7b | The threshold aims at 1.4 x K, and buying still stops at K | Active |
| [D-318](#d-318) | 2026-12-13 | F7b | The measurement recomputes the thresholds of the three investors from the scores the photo keeps, without building it again | Active |
| [D-319](#d-319) | 2026-12-13 | F7b | The system aims at 1.4 x K from 2018-12; the photo keeps its history at K | Active |
| [D-320](#d-320) | 2026-12-14 | F7b | The README shows the model against the grade only; the random investor and the oracle stay as reference in the documents | Active |

## Decisions

[D-001](#d-001) to [D-018](#d-018) were recorded in F0 as a table. Their text is unchanged; they predate the card format, so they have no separate Context and Consequences fields.

<a id="d-001"></a>
### D-001 The user is an investor deciding at listing time

Date: 2026-11-20 · Step: 0.1 · Status: Active

- **Decision**: The user is an **investor who decides whether to buy each loan when it is listed**
- **Alternatives considered**: Lender deciding whether to approve the application; portfolio valuation (expected loss of the book)
- **Why**: `grade` and the interest rate are set by Lending Club and are visible to an investor at listing, so the features fit this decision. As a lender we would be using the lender's own score to decide, and rejected applications are not in the data

<a id="d-002"></a>
### D-002 Production serves PD, LGD and expected loss

Date: 2026-11-20 · Step: 0.1 · Status: Active

- **Decision**: Production includes **PD, LGD and Expected Loss**; the API returns all three
- **Alternatives considered**: PD only, LGD and EL later as a batch extension
- **Why**: The investor needs to know how much would be lost, not only whether the loan defaults: a high-PD loan at a high rate can still be worth buying. PD only was proposed to limit scope and withdrawn

<a id="d-003"></a>
### D-003 Lifetime default target; 12-month default rate as early warning

Date: 2026-11-20 · Step: 0.1 · Status: Active

- **Decision**: PD target = **default at any point in the loan's life**; the **default rate within 12 months** is used as an early-warning metric in monitoring
- **Alternatives considered**: 12-month default (Basel horizon) as the target
- **Why**: The Basel 12-month horizon serves a bank's annual capital. A buy-and-hold investor loses whatever defaults over the whole life (IFRS 9 uses lifetime loss once risk has increased). Lifetime labels arrive 3 to 5 years late, so a 12-month signal is needed to monitor in time. The 12-month target was the first choice, and it was corrected once [D-001](#d-001) fixed the investor's point of view. The early-warning metric depends on the data having a default date (checked in step 0.2)

<a id="d-004"></a>
### D-004 PD baseline: logistic regression on `grade`

Date: 2026-11-20 · Step: 0.1 · Status: Active

- **Decision**: PD baseline = **logistic regression on `grade` only**
- **Alternatives considered**: Constant default rate; the research-phase model
- **Why**: Answers whether the model knows more than the grade the investor already sees for free. Known risk: the gain may be small because `grade` dominates the PD

<a id="d-005"></a>
### D-005 LGD baseline: mean LGD by grade

Date: 2026-11-20 · Step: 0.1 · Status: Active

- **Decision**: LGD baseline = **mean LGD of the defaulted training loans of each grade**; the global mean is reported as a reference
- **Alternatives considered**: Global mean LGD (constant)
- **Why**: Same question as [D-004](#d-004), so the whole baseline EL is "what an investor can compute from the grade alone". The constant is kept as a reference to show how much the grade adds on its own

<a id="d-006"></a>
### D-006 Model metrics: ranking and calibration

Date: 2026-11-20 · Step: 0.1 · Status: Active

- **Decision**: Model metrics: PD by **AUC (and Gini), PR-AUC, Brier score and calibration by segment**; LGD by **RMSE, MAE and mean predicted vs observed by segment**; EL by **EL / realised loss**
- **Alternatives considered**: AUC only for the PD; recall as the PD metric
- **Why**: EL multiplies the PD, so the PD must be a real probability, not only a good ranking. Calibration is studied further when it is built. Gini and PR-AUC are added: Gini is how credit teams report AUC, and PR-AUC measures performance on the minority class. Recall was considered (defaulters slipping through) and rejected as the model metric: it needs a threshold, and the model outputs a probability; recall alone is maximised by buying nothing; the asymmetric cost of the two errors is measured in money by the business metric ([D-007](#d-007)). Recall, precision and the confusion matrix are reported in F3 at the buy-rule threshold

<a id="d-007"></a>
### D-007 Business metric: realised return at equal budget

Date: 2026-11-20 · Step: 0.1 · Status: Active

- **Decision**: Business metric: with the **same budget**, realised default rate, realised loss and **realised net return** of the portfolio bought by the model vs the one bought by the baseline
- **Alternatives considered**: Default rate and loss only
- **Why**: Net return is what an investor ultimately cares about. Step 0.2 confirms the data supports it

<a id="d-008"></a>
### D-008 Single prediction path: the API

Date: 2026-11-20 · Step: 0.1 · Status: Active

- **Decision**: **Single prediction path: the API** (single loan and batch endpoint), with every prediction stored. In the simulation, a replayer sends each month's loans to the API. A monthly job only monitors and decides retraining. The held portfolio is re-scored only when the champion model changes
- **Alternatives considered**: API for single loans plus a monthly batch that scores every loan of the month
- **Why**: scoring the same loans twice is redundant. The investor decides at listing time, so one path is realistic, removes the risk of two implementations disagreeing and load-tests the API. Cost: a batch endpoint so the replay does not take hours
- **Update 2026-11-26 ([D-142](#d-142))**: a second exception, besides rescoring the held portfolio: the monitoring reference of each pair of champions is scored by the flow with the same function as the API, and only its bins are stored. It is never used to decide, and nothing is written to `serving.predictions`.

<a id="d-009"></a>
### D-009 Constraints: explainability, latency, cost, fairness, no future data

Date: 2026-11-20 · Step: 0.1 · Status: Active

- **Decision**: Constraints: explanation of every prediction (SHAP), API p95 below 200 ms, close to zero cost until AWS, review of `addr_state` and zip code as possible proxies for protected attributes, no information from the future
- **Alternatives considered**: None recorded
- **Why**: Credit scoring is high-risk under the EU AI Act; a slow score is useless at listing; personal project; indirect discrimination is illegal in credit

<a id="d-010"></a>
### D-010 Buy rule decided in F3

Date: 2026-11-20 · Step: 0.1 · Status: Active

- **Decision**: The exact **buy rule** is decided in F3
- **Alternatives considered**: Fix it now
- **Why**: It needs trained models and the noise of their metrics to set a threshold that makes sense. What is fixed now is how the rule is judged ([D-007](#d-007))

<a id="d-011"></a>
### D-011 Decision log created in F0

Date: 2026-11-20 · Step: 1.4 (advanced) · Status: Active

- **Decision**: This decision log is created in the F0 pull request, ahead of step 1.4
- **Alternatives considered**: Create it in F1 as the playbook orders
- **Why**: So that the decisions of F0 are recorded from day one. Step 1.4 does not depend on anything pending, which is the playbook's condition for advancing a step

<a id="d-012"></a>
### D-012 Data source: full Lending Club file pinned by SHA-256

Date: 2026-11-21 · Step: 0.2 · Status: Active

- **Decision**: Data source: Kaggle `wordsforthewise/lending-club`, file `accepted_2007_to_2018Q4.csv.gz` (2,260,668 loans, 2007 to 2018), pinned by SHA-256; column meanings from Lending Club's official dictionary (Kaggle `jonchan2003/lending-club-data-dictionary`)
- **Alternatives considered**: The cleaned research-phase dataset (`lending-club-loan-data-cleared`)
- **Why**: The cleaned dataset has no last payment date, so neither the label delay nor the 12-month early-warning metric ([D-003](#d-003)) could be built. The full file has every column, including the payment fields needed for LGD and net return ([D-007](#d-007)). Audit: `docs/data_audit.md`

<a id="d-013"></a>
### D-013 PD label mapping; old-policy loans removed

Date: 2026-11-21 · Step: 0.2 · Status: Active

- **Decision**: PD label: Fully Paid = 0; Charged Off and Default (121+ days late, 40 loans) = 1; Current, In Grace Period and Late = no label (still running). The 2,749 "does not meet the credit policy" loans (2007 to 2010) are **removed**
- **Alternatives considered**: Keep them with a flag
- **Why**: they were approved under an older, looser policy, so they would muddy the data, and a user of the API expects scores under the current policy. Cost: if the first training is in 2014-01, it loses 2,230 of its 14,308 matured loans (bad rate 27% vs 14% for the rest), which is taken into account in decision 9.5

<a id="d-014"></a>
### D-014 Only fields proven visible at listing can be features

Date: 2026-11-21 · Step: 0.2 · Status: Active

- **Decision**: A column can be a feature only if it is **proven** visible to the investor at listing, i.e. it appears in Lending Club's Browse Notes dictionary (`reports/data_audit/browse_notes_fields.md`). Dropped: the 32 post-issue columns, `funded_amnt_inv`, identifiers, `policy_code` and `mths_since_recent_bc_dlq` (likely available, not provable). `issue_d` only orders and splits in time; payments and recoveries only build targets
- **Alternatives considered**: Keep `mths_since_recent_bc_dlq` as probably available
- **Why**: if it cannot be proven it stays out completely. A leak makes validation look good and production fail. Free text (`emp_title`) is discussed separately

<a id="d-015"></a>
### D-015 Free text not used in v1

Date: 2026-11-21 · Step: 0.2 · Status: Active

- **Decision**: Free text columns (`emp_title`, `desc`, `title`) are **not used in v1**. A grouped `emp_title` (occupation or sector) may be tested later as a challenger in F3: it enters only if it beats the champion by more than the metric noise and passes a bias review
- **Alternatives considered**: Group `emp_title` and use it in v1
- **Why**: Income is already covered by `annual_inc`, `verification_status`, `dti`, `installment` and the joint fields. `emp_title` has 411,811 distinct values after lowercasing; the top 1,000 cover only 48% of loans, so grouping is a sub-project with its own error. Job title is a strong proxy for sex. `desc` stops in 2014

<a id="d-016"></a>
### D-016 Late-starting fields enter at a retraining

Date: 2026-11-21 · Step: 0.2 · Status: Active

- **Decision**: A model uses only columns filled throughout its training window. A column reported only from a given date (bureau fields 2012 and late 2015, second applicant 2017) enters at a retraining, logged as a "new data field" event. When exactly it enters is decided when the retraining policy is designed (proposal to discuss: a challenger trained on the shorter window that includes the new field, promoted only if it beats the champion by more than the metric noise)
- **Alternatives considered**: Use the columns from day one, with missing as a value
- **Why**: Missingness before the start date encodes the vintage, not the borrower (2007 to 2008 loans defaulted 21% to 26% and all lack `tot_cur_bal`). In production the field is never missing, so the learned rule would be useless. Fields legitimately empty (second applicant on individual loans) are handled with a joint-application flag

<a id="d-017"></a>
### D-017 LGD trained on charge-offs at least 12 months old

Date: 2026-11-21 · Step: 0.2 · Status: Active

- **Decision**: LGD is trained only on loans charged off **at least 12 months before** the training date
- **Alternatives considered**: Use every charged-off loan; wait 24 or 36 months
- **Why**: Recoveries arrive over time and the data has only the 2019 total, with no dates. Net recovery (share of funded amount): 2.7% at 0 to 5 months after charge-off, 6.0% at 6 to 11, 7.1% at 12 to 23, about 8.5% at 36 to 59. At 12 months most of it has arrived; waiting longer delays LGD labels by years for 1 to 2 points. Older charge-offs are also from another collection era, which a single snapshot cannot separate. Known limitation: amounts are as of 2019, a small unavoidable look-ahead in the simulation

<a id="d-018"></a>
### D-018 `addr_state` and zip code are not features

Date: 2026-11-21 · Step: 0.2 · Status: Active

- **Decision**: `addr_state` and `zip_code` are **not model features**. `addr_state` is kept only to monitor fairness: at each evaluation, performance and buy rates are compared across states to detect another feature acting as a proxy
- **Alternatives considered**: Keep the state and drop the zip code; keep both
- **Why**: Both are proxies for race (redlining), illegal in credit even if race is never seen; credit scoring is high-risk under the EU AI Act. Gain over `sub_grade` on an out-of-time test (train 2012 to 2014, test 2015): state +0.0021 AUC (95% CI +0.0016 to +0.0028), below the research-phase noise of 0.003; zip prefix -0.0003

<a id="d-019"></a>
### D-019 Dependency manager: uv

Date: 2026-11-22 · Step: 1.1 · Status: Active

- **Context**: The project needs every library pinned to an exact version and hash, so that any machine (cloud machine, CI, Docker, a laptop) installs the same environment.
- **Decision**: **uv**: dependencies declared in `pyproject.toml`, resolved into `uv.lock` (exact versions and hashes for Linux, Windows and macOS). One command, `uv sync`, prepares a clean clone.
- **Alternatives considered**: pip + `requirements.txt`; pip-tools; poetry; conda
- **Why**: One tool that also installs the right Python version, creates the environment and writes the lock. 10 to 100 times faster than pip or poetry, which matters because every new machine, CI run and Docker build starts from scratch. Its lock file is universal across operating systems.
- **Consequences**: `uv.lock` is committed and CI checks it is in sync with `pyproject.toml` (`uv lock --check`). Every command runs with `--frozen`, so nothing is re-resolved silently.

<a id="d-020"></a>
### D-020 Python 3.12

Date: 2026-11-22 · Step: 1.1 · Status: Active

- **Context**: Libraries with compiled parts (numba under SHAP, MLflow, Evidently, the orchestrator) can lag months behind a new Python release. The F0 audit ran on 3.12.
- **Decision**: **Python 3.12**, fixed in three places that must agree: `.python-version`, `requires-python = ">=3.12,<3.13"` and the Docker base image `python:3.12-slim`.
- **Alternatives considered**: 3.13 (supported until 2029, slightly faster); 3.14 (most recent, real risk of lagging libraries)
- **Why**: The project lasts months, and 3.12 is supported until October 2028. The costliest risk is an incompatibility in the middle of F3 or F6. It keeps continuity with the audit.
- **Consequences**: Upgrading later is one PR that changes the three places; the CI, and from F3 the model tests, show whether anything broke.

<a id="d-021"></a>
### D-021 `src/` layout, package `credit_risk`, notebooks never hold production code

Date: 2026-11-22 · Step: 1.1 · Status: Active

- **Context**: The structure is the map of the project. With a flat layout, tests import the package folder directly from the repository, so they can pass while the installed package (the one that goes into Docker) is broken.
- **Decision**: `src/credit_risk/` as an installable package; `tests/unit/` and `tests/integration/`; `config/`, `docs/`, `notebooks/`, `reports/`, `data/` (git-ignored). Sub-packages (`data/`, `features/`, `models/`, `api/`, `monitoring/`) are created when a phase uses them, never empty. Notebooks import from `credit_risk`, never the other way round; useful notebook code moves to `src/` with tests.
- **Alternatives considered**: Flat layout (`credit_risk/` at the root)
- **Why**: With `src/`, Python finds the package only if it is installed, so packaging errors (for example a data file not shipped) fail in tests, not in production. Notebooks are not tested, have hidden state, cannot be imported and duplicate logic (training-serving skew, same argument as [D-008](#d-008)).
- **Consequences**: Development uses an editable install (a link to `src/`). To prove the real, non-editable package is complete, the Docker image has a `test` stage that runs the unit tests against the installed package with `src/` deleted ([D-026](#d-026)). Running notebooks top to bottom in CI as well is decided in F2, when data download exists.

<a id="d-022"></a>
### D-022 Code quality: ruff + mypy

Date: 2026-11-22 · Step: 1.1 · Status: Active

- **Context**: Some errors can be found without running the code. ruff reads each file on its own (patterns); a type checker follows values across the whole project.
- **Decision**: **ruff** for lint and formatting; **mypy** in strict mode on `src/`, more permissive on `tests/` (annotations not required) and not run on notebooks.
- **Alternatives considered**: black + flake8 + isort; ruff only; ruff + pyright; ty (new, too young to guard the CI)
- **Why**: ruff replaces three slower tools and is the current standard. mypy is the reference type checker in data projects and has a pydantic plugin (used by the settings and the API). A function that can return `None` reaching `expected_loss` is caught before running.
- **Consequences**: Every function in `src/` is annotated. Libraries with incomplete types get one-off exceptions, each with its reason. Types prove shape, not values: tests and runtime validation (F2, F5) still needed.

<a id="d-023"></a>
### D-023 pre-commit hooks

Date: 2026-11-22 · Step: 1.1 · Status: Active

- **Context**: Checks that depend on remembering to run them are skipped sooner or later; a secret pushed to GitHub stays in the history even if deleted.
- **Decision**: pre-commit runs on every commit: ruff check, ruff format, mypy, **gitleaks** (secrets), check-yaml, check-toml, files over 1 MB, end-of-file and trailing whitespace, no commit to `main`, and **nbstripout** except on notebooks that report results (explicit list: today only `00_data_audit.ipynb`). ruff and mypy run from the project environment, so their versions come from `uv.lock`. External hooks are pinned by commit hash (`pre-commit autoupdate --freeze`), the same rule as [D-030](#d-030).
- **Alternatives considered**: detect-secrets instead of gitleaks (needs a baseline file to maintain); no nbstripout; nbstripout on every notebook
- **Why**: Catch problems before the commit exists. Report notebooks keep their tables and charts visible on GitHub; work notebooks are stripped so PRs show only code.
- **Consequences**: pre-commit is the first barrier, not the only one: a hook can be skipped (`--no-verify`). CI runs the same checks and cannot be skipped ([D-028](#d-028)). Dependabot does not update pre-commit hooks: they are refreshed with `pre-commit autoupdate --freeze` in a PR.

<a id="d-024"></a>
### D-024 Audit notebook dependencies move into a uv group with the exact F0 versions

Date: 2026-11-22 · Step: 1.1 · Status: Active

- **Context**: F0 pinned the audit environment in `notebooks/requirements-audit.txt` before the dependency manager was chosen.
- **Decision**: Group `notebooks` in `pyproject.toml` with the **exact** F0 versions; the txt file is deleted. Groups: main dependencies (go into the image), `dev` (tools), `notebooks` (exploration). The image installs only the main ones.
- **Alternatives considered**: Keep the txt as a separate frozen environment; group with version ranges
- **Why**: One versioning system. uv resolves all groups together, so a future conflict forces an upgrade: the audit is then re-run and its numbers compared, which turns every upgrade into a reproducibility test.
- **Consequences**: Done once in this PR: re-run twice with the uv environment, every number identical to F0 ([E-010](errors.md#e-010)). A smaller image without Jupyter or matplotlib.

<a id="d-025"></a>
### D-025 Docker base image: `python:3.12-slim`, two stages, pinned by digest, non-root

Date: 2026-11-22 · Step: 1.2 · Status: Active

- **Context**: The base image decides size, available binaries and attack surface.
- **Decision**: `python:3.12.16-slim-trixie` pinned by version **and digest**. Two stages: `builder` installs the locked dependencies with uv; `runtime` copies only the environment. The container runs as an unprivileged user (uid 10001). uv comes from the `astral/uv` image, also pinned by digest.
- **Alternatives considered**: `python:3.12` full (about 1 GB); `alpine` (musl: no wheels for numpy, scipy, lightgbm, everything compiles); distroless (no shell, hard to debug)
- **Why**: slim has what scientific wheels need and little else. A digest identifies an exact image: the image that passed CI is the one that runs in AWS, byte for byte. A non-root user limits what an attacker can do after exploiting a bug.
- **Consequences**: Base images need updating for security patches: Dependabot proposes new digests weekly ([D-029](#d-029)). Measured size 211 MB.

<a id="d-026"></a>
### D-026 Minimal image now, plus a test stage

Date: 2026-11-22 · Step: 1.2 · Status: Active

- **Context**: The playbook asks for a Dockerfile in step 1.2, but there is nothing to run until F3 (training) and F5 (API).
- **Decision**: The image holds the installed package and its default command prints the version. A `test` stage (never shipped) installs the dev tools, deletes `src/` and runs the unit tests against the installed package.
- **Alternatives considered**: Wait until F3
- **Why**: The full chain (code, package, image, tests, CI) works from day one; each phase then only adds pieces. Packaging errors appear in the PR that causes them, not all at once in F3.
- **Consequences**: Training and API will likely be separate final stages of the same Dockerfile, sharing base and common layers; decided in F3 and F5 with sizes in hand.

<a id="d-027"></a>
### D-027 docker compose holds only Postgres 18 for now

Date: 2026-11-22 · Step: 1.2 · Status: Active

- **Context**: Postgres will store the loans arriving in the simulation, every API prediction ([D-008](#d-008), also an EU AI Act record-keeping duty for high-risk systems), labels and monitoring metrics.
- **Decision**: Only **Postgres 18.7** in compose, with a named volume, a healthcheck and credentials from `.env`. MLflow enters in F3, the API in F5, Grafana in F6, each with its tests. The port is bound to localhost only. Driver: **psycopg 3** (whether to add SQLAlchemy is decided in F2).
- **Alternatives considered**: Every service from day one, even if empty
- **Why**: Every service in the repository has a use and a test, same logic as no empty folders ([D-021](#d-021)). Postgres 18 is the newest major version offered by AWS RDS (since November 2025), so development and production match.
- **Consequences**: The Postgres 18 image stores data in `/var/lib/postgresql/18/docker`, so the volume is mounted on `/var/lib/postgresql` ([E-009](errors.md#e-009)). Test B3 fails if the major version changes; Dependabot is told not to propose major Postgres updates.

<a id="d-028"></a>
### D-028 CI: four parallel jobs on every PR and push to main

Date: 2026-11-22 · Step: 1.3 · Status: Active

- **Context**: Nothing should reach `main` without passing the checks, and a slow CI gets skipped.
- **Decision**: GitHub Actions workflow `ci.yml`, four jobs in parallel: **quality** (ruff, format, mypy, `uv lock --check`); **tests** (unit tests with branch coverage); **secrets** (gitleaks over the full history); **integration** (build the image, unit tests inside it, start Postgres, tests B3 to B5, destructive B4 last). Runs on every PR and every push to `main`.
- **Alternatives considered**: Jobs in sequence; running notebooks on every PR
- **Why**: Parallel jobs take as long as the slowest one and show every failure at once. `main` is checked again after merging because two PRs that pass separately can break together. Target under 5 minutes, with uv and Docker layer caches.
- **Consequences**: Notebook execution needs the 1.6 GB data and is decided in F2 (probably a small sample per PR, the full data in a scheduled run). Changes to workflows, pre-commit or test configuration are flagged in every PR description, since a PR can weaken its own CI.

<a id="d-029"></a>
### D-029 Scheduled security scans and Dependabot

Date: 2026-11-22 · Step: 1.3 · Status: Active

- **Context**: Vulnerabilities are published without any change in our code.
- **Decision** (the grouping of Dependabot was tried in [D-212](#d-212) and kept in [D-213](#d-213)): Workflow `security.yml`: **pip-audit** over every locked dependency (all groups) every Monday and on every PR that changes `uv.lock`; **Trivy** over the image every Monday, failing on HIGH or CRITICAL. Trivy exceptions live in `.trivyignore.yaml`, each with a reason and an expiry date. **Dependabot** weekly for uv, Docker, docker compose and GitHub Actions; minor and patch updates grouped per ecosystem, majors one by one.
- **Alternatives considered**: No Dependabot (manual updates); Renovate; Grype or Docker Scout instead of Trivy
- **Why**: Scheduled scans catch new vulnerabilities in unchanged code. Dependabot only proposes; the CI tests whether our system still works with the new version, so a green PR is worth as much as the tests behind it.
- **Consequences**: Dependabot PRs are reviewed and merged by hand. A finding with no fix gets an exception that expires, so it is reviewed again instead of ignored forever. First scan: 13 HIGH findings in Debian base packages, 12 without a fix, 1 fixed in Debian but not yet in the official image ([D-038](#d-038)).

<a id="d-030"></a>
### D-030 Actions pinned by commit hash; workflows read-only

Date: 2026-11-22 · Step: 1.3 · Status: Active

- **Context**: A workflow runs third-party actions with access to the code and the CI secrets. A tag like `v6` can be moved; in March 2025 the tags of `tj-actions/changed-files` were moved to code that dumped CI secrets into logs.
- **Decision**: Every action pinned by commit hash with its version in a comment; Docker images used by CI pinned by digest. Every workflow declares `permissions: contents: read`.
- **Alternatives considered**: Pin by tag
- **Why**: A commit hash cannot be moved. Same rule as the lock hashes ([D-019](#d-019)) and image digests ([D-025](#d-025)): everything that comes from outside is pinned by its fingerprint. Least privilege limits the damage of a compromised action.
- **Consequences**: Dependabot updates the hashes. Files are slightly harder to read, hence the version comment.

<a id="d-031"></a>
### D-031 Coverage measured with branches; minimum set in F2

Date: 2026-11-22 · Step: 1.3 · Status: Active

- **Context**: Coverage shows untested code but does not prove tests check anything (Goodhart's law).
- **Decision**: Branch coverage is measured and shown in every CI run, with **no minimum until F2**. Proposal for F2: a high minimum on `src/` (around 85 to 90% with branches) and no PR may lower coverage.
- **Alternatives considered**: A 90% minimum now; never a minimum
- **Why**: With two small files any threshold is trivial or arbitrary. Approving every test before it is written is the real defence against tests that execute lines without checking results.
- **Consequences**: The threshold is decided in F2 on real code.

<a id="d-032"></a>
### D-032 Branch protection of `main`, no bypass, no required approval

Date: 2026-11-22 · Step: 1.3 · Status: Active

- **Context**: Without rules nothing stops a merge with red CI or a direct push to `main`.
- **Decision**: A GitHub ruleset on `main`: PR required; the four CI jobs required; branch up to date with `main`; conversations resolved; no force push or deletion; **no bypass, not even for the administrator**. Set up once the CI has run (GitHub only lists checks that have run).
- **Alternatives considered**: Allow the administrator to bypass
- **Why**: A rule with an exception for the administrator ends up used in a hurry.
- **Consequences**: **Adaptation for a one-person project**: "require one approval" is not enabled. PRs are opened with the account of the owner and GitHub does not let an author approve their own PR, so it would block every merge. The merge is the review. In a team at least one approval would be required.

<a id="d-033"></a>
### D-033 Decision log format: index plus one card per decision

Date: 2026-11-22 · Step: 1.4 · Status: Active

- **Context**: The log was a six-column table with cells of over 100 words, unreadable on a phone and growing towards 60 to 80 decisions.
- **Decision**: One file: a short index table (ID, date, step, decision in one line, status), then one card per decision with Context, Decision, Alternatives, Why, Consequences and Status. A decision is never deleted or rewritten: a new one supersedes it and the old one is marked.
- **Alternatives considered**: Keep the table; classic ADR, one file per decision in `docs/adr/`
- **Why**: Readable on any screen, one file to search, direct links to each card. The history of changes of mind stays visible.
- **Consequences**: [D-001](#d-001) to [D-018](#d-018) were converted with their text unchanged; they were recorded before the card format, so they have no separate Context and Consequences.

<a id="d-034"></a>
### D-034 Error log format; F0 errors moved into it

Date: 2026-11-22 · Step: 1.4 · Status: Active

- **Context**: Errors were recorded inside the audit document; a log of errors is needed for the whole project.
- **Decision**: `docs/errors.md`: index plus one card per error with Symptom, Cause, Fix and **Prevention**, which whenever possible is an automatic test or check, not "be careful". The seven audit errors move there as [E-001](errors.md#e-001) to [E-007](errors.md#e-007), with their prevention added.
- **Alternatives considered**: Same format, keep the F0 errors in `data_audit.md`
- **Why**: One place for every error. Blameless postmortem idea: what was missing in the system for this to happen.
- **Consequences**: `data_audit.md` section 8 now links to the log.

<a id="d-035"></a>
### D-035 README as showcase, `docs/technical.md` as manual

Date: 2026-11-22 · Step: 1.4 · Status: Active (amended by [D-266](#d-266))

- **Context**: A reader of the README (recruiter, interviewer) gives it 1 to 3 minutes; a technical reviewer needs every detail.
- **Decision**: README in nine parts: what it is (with live CI badge), authorship, problem, architecture, results, key decisions grouped by theme (framing, no leakage, fairness, architecture, engineering, modelling), how to run it, status by phase, repository map. `docs/technical.md`: tracking sheet plus one section per playbook step.
- **Alternatives considered**: One long README; a minimal README
- **Why**: Each document serves its reader. Key decisions are grouped by theme so that 30 seconds cover business, data, ethics, architecture, engineering and model (design, tests and CI weigh most at this stage, modelling later).
- **Consequences**: Every PR updates `technical.md` and the tracking sheet; the README only when something visible changes. The "how to run" commands are the ones checked on a clean clone.

<a id="d-036"></a>
### D-036 Repository documents in English

Date: 2026-11-22 · Step: 1.4 · Status: Active

- **Decision**: Everything in the repository is written in English.
- **Alternatives considered**: Spanish
- **Why**: The readers of the repository (interviewers, international teams) read English. Same as F0.

<a id="d-037"></a>
### D-037 Work branch named by the system

Date: 2026-11-22 · Step: 1.1 · Status: Active

- **Context**: `forma_de_trabajo.md` names branches `fase-N/description`.
- **Decision**: F1 is developed on `claude/project-thread-akqyz1`, the branch assigned by the working environment, as in F0.
- **Alternatives considered**: `fase-1/cimientos`
- **Why**: The cloud environment only allows pushing to the branch it assigns to the thread.
- **Consequences**: The branch name does not appear in `main`; the PR title says the phase.

<a id="d-038"></a>
### D-038 Base image patch not yet published upstream: wait for the official image

Date: 2026-11-22 · Step: 1.3 · Status: Active

- **Context**: the first Trivy scan found CVE-2026-85091 (zlib, HIGH) fixed in Debian 13 but not yet in the official `python:3.12-slim` image.
- **Decision**: wait for the official image to be rebuilt. The finding is listed in `.trivyignore.yaml` with a 14-day expiry (2026-12-06); Dependabot proposes the new digest when it exists. If it is still unfixed at expiry, the weekly scan fails and this is reconsidered.
- **Alternatives considered**: upgrade the affected packages in the Dockerfile (`apt-get install --only-upgrade`), which patches immediately but makes the build depend on the state of the Debian mirrors on the day it runs, so two builds of the same commit can differ.
- **Why**: keeps the build reproducible ([D-025](#d-025)), and nothing is deployed until F7, so the exposure is nil.
- **Consequences**: if this happened with the API in production, the balance would change and the package would be patched in the Dockerfile at once.

<a id="d-039"></a>
### D-039 Simulated arrival: listings and outcomes as two separate streams

Date: 2026-11-23 · Step: 2.1 · Status: Active

- **Context**: the source is a single 2019 snapshot in which every row already holds its final outcome. The system must behave as if it lived at a simulated date T and knew only what was known at T.
- **Decision**: each loan produces two facts at two dates. Ingesting a period loads (1) the **listings** published in that month, with only the columns visible at listing, and (2) the **outcomes** of loans resolved in that month (resolution month as estimated in the audit, section 4.2), into separate tables. At date T the database holds exactly what was known at T. Loans still running at the snapshot never produce an outcome. The original file is kept untouched with its SHA-256.
- **Alternatives considered**: one table with the full row (151 columns) loaded by issue month, and every query filtering "resolved before T".
- **Why**: with separate streams, future information is not in the database, so leakage is impossible by construction instead of depending on every query being written correctly. It also mirrors how the data arrives in reality.
- **Consequences**: two tables and two loads per period; the split of columns between the streams follows [D-014](#d-014). Recovery amounts are as of 2019 (limitation already accepted in [D-017](#d-017)).

<a id="d-040"></a>
### D-040 Training labels: matured cohorts only

Date: 2026-11-23 · Step: 2.3 (audit decision 9.4, decided before 9.5 because the window depends on it) · Status: Active

- **Context**: at a simulated date T, loans listed recently are only partly resolved, and the ones already resolved are mostly early defaults (censoring bias).
- **Decision**: a PD training set at date T uses only **matured cohorts**: loans listed at least `term + 5` months before T (41 months for 36-month loans, 65 for 60-month loans), whose outcome is fully known. The 5 months cover the charge-off lag (audit, section 4.2). A survival model, which would also use running loans as partial information, is noted as a possible challenger in F3.
- **Alternatives considered**: every loan resolved by T ("known by T"); a survival model from the start.
- **Why**: "known by T" shows a bad rate of 17% to 18% against 11% to 13% for complete cohorts (audit, section 6.2). The PD feeds expected loss ([D-002](#d-002)), so a systematically inflated PD would distort EL and the buy decision. A survival model is more correct in theory but harder to calibrate and explain, and does not match the logistic baseline ([D-004](#d-004)).
- **Consequences**: training data is older and smaller (the model reacts slower to market changes, which F6 monitoring must catch). Updates `problem.md` section 7. The LGD rule stays [D-017](#d-017).

<a id="d-041"></a>
### D-041 Simulation window: first training 2014-01, replay 2014-01 to 2018-12

Date: 2026-11-23 · Step: 2.1 (audit decision 9.5) · Status: Active

- **Context**: an earlier first training gives a weaker first model but a longer life of the system; a later one gives a better first model but little to replay and nothing measurable at the end.
- **Decision**: first training at **T0 = 2014-01**; monthly replay from 2014-01 to 2018-12. Loans listed before T0 are loaded as history before the replay starts.
- **Alternatives considered**: T0 = 2015-01 (23,358 matured loans, final business metric only for 2015); T0 = 2016-01 (53,682 matured loans, no purchase with a final outcome).
- **Why**: 2.03 million loans replayed and five years of monitoring and retraining. The business metric ([D-007](#d-007)) is final for 36-month loans listed in 2014 and 2015 (outcomes in the 2019 snapshot). The first model has 12,078 matured loans with 1,457 defaults (checked on the raw file on 2026-11-23), enough for a logistic regression with about 70 parameters (10 to 20 defaults per parameter).
- **Consequences**: the first model learns from 36-month loans listed 2007-06 to 2010-08 (post-crisis), so it is weak and the system must visibly improve through retraining and new fields ([D-016](#d-016)). Bureau fields reported from 2012 cannot enter the first model.

<a id="d-042"></a>
### D-042 Validation split: out-of-time, last 6 listing months

Date: 2026-11-23 · Step: 2.3 (audit decision 9.6) · Status: Superseded by [D-069](#d-069) (the window is now taken per term)

- **Context**: the validation set is where everything the model does not learn by itself is chosen (hyperparameters, early stopping, candidate comparison, calibration, buy threshold, metric noise). The test is the forward replay ([D-041](#d-041)), which does not exist yet at training time.
- **Decision**: at every training, the **last 6 listing months** of the matured cohorts ([D-040](#d-040)) are the validation set; the earlier months are the training set. First model: train 7,745 loans (2007-06 to 2010-02), validation 4,333 loans with 432 defaults (2010-03 to 2010-08). Metric noise is measured by bootstrap on the validation set.
- **Alternatives considered**: random 20% split; rolling-origin validation (several time windows averaged).
- **Why**: it mimics production (learn from the past, predict an unseen future). A random split mixes vintages while the bad rate falls from 18% (2007) to 10% (2010), so it would be optimistic and hide drift. Rolling-origin is more robust with little data, but its first windows have very few defaults (292 in 2007 and 2008) and later retrainings have hundreds of thousands of loans, so it does not pay for its complexity.
- **Consequences**: nothing that learns or chooses anything (model, calibrator, threshold) may touch the test. Deferred to F3 with the calibration design: whether to refit on the full matured set after selection (the calibrator fitted on validation would no longer match the refitted model) and whether to split validation into a selection part and a calibration part once data is large.

<a id="d-043"></a>
### D-043 A separate simulator is the only code that reads the 2019 file

Date: 2026-11-23 · Step: 2.1 · Status: Active

- **Context**: [D-039](#d-039) keeps the future out of the database; it still has to be decided where the cut between "known" and "not yet known" is made.
- **Decision**: a separate module, the **simulator**, plays the role of Lending Club. It is the only code that opens the 2019 file. For each month it writes two deliveries, `listings` and `outcomes`, into a landing folder, as an external provider would. The system (ingestion, validation, features, model) only reads deliveries of months that have already "arrived" and never opens the full file. A test checks that system code does not import the simulator or read the file's path.
- **Alternatives considered**: ingestion opens the full file on every run and filters the month.
- **Why**: it separates the simulated world, which would not exist in production, from the system, which would. The system cannot filter the future wrongly because it never receives it. If a real source replaced the file, only the simulator would be thrown away; ingestion would not change.
- **Consequences**: one more module and disk space for the deliveries. Deliveries keep the text exactly as in the file.

<a id="d-044"></a>
### D-044 Two table layers: raw (text as delivered) and clean (typed)

Date: 2026-11-23 · Step: 2.1 · Status: Active

- **Context**: deliveries arrive as text with formats and codes that are not usable as they are (`" 36 months"`, `"10+ years"`, `dti = 999`). The playbook requires the raw data to be stored as it is.
- **Decision**: each stream (`listings`, `outcomes`) has a **raw** table with the exact text of the delivery plus load metadata (period, delivery file, its hash, load time), never modified after loading, and a **clean** table with correct types and coded values fixed. Validation (step 2.2) runs between the two: if a critical rule fails, nothing reaches the clean layer. Cleaning only puts the data in the form it should have arrived in; feature engineering (step 2.4) starts from the clean layer. The unit of load is the month, because `issue_d` has monthly precision.
- **Alternatives considered**: clean layer only (convert at load, discard the text); raw layer only (convert in Python on every read).
- **Why**: if a cleaning rule turns out to be wrong, the rule is fixed and the clean layer is rebuilt from raw without reloading anything, and "what exactly arrived?" can always be answered. Standard pattern (often called bronze and silver).
- **Consequences**: about twice the storage. The API must clean each incoming listing with the same code as the clean layer, which constrains where cleaning is written (next decision).

<a id="d-045"></a>
### D-045 Cleaning in one Python module; batch-only logic in SQL

Date: 2026-11-23 · Step: 2.1 · Status: Active

- **Context**: cleaning runs in two places: in batch (each month, raw to clean) and online (the API cleans each incoming listing before predicting, within the 200 ms budget of [D-009](#d-009)). Two implementations of the same rule drift apart and cause training-serving skew, a silent failure (the model receives in production data it never saw in training).
- **Decision**: cleaning is written **once, in Python**, as functions that work the same on a month of rows and on a single row. The monthly load and the API call the same functions. General line for the project: what also happens at prediction time (cleaning, features) is in Python, with a single implementation; what exists only in batch is in SQL: the schema and its constraints, idempotent loads, part of the validation, labels and the training set at date T (step 2.3), and monitoring aggregates (F6).
- **Alternatives considered**: SQL or dbt inside Postgres (fast in batch, but the API would need a second implementation in Python); hybrid dbt for batch plus Python for the API with a test that both agree.
- **Why**: it meets the playbook rule "no second implementation of anything" without workarounds. Showing SQL is a goal of the project; the batch-only pieces give real SQL work with no risk of two versions.
- **Consequences**: data leaves Postgres and comes back on each clean load (2 million rows in total, acceptable). dbt is not used for cleaning; it may be considered for F6 monitoring.

<a id="d-046"></a>
### D-046 polars in system code; conversion only at the model boundary

Date: 2026-11-23 · Step: 2.1 (open question from [D-024](#d-024)) · Status: Active

- **Context**: the simulator, cleaning and features need a dataframe library. The same cleaning code serves a month in batch and a single row in the API ([D-045](#d-045)).
- **Decision**: **polars** in all system code. Where a modelling library needs pandas or numpy, the conversion happens in **one function at the model input** and nowhere else. pandas does not appear elsewhere in the code.
- **Alternatives considered**: pandas.
- **Why**: polars is strict with types: a value that cannot be converted fails instead of silently becoming missing (fail fast), so every conversion follows a rule written by us and tested both ways. It is faster in batch (the simulator reads 2.26 million rows) and the F0 audit is already in polars. Measured on 2026-11-23 for a sample cleaning of one row (the API case): polars 0.3 ms, pandas 1.4 ms, both far below the 200 ms budget, so speed online does not decide. scikit-learn 1.9.1 accepts polars input directly (checked).
- **Consequences**: SHAP, tree libraries or MLflow signatures may need a conversion; checked library by library in F3. Lenient options (`strict=False`) are not used in cleaning.

<a id="d-047"></a>
### D-047 Database access: psycopg 3 with SQL in `.sql` files, `COPY` for bulk loads

Date: 2026-11-23 · Step: 2.1 (open question from [D-021](#d-021)/B3) · Status: Active

- **Context**: psycopg 3 is already used since F1. The question was whether to add SQLAlchemy on top.
- **Decision**: Python talks to Postgres with **psycopg 3** directly. SQL lives in `.sql` files, written as it runs. Bulk loads use `COPY`. Values always travel as **parameters** (`%s`), never pasted into the SQL text; table and column names are composed with `psycopg.sql.Identifier`. A connection pool (`psycopg-pool`) is added for the API in F5.
- **Alternatives considered**: SQLAlchemy Core (builds SQL from Python, manages connections, portable across databases); SQLAlchemy ORM (tables as classes, rows as objects).
- **Why**: full transparency of the SQL (a goal of the project, [D-045](#d-045)) and the fastest load path, with a dependency already in use. Portability brings almost nothing: the database is Postgres from start to end (local and RDS, [D-027](#d-027)). The ORM suits web apps working with single objects, not month-sized tables.
- **Consequences**: some things SQLAlchemy gives for free are written by hand or added explicitly (connection pool). Parameters prevent SQL injection, a real risk here because `emp_title`, `title` and `desc` are free text written by applicants and the API will receive outside data; ruff rule `S608` flags SQL built from strings. The speed gain of `COPY` over row-by-row `INSERT` is measured during implementation.

<a id="d-048"></a>
### D-048 Schema migrations with dbmate, plain SQL, never edited once merged

Date: 2026-11-23 · Step: 2.1 · Status: Active

- **Context**: tables are created now and will change (prediction log in F5, monitoring in F6, late-starting fields from [D-016](#d-016)). Once there is data that must not be lost (RDS in F7), the schema cannot be dropped and recreated.
- **Decision**: schema changes are **numbered migrations in plain SQL** (`-- migrate:up` / `-- migrate:down`), applied with **dbmate** run from its Docker image (pinned by digest, as [D-025](#d-025)). dbmate records applied versions in `schema_migrations`, so `dbmate up` brings any database (laptop, CI, RDS) to the same schema by applying only what is missing, in order. A migration merged into `main` is **never edited**; a fix is a new migration. A test applies every migration on an empty database, rolls them all back and applies them again.
- **Alternatives considered**: Alembic (Python standard, but built around SQLAlchemy and its main advantage, autogenerating from ORM models, does not apply without an ORM, [D-047](#d-047)); a small in-house runner (no dependency, but our own code to test and maintain); no migrations, a `schema.sql` dropped and recreated (stops working once data must be kept).
- **Why**: plain SQL in view, consistent with [D-047](#d-047); a proven, widely used tool; reproducible across environments. Checked on 2026-11-23 that dbmate 2.38.2 runs on the work machine.
- **Consequences**: one more tool run through Docker. Editing an applied migration would leave databases with the same recorded history and different schemas, which is why the rule exists. `down` parts are for development; in production the schema is fixed forward.

<a id="d-049"></a>
### D-049 Idempotent loads: replace the whole period in one transaction, plus a load log

Date: 2026-11-23 · Step: 2.1 · Status: Active

- **Context**: loads are repeated in practice (network failure halfway, a relaunched command, a corrected delivery). If a repetition duplicates rows, the model learns from loans counted twice without anyone noticing.
- **Decision**: loading a period of a stream **deletes that period and loads the delivery with `COPY` inside one transaction**: either the whole month is replaced or nothing changes. A table `ingest_log` records each load: period, stream, SHA-256 of the delivery file, rows in the file, rows loaded, time and result. The same file (same hash) already loaded is a no-op recorded as "unchanged"; a different file replaces the period and the change is recorded. Rows loaded must equal rows in the file. Same mechanism for the raw and clean layers.
- **Alternatives considered**: upsert row by row (`INSERT ... ON CONFLICT DO UPDATE`), which leaves behind rows removed from a corrected delivery and is slower; skip a period already loaded, which never applies a corrected delivery unless forced by hand.
- **Why**: atomic, fast with `COPY`, and correct with corrected deliveries. The log gives traceability and the row count check the playbook asks for. The largest month (2016-03) has 61,992 loans, so rewriting a whole month costs nothing.
- **Consequences**: readers never see a half-loaded month: until the commit they see the old version, after it the new one (Postgres MVCC).

<a id="d-050"></a>
### D-050 Deliveries written as gzip-compressed CSV, all text

Date: 2026-11-23 · Step: 2.1 · Status: Active

- **Context**: the simulator ([D-043](#d-043)) writes one `listings` and one `outcomes` delivery per month.
- **Decision**: deliveries are **gzip-compressed CSV** files with every value as text, exactly as in the source file.
- **Alternatives considered**: Parquet (typed, columnar, smaller and faster).
- **Why**: it is the format Lending Club published, so "store the raw data as it is" ([D-044](#d-044)) is literal; Postgres `COPY` reads CSV natively; the files can be opened with any tool. With Parquet the simulator would either write types, which is cleaning and belongs to the system ([D-045](#d-045)), or write everything as text and lose Parquet's main advantage.
- **Consequences**: larger and slower to read than Parquet, irrelevant at the size of a month. A change of format in a column is caught by validation on the raw layer (step 2.2), with strict cleaning ([D-046](#d-046)) as a second net.

<a id="d-051"></a>
### D-051 Cleaning is minimal and has no opinions

Date: 2026-11-23 · Step: 2.1 · Status: Active

- **Context**: without a boundary, cleaning grows and ends up taking hidden modelling decisions (for example, capping `dti` at 100 would hide 2,561 loans from anyone reading the model code). The clean layer serves the PD model, the LGD model and monitoring alike.
- **Decision**: cleaning may only (1) **convert types** (text to number, `Dec-2015` to a date), (2) **normalise documented formats** (`" 36 months"` to 36, `"10+ years"` to 10, `"< 1 year"` to 0) and (3) **decode values that Lending Club documents as "unknown"**. It never removes rows, fills missing values, caps extremes, merges categories or creates features: that is modelling, done in step 2.4 with its own reasons. Impossible or suspicious values are not fixed by cleaning; validation (step 2.2) detects them and decides whether to stop or warn.
- **Alternatives considered**: broad cleaning that also merges rare categories, caps extremes and fills simple gaps, so the clean layer is ready to model.
- **Why**: the clean layer stays "the data as it should have arrived", useful for every purpose and easy to audit; every modelling decision is visible where it is taken.
- **Consequences**: more work in step 2.4. Applying the rule already changed a proposal of the audit: `dti = 999` is not documented as unknown and turned out to be a cap caused by implausible incomes ([E-014](errors.md#e-014)), so it stays as it is; `annual_inc = 0` is a real value of joint applications. Both become validation rules.

<a id="d-052"></a>
### D-052 Image size budget raised from 300 to 500 MB

Date: 2026-11-23 · Step: 2.1 (changes the threshold of test B5, [D-025](#d-025)/[D-026](#d-026)) · Status: Superseded by [D-078](#d-078) (two images with their own budgets)

- **Context**: with polars in the package ([D-046](#d-046)), the image grew from 211 MB to 456 MB and test B5 (at most 300 MB) failed. polars' compiled runtime alone takes 170 MB. The API needs polars to clean with the same code as the monthly load ([D-045](#d-045)).
- **Decision**: the budget of B5 becomes **500 MB**.
- **Alternatives considered**: keep 300 MB and clean with pandas in the API (two implementations, against [D-045](#d-045)); keep 300 MB with two images, one for loading with polars and one for the API without it (same two implementations, plus another image).
- **Why**: the size follows from a decision already taken; breaking the single-implementation rule to save 150 MB does not pay. 456 MB is a normal size for an ML service, and scikit-learn and model libraries will enter in F3 and F5.
- **Consequences**: B5 still catches anything that should not be in the image. The budget is reviewed when the model libraries enter.

<a id="d-053"></a>
### D-053 Validation rules written with pandera on polars

Date: 2026-11-23 · Step: 2.2 · Status: Active

- **Context**: step 2.2 needs rules that detect broken data before it reaches the model and stop the pipeline when a critical one fails.
- **Decision**: rules are written as **pandera** schemas on polars frames, validated in "lazy" mode so that every failure of a run is collected at once, not only the first. Each run writes its own report (JSON plus a readable summary). Rules that cross tables (every outcome has its listing) are SQL ([D-045](#d-045)). Pydantic validates single API requests in F5, a different job.
- **Alternatives considered**: Great Expectations (best known, HTML reports, but heavy, complex and without polars support, so data would go through pandas against [D-046](#d-046)); Pydantic row by row (slow for a month and blind to table rules such as volume or uniqueness); our own rules in polars and SQL (full control, but a tool of our own to test and maintain).
- **Why**: native on polars, light, rules are code reviewed in the pull request. Collecting every failure at once means one fix-and-rerun cycle instead of one per failure, and failures seen together point to a common cause. Checked on 2026-11-23 that pandera 0.36 works with polars 2.1.
- **Consequences**: the run report is ours to build. Great Expectations is not shown in this project.

<a id="d-054"></a>
### D-054 Two severity levels: a critical rule stops the run, a warning is reported and stored

Date: 2026-11-23 · Step: 2.2 · Status: Active

- **Context**: not every failed rule means broken data. Some values are impossible (a missing id, an unknown term), others are only unusual and can have a real-world cause (a month with 41% fewer loans after a peak, as in 2016-04 after 2016-03).
- **Decision**: every rule has one of two severities. A **critical** failure stops the run for that month: nothing reaches the clean layer and the load is logged as failed. A **warning** failure lets the run continue, appears in the run report and is stored in a table, so F6 monitoring can follow it over time. The severity of each rule is written next to the rule and approved with it.
- **Alternatives considered**: every rule critical (safe, but the pipeline would stop for normal market swings and people learn to ignore or bypass it); every rule a warning (never stops, so broken data could reach training unseen, against the rigor standard).
- **Why**: a critical rule says "this is impossible, do not go on"; a warning says "this is strange, a person should look". Mixing them up either blocks the pipeline for no reason or lets real errors through. Monthly volume in this data swings from -41% to +240% month over month, so volume rules compare against the same month of the previous year or a rolling median and are warnings; only an empty or absurd month is critical.
- **Consequences**: each rule needs a stated severity and reason. Warnings need a table and a place in the report. What happens to the rows of a month that fails a critical rule (stop the month or quarantine rows) is the next decision.

<a id="d-055"></a>
### D-055 A critical failure stops the whole month; no row quarantine

Date: 2026-11-23 · Step: 2.2 · Status: Active

- **Context**: [D-054](#d-054) says a critical failure stops the run. It does not say how much stops: the whole month, or only the rows that failed.
- **Decision**: if any row of a month fails a critical rule, nothing of that month reaches the clean layer, neither listings nor outcomes. The raw layer keeps the delivery as it arrived, so the failure can be inspected. The run report lists every failed row with its rule and value. After the fix, the month is run again; the idempotent load ([D-049](#d-049)) makes the rerun safe. Values are never changed to make a row pass ([D-051](#d-051)): an unseen value is either a provider error (ask for a new delivery) or a contract change (new cleaning rule with its test, in a reviewed pull request).
- **Alternatives considered**: quarantine of rows (good rows go to clean, bad rows to a quarantine table, the run goes on); a hybrid that quarantines below a threshold of failed rows and stops above it.
- **Why**: failed rows are rarely random, they share a cause (a new format in one segment), so removing them biases training without anyone noticing. Listings and outcomes go together: a quarantined outcome makes its loan look still running and loses its label, the censoring bias [D-040](#d-040) avoids. Stopping costs little with monthly retraining. Quarantine fits high-volume streaming systems where stopping costs money; here the equivalent is the F5 API, which rejects one bad request without stopping the service.
- **Consequences**: in step 2.3 the training set builder refuses to build at T if any month up to T is missing from clean, so a stopped month never becomes a silent gap. The report must be detailed enough to replace a quarantine table.

<a id="d-056"></a>
### D-056 Allowed values come from a dated contract: the 2013-12 base plus dated changes

Date: 2026-11-23 · Step: 2.2 · Status: Active

- **Context**: rules such as "`application_type` is `Individual`" need a list of allowed values and limits. Lending Club changed its product during the replay window: `home_ownership = ANY` from 2014-09, the first loans in North Dakota in 2015-07, joint applications in 2015-10, `DirectPay` disbursement in 2016-01, loans above 35,000 in 2016-03, the hardship program in the outcomes from 2017-06 (checked on the cleaned deliveries on 2026-11-23).
- **Decision**: the contract starts from what was known up to 2013-12, the last month loaded as history before the replay ([D-041](#d-041)). Each later change is recorded as a dated contract change with its month of entry into force, its reason and its pull request, like a migration. A delivery is validated with the contract in force in its month. A value that arrives before its change enters into force fails as critical.
- **Alternatives considered**: (A) the 2014-01 list with a manual contract change each time, which stops again at every new run of the five-year replay; (B) the list from the whole file plus a warning when a value is seen for the first time, proposed first and rejected: it uses knowledge of the file's future to run operations, hiding the stops a real pipeline would have had; (C) the whole-file list without a warning.
- **Why**: the contract only knows the past, as in a real system, and product changes are handled the way a real team handles them, with a reviewed change. Once accepted, a change is part of the history, so later replays run unattended and still see, each month, the contract that would have been in force then.
- **Consequences**: a data test checks that the base contract alone stops the replay exactly at the months of the recorded changes, which shows that the stop works and that the list of changes is complete. Known simplification, documented: each change enters into force in the month the novelty first appears, as if the team reacted within the month.

<a id="d-057"></a>
### D-057 Every test is listed in a catalogue kept in step with the code by a test

Date: 2026-11-23 · Step: 2.2 (cross-cutting) · Status: Active

- **Context**: decisions and errors each have a log with an index and a card, but tests were only described in tables per step of technical.md, with `# Tx.y` comments in the code. There was no single list of every test, no record of what changed in an approved test and why, and nothing stopped the tables and the code from drifting apart. B1 to B5 and three data tests had no marker in the code.
- **Decision**: `docs/tests.md` lists every test with its ID, what it checks, its functions as `file::function`, its kind and where it runs, plus a change history. In the code, a comment `# <ID>` on the line before the first function of each test. Test B6 fails if a marker has no row, a row has no marker, a marker is in a file its row does not name, a row names a function that does not exist, or a test function in `tests/` is in no row (added after two uncatalogued functions were found, now T3.14 and T3.15).
- **Alternatives considered**: keep the tables in technical.md only (no history, drifts silently); generate the catalogue from docstrings (the code becomes the only source, but the approval record and the history need a place of their own); pytest markers such as `@pytest.mark.test_id("T3.4")` (machine-readable, but noisier than a comment and still needs the catalogue).
- **Why**: every test is approved, so the catalogue is the record of what was approved; a test that checks it keeps the record true without relying on memory.
- **Consequences**: adding or changing a test means a row and a history line in the same pull request, or B6 fails in CI. The tables of technical.md stay as the summary of each step and link to the catalogue.

<a id="d-058"></a>
### D-058 A training set version is an immutable snapshot plus a manifest of where it came from

Date: 2026-11-23 · Step: 2.3 · Status: Active

- **Context**: a model must be reproducible months later, so the exact rows it was trained on must be known. The training set at date T is built from `clean` (matured cohorts, [D-040](#d-040); last 6 months as validation, [D-042](#d-042)), but `clean` changes: a corrected delivery replaces its month ([D-049](#d-049)), so the same query at the same T can return different rows later.
- **Decision**: a SQL query builds the training set at T; the result is saved once as an immutable Parquet file with a manifest: T, the git commit of the code, the `load_id` of every month used, the number of rows and the hash of the content. Training reads the saved copy, never the live query. Rebuilding with the same manifest must give the same hash; a different hash means a month changed since.
- **Alternatives considered**: (A) the version is the cutoff date T and the set is rebuilt on demand (no storage, but not reproducible after a correction); (B) a saved copy identified by its hash only (reproducible, but nothing records which loads it came from).
- **Why**: the copy makes training reproducible whatever happens to `clean` later; the manifest explains it and lets a check find every set, and so every model, built on a load that has since been replaced. This is what tools such as DVC, lakeFS or Delta time travel give: a fixed copy plus a record of its origin.
- **Consequences**: storage grows with every training; where copies and manifests live is the next decision. A correction never changes an old set: the old set stays as the record of what the model saw, and the set is flagged as built on a replaced load.

<a id="d-059"></a>
### D-059 Snapshots in object storage by content hash; manifests in Postgres

Date: 2026-11-23 · Step: 2.3 · Status: Active

- **Context**: every training produces a new snapshot ([D-058](#d-058)); the one at 2018-12 was estimated at over a million rows and a few hundred MB (measured later: 522,904 rows, 67 MB, technical.md step 2.3). Snapshots are produced by the pipeline on its own, not by a person working in git.
- **Decision**: each snapshot is a Parquet file at `training_sets/<hash>.parquet` in object storage: a local folder for now, an S3 bucket with versioning in AWS. Its manifest is a row of `ops.training_sets` (T, git commit, rows, hash, path) with the `load_id` of every month used as foreign keys to `ops.ingest_log`. Finding the sets built on a load that was later replaced is a SQL query. From F3, MLflow stores the hash with each model.
- **Alternatives considered**: (A) DVC, the best known tool, which keeps a `.dvc` pointer in git and the file in remote storage: it fits a person versioning data with the code, but here the pipeline would have to commit to git at every training; (C) everything in Postgres, one table per version: simple and all SQL, but the database grows with large copies and training reads from it.
- **Why**: each piece goes where it is handled best: large immutable files to object storage, metadata that must be queried to the database. It maps directly to S3 in AWS.
- **Consequences**: the path is the content hash, so a path can never point to different content, the same content is stored once and a file is never overwritten. A storage layer with a local and an S3 implementation; the local folder stays out of git.

<a id="d-060"></a>
### D-060 A snapshot is two files: what training may see, and what only evaluation may see

Date: 2026-11-23 · Step: 2.3 · Status: Active

- **Context**: a snapshot serves two purposes. Training needs the columns visible at listing ([D-014](#d-014)) and the label ([D-040](#d-040)). Evaluation in money needs payments, recoveries and the funded amount: realised return ([D-007](#d-007)) and LGD ([D-017](#d-017)). Those are future information; if the model saw them, it would be pure leakage.
- **Decision**: one version, one manifest, two files joined by `id`. `features.parquet` holds every column of `clean.listings`, the label and the split (train or validation). `evaluation.parquet` holds the outcome columns. Training receives only the path of the first. A test checks that the first holds no outcome column.
- **Alternatives considered**: (A) features and label only: safest, but evaluation in money goes back to `clean` and is no longer reproducible from the snapshot; (B) everything in one file with a prefix on the evaluation columns: reproducible, but one wrong `select` puts future payments into the model.
- **Why**: the structure prevents the leak instead of relying on discipline, and evaluation stays reproducible. `features.parquet` keeps every listing column, not only the model's: which columns the model uses and how they are prepared is step 2.4, so the snapshot does not depend on it.
- **Consequences**: the version path of [D-059](#d-059) becomes a folder, `training_sets/<hash>/` with both files; the hash covers both. The label is allowed in the training file although it comes from the future because it is the target, never an input, and exists only for matured cohorts.

<a id="d-061"></a>
### D-061 Two hashes: the content hash names a version, the file checksum guards the stored file

Date: 2026-11-23 · Step: 2.3 · Status: Active

- **Context**: the hash names a version ([D-059](#d-059)) and checks that a rebuild gives the same data ([D-058](#d-058)). That check must fire when the data changes, and only then. A Parquet file stores the version of the library that wrote it, its compression and its row groups, so the same data can give different bytes.
- **Decision**: the **content hash** is SHA-256 over a canonical text form of the data: rows sorted by `id`, columns in a fixed order with their types, each value written in one fixed way. It is the identity and the path of the version. The **file checksum** (SHA-256 of the bytes of each stored file) goes in the manifest and is verified every time a file is read.
- **Alternatives considered**: (A) the hash of the file bytes only: simple, but updating polars changes the bytes and the rebuild check raises false alarms, which teaches people to ignore it; (B) the content hash only: no way to tell that a stored file was corrupted or altered. polars `hash_rows` was rejected: its documentation warns that its result may change between versions.
- **Why**: "are these the same data?" and "is this the file I stored?" are two different questions, each with its own hash.
- **Consequences**: if a version is rebuilt and its path already exists, nothing is written: the content hash proves the data are the same, and the stored file is verified against its checksum; a failed checksum stops with an error instead of overwriting.

<a id="d-062"></a>
### D-062 Two layers of preparation: fixed transformations in the package, learned ones inside the model

Date: 2026-11-23 · Step: 2.4 · Status: Active

- **Context**: features are computed at prediction time too, so they are written once, in Python ([D-045](#d-045)). Preparation is of two kinds. Fixed transformations learn nothing from the data (length of credit history from `issue_d` and `earliest_cr_line`, FICO midpoint, logarithm of income) and give the same result with any training set. Learned transformations are fitted on data (median to fill a gap, known categories of `purpose`, mean and spread to scale); fitted on validation rows, they leak.
- **Decision**: fixed transformations live in `features.py`: pure polars functions with no state, the same in training, in the API and in monitoring, versioned with the package. Learned transformations live inside the model pipeline (F3), fitted on the training split only and saved with the model.
- **Alternatives considered**: (A) everything in one scikit-learn pipeline saved with the model: a single artifact, but the fixed transformations are tied to it and harder to test and to reuse in monitoring; (C) a feature store such as Feast: built to share features across many teams and models, far too much for one model.
- **Why**: each kind lives where it makes sense. Fixed transformations are tested as plain functions and monitoring can watch them; learned ones cannot see validation because they exist only inside the fitted model.
- **Consequences**: a learned value (such as the median of `dti`) never appears in `features.py`: it depends on the training set, so it must be fitted on train only and travel with the model; in `features.py` it would be either a constant from nowhere or a value computed on whatever arrives (one row in the API).

<a id="d-063"></a>
### D-063 v1 features: the columns filled since 2007 plus two required transformations; engineered features are F3 experiments

Date: 2026-11-23 · Step: 2.4 · Status: Active

- **Context**: building features (ratios, logarithms, combinations) is a modelling experiment: each new feature can help, do nothing or add noise, and only a measurement against the metric noise tells which (the challenger rule of [D-015](#d-015)).
- **Decision**: `features.py` does only what a model needs to read the data, plus the selection already decided. It computes the **length of credit history** in months at listing (`issue_d` minus `earliest_cr_line`) and the **FICO midpoint** (`fico_range_high` is `fico_range_low` + 4, or + 5 in 441 loans). It keeps the columns proven visible at listing ([D-014](#d-014)) and filled since 2007 ([D-016](#d-016)), without free text ([D-015](#d-015)), state or zip code ([D-018](#d-018)). `installment` stays out until F3 decides whether to recompute it (the funded-amount leak, data_audit section 3). Every other engineered feature enters as an F3 experiment.
- **Alternatives considered**: (B) a rich set from the start (loan to income, instalment to income, logarithm of income, revolving balance to limit, `sub_grade` as a number from 1 to 35): more signal at once, but features chosen without evidence, and the first model is no longer a clean reference for what comes later.
- **Why**: each engineered feature must earn its place with evidence; the first model is a clean starting point.
- **Consequences**: 30 inputs. 22 numeric: `loan_amnt`, `term`, `int_rate`, `emp_length`, `annual_inc`, `dti`, `delinq_2yrs`, `inq_last_6mths`, `mths_since_last_delinq`, `mths_since_last_record`, `open_acc`, `pub_rec`, `revol_bal`, `revol_util`, `total_acc`, `collections_12_mths_ex_med`, `acc_now_delinq`, `chargeoff_within_12_mths`, `delinq_amnt`, `tax_liens`, the FICO midpoint and the credit history. 8 categorical: `grade`, `sub_grade`, `home_ownership`, `verification_status`, `purpose`, `initial_list_status`, `application_type`, `disbursement_method`. `pub_rec_bankruptcies` stays out by [D-016](#d-016): it is missing in 583 of 603 loans of 2007 and 779 of 2008, and filled only from 2009. Missing values stay missing: filling them is learned ([D-062](#d-062)). The FICO midpoint is kept instead of `fico_range_low` alone because it is the score the range stands for, also for the 441 loans with a 5-point range.

<a id="d-064"></a>
### D-064 Coverage: 85% of branches over unit and integration tests, 90% of the lines each pull request changes

Date: 2026-11-23 · Step: F2 (cross-cutting, closes [D-031](#d-031)) · Status: Active

- **Context**: [D-031](#d-031) left the minimum for F2, on real code. Branch coverage measured on 2026-11-23: unit tests alone 58%, because loading (`ingest.py`) and versioning (`snapshot.py`) are SQL run by Postgres and only the integration tests exercise them; unit and integration tests together 89%, with only the two command-line entry points at 0%.
- **Decision**: CI (integration job, `make test-integration`) measures unit and integration tests together and fails below **85%** of branches. `make diff-cover` fails when less than **90%** of the lines a pull request adds or changes are covered, compared with `origin/main`. The `if __name__ == "__main__":` lines are left out of the count. The unit job still shows its own number, without a minimum.
- **Alternatives considered**: (A) a minimum on unit tests alone, around 55%: almost meaningless for the SQL code, or a push to mock Postgres, which is what SQL must not be tested against; (B) 85% over unit and integration only: simple, but a pull request could add untested code while the total stays above 85%.
- **Why**: 85% protects what exists; 90% on new lines makes every change bring its tests, which is what [D-031](#d-031) meant by "no PR may lower coverage", without freezing an arbitrary number. 100% was not chosen: it pushes tests that execute lines without checking anything (Goodhart's law) and costs most on defensive branches that are hard to reach. Approving every test stays the main defence.
- **Consequences**: new dev dependency `diff-cover`; the CI checkout of the integration job fetches the full history to compare with `main`.

<a id="d-065"></a>
### D-065 The audit notebook runs in CI every week and on pull requests that touch it, and must reproduce its outputs

Date: 2026-11-23 · Step: F2 (cross-cutting, closes the open point of [D-021](#d-021)) · Status: Active

- **Context**: F1 left for later running the notebooks top to bottom in CI, once the data download existed. There is one notebook, the data audit. It downloads the 1.6 GB file from Kaggle itself, checks its hash, runs in about 2 minutes, and its outputs in `reports/data_audit` are deterministic ([E-010](errors.md#e-010)).
- **Decision**: a `Notebooks` workflow runs `make notebooks` every Monday, by hand, and on pull requests that touch `notebooks/`, `reports/data_audit/`, `uv.lock` or the workflow. It fails if the notebook raises an error or if any file of `reports/data_audit` differs from the committed one. The Kaggle token is a repository secret, `KAGGLE_API_TOKEN`. The notebook file itself is not compared: execution timestamps and kernel metadata change on every run.
- **Alternatives considered**: (A) on every pull request: the Kaggle token and 1.6 GB on every run, and several minutes more for a notebook that almost never changes; (C) only locally with `make test-data`: free, but nobody watches it.
- **Why**: the notebook cannot break in silence and normal pull requests stay fast. Running without an error is not enough: a library update or a change in the data could change a number without any error, so the outputs are compared like a regression test.
- **Consequences**: the repository needs the secret `KAGGLE_API_TOKEN`. Checked on 2026-11-23: the notebook ran in 1 min 53 s and every file of `reports/data_audit` came out byte-identical. The first run on GitHub drew the figure differently from the cloud machine, so the PNG figures were left out of the comparison; the tables they draw are still compared ([E-024](errors.md#e-024)). Added on 2026-11-23 ([E-026](errors.md#e-026)): workflows started by Dependabot only see Dependabot secrets, so `KAGGLE_API_TOKEN` must exist twice, as an Actions secret and as a Dependabot secret, both under Settings > Secrets and variables.

<a id="d-066"></a>
### D-066 uv, the uv_build backend and the uv Docker image move together, to 0.13.9

Date: 2026-11-23 · Step: F3 (cross-cutting, first task of F3) · Status: Active (amended by [D-221](#d-221): the workflows read the version from `pyproject.toml`, and T37.2 holds the three places together)

- **Context**: uv appears in three places: the `UV_VERSION` of every workflow (`ci.yml`, `security.yml`, `notebooks.yml`), the `astral/uv` image of the `Dockerfile`, and the build backend `uv_build` in `pyproject.toml`. Dependabot PR #3 proposed `uv_build>=0.13.9,<0.14` alone, which would have left the backend two minor versions ahead of the uv that builds it. All three were at 0.11.32 (`uv_build>=0.9,<0.12`).
- **Decision**: one pull request moves the three together: `UV_VERSION: "0.13.9"` in every workflow, `astral/uv:0.13.9` pinned by digest (`sha256:d3b601f0...`) in the `Dockerfile`, and `uv_build>=0.13.9,<0.14` in `pyproject.toml`. Dependabot PR #3 was closed.
- **Alternatives considered**: (A) merge Dependabot PR #3 as it was: backend and frontend out of step, CI and the image would still build with 0.11; (B) stay on 0.11 until something breaks: the gap only grows and the jump gets harder.
- **Why**: uv and `uv_build` are released together and tested together. One version everywhere means the machine, CI and the image build the package in exactly the same way. The upper bound `<0.14` keeps a future minor release from entering without a pull request, since uv is still before 1.0 and a minor release can change behaviour.
- **Consequences**: `uv.lock` did not change (`uv lock --check` passes with 0.13.9). Checked here with uv 0.13.9: `make lint`, `make test` (139 tests), `uv build`, `make build`, `make test-image` and `make test-integration` (coverage 90%) all pass; image size unchanged (466 MB). Future uv updates follow the same rule: the three places in one pull request.

<a id="d-067"></a>
### D-067 F3 fixes a training procedure, not a model, using only data available at T0

Date: 2026-11-23 · Step: 3.1 · Status: Active

- **Context**: the whole file, up to 2018, is on disk. F3 designs what is trained at T0 = 2014-01 ([D-041](#d-041)): 7,733 training loans and 4,324 validation loans ([D-042](#d-042), measured in step 2.3). The same design is run again at every retraining (F4, F6), on up to about 500,000 loans. Settings that suit 7,745 loans (shallow trees, strong regularisation) may not suit 500,000.
- **Decision**: every design choice of F3 is made with the T0 snapshot only. What F3 fixes is a **procedure**: the candidate models, how their hyperparameters are searched, how the winner is chosen and calibrated. The search runs again at every retraining, on the training and validation sets of that date. Alternative models enter later as challengers, under the promotion rules of step 3.3.
- **Alternatives considered**: (A) fix concrete values at T0 (for example depth 2 and 150 trees) and only refit them later: honest, but the values never adapt to more data; (B) design with snapshots of later dates (backtesting): the validation of a 2018 snapshot holds loans of 2015, inside the replay used as test ([D-041](#d-041)), so the design would carry information from the future and the final business metric would be optimistic (data snooping).
- **Why**: in a real system nobody at T0 knows the future, and nobody freezes hyperparameters forever: they automate how they are chosen. Each choice uses only what was known at its date, as already required by [D-056](#d-056).
- **Consequences**: a retraining takes longer, because it includes the search; F3 must fix the search budget and the candidate list. Nothing in F3 reads a snapshot later than 2014-01.

<a id="d-068"></a>
### D-068 PD candidates: logistic regression and one gradient boosting model; within the noise, the simpler wins

Date: 2026-11-23 · Step: 3.2 · Status: Active

- **Context**: [D-067](#d-067) makes the candidate list part of the training procedure, so every candidate is searched again at every retraining. In the research phase, logistic regression (AUC 0.685) tied with three other models within the sampling error (about 0.003). At T0 the validation set has 429 defaults, so the error of the AUC is about ten times larger (roughly 0.015, to be measured by bootstrap in step 3.2).
- **Decision**: two candidates for the PD: a **regularised logistic regression** on the 30 v1 features (with learned imputation, encoding and scaling inside its pipeline, [D-062](#d-062)) and **one gradient boosting model** (library decided separately). If their difference on validation is within the metric noise, the logistic regression wins.
- **Alternatives considered**: (A) logistic regression only: simplest, but it can never use interactions even when data grow; (C) six models as in the research phase: the search at every retraining costs about six times more, for models that did not win there.
- **Why**: the two archetypes of tabular modelling. The logistic regression is stable with little data, transparent and the regulatory standard in scoring; gradient boosting finds interactions and non-linear effects and handles missing values natively, which pays off with more data. Under [D-067](#d-067) the data of each date decide between them. The tie rule prefers what is easier to explain, check and maintain when the data cannot tell them apart.
- **Consequences**: two preparation pipelines to maintain and test. The exact form of "within the noise" is fixed with the promotion rules (step 3.3).

<a id="d-069"></a>
### D-069 Validation split per term: the last 6 matured listing months of each term

Date: 2026-11-23 · Step: 3.1 (supersedes [D-042](#d-042)) · Status: Active (implemented in the first F3 pull request, data)

- **Context**: [D-042](#d-042) takes the last 6 listing months of all matured loans as validation. A 60-month loan matures 24 months later than a 36-month one ([D-040](#d-040)), so the last 6 matured months are always 36-month loans: the validation set never holds a 60-month loan, at any cutoff. Selection, calibration and the tests by segment would never see them, although 60-month loans were 25.5% of the loans listed in 2013 (34,000 of 134,800; information available at T0).
- **Decision**: the window is taken **per term**. At cutoff T, validation holds the 36-month loans listed from T-46 to T-41 and the 60-month loans listed from T-70 to T-65; earlier matured loans of each term are training. Everything else of [D-042](#d-042) stays: out of time, metric noise by bootstrap on validation, nothing that learns or chooses may touch the test (the forward replay).
- **Alternatives considered**: (A) keep [D-042](#d-042): no 60-month loan in validation, ever; (C) one model per term: each one specialises, but it splits data that are already scarce and doubles what must be maintained and monitored.
- **Why**: a small, local change that puts both terms into validation in their natural proportion, and keeps each term out of time on its own.
- **Consequences**: the 60-month validation is two years older than the 36-month one. Across terms, the training set can hold 36-month loans listed after some 60-month validation loans (at 2018-12: 36-month training up to 2015-01, 60-month validation 2013-02 to 2013-07), so the period conditions the model learned from those later loans can make the 60-month validation slightly optimistic; accepted and documented. `sql/training_ids.sql`, its tests (T5.4 and the polars cross-check T5.12) and the measurements of step 2.3 change; the test changes need approval first. What to do while a term has no matured loans (60-month loans at T0) is a separate decision.

<a id="d-070"></a>
### D-070 Coverage rule: a term is scored only with at least 200 defaults in its training and 200 in its validation

Date: 2026-11-23 · Step: 3.1 · Status: Active

- **Context**: 60-month loans started in 2010-05 and mature 65 months later ([D-040](#d-040)), so at T0 the model has not seen a single one, and `term` is constant in its training set. Yet they were 25.5% of the loans listed in 2013 ([D-069](#d-069)), so about one in four loans of the replay would be scored by a model that never saw their kind. Counting dates only (no outcomes), 60-month loans get their own training and validation loans around 2016.
- **Decision**: each model records the terms it **covers**: a term is covered when the model's training set holds at least **200 defaults** of that term and its validation set ([D-069](#d-069)) at least **200**. A loan of a term the champion does not cover gets no PD: it is marked out of coverage and is not bought. A term becomes covered at the first retraining that meets the rule. The minimum may be revised once the metric noise is measured (step 3.2).
- **Alternatives considered**: (A) score every loan anyway: a 36-month risk for a 60-month loan, almost surely too low, and the error flows into expected loss and the buy decision; (C) adjust 60-month risk with partial outcomes observed by T0: scores everything from the start, but uses incomplete outcomes, the bias [D-040](#d-040) ruled out, and is hard to validate.
- **Why**: an investor buys only what their model can assess. With fewer than about 200 defaults the error of the AUC and of the calibration of a term is too large to rely on (at T0, with 429 validation defaults in all, the AUC error is about 0.015).
- **Consequences**: until 60-month loans are covered, about a quarter of the listed loans is not bought. The API, the stored predictions and the buy rule must handle "out of coverage". The business metric ([D-007](#d-007)) compares our portfolio and the baseline portfolio on the same eligible loans with the same budget, and the share of loans out of coverage is reported apart. The covered terms are stored with each model.

<a id="d-071"></a>
### D-071 `installment` never enters; a recomputed instalment and its ratio to income are F3 experiments

Date: 2026-11-23 · Step: 3.2 (closes the open point of [D-063](#d-063)) · Status: Active

- **Context**: `installment` looks like listing data, but Lending Club computes it on the funded amount, not on the requested one (data audit, section 3): in the 2,062 resolved loans that were not fully funded (0.15%) it reveals something known only after listing. It is also an exact function of `loan_amnt`, `int_rate` and `term` (the amortisation formula), so a recomputed value adds no new information, only a combination of the three.
- **Decision**: the `installment` column never enters a model. The instalment recomputed from `loan_amnt`, `int_rate` and `term`, and its ratio to monthly income (`instalment / (annual_inc / 12)`), are tested as engineered-feature experiments in F3, and enter only if they improve the metric by more than its noise ([D-063](#d-063)).
- **Alternatives considered**: (A) drop it for good, including any recomputed version: simplest, but it gives up the payment burden, a classic of credit scoring; (B) recompute it and add it to the base features now: no leak, but it is feature engineering without evidence, which [D-063](#d-063) left to experiments.
- **Why**: the original column leaks; the recomputed one is engineering, and must earn its place like any other engineered feature. A logistic regression adds the effects of its inputs, so it cannot build the amortisation formula or a ratio to income by itself; the experiment tells whether giving it that combination helps.
- **Consequences**: the recomputation is a fixed transformation, so if it enters it lives in `features.py` ([D-062](#d-062)), with tests against the amortisation formula. The experiment runs on the T0 snapshot only ([D-067](#d-067)).

<a id="d-072"></a>
### D-072 The gradient boosting candidate is LightGBM

Date: 2026-11-23 · Step: 3.2 · Status: Active

- **Context**: [D-068](#d-068) adds one gradient boosting candidate. The libraries differ in speed, handling of categories and missing values, SHAP support and weight; the image is at 466 MB of a 500 MB budget ([D-052](#d-052)). Download sizes of the Linux wheels, measured on 2026-11-23: LightGBM 4.7.0 3.4 MB; XGBoost 3.4.1 55 MB plus NVIDIA NCCL on Linux; CatBoost 1.2.10 93 MB; scikit-learn's HistGradientBoosting nothing extra.
- **Decision**: **LightGBM**.
- **Alternatives considered**: XGBoost (as complete and mature, but brings GPU libraries we do not use, hundreds of MB); CatBoost (best with categories, used for the LGD in the research phase, but heavy and slower to train); HistGradientBoosting (no new dependency, but fewer options and more limited exact SHAP support).
- **Why**: the standard for tabular credit scoring and the lightest option. It handles missing values natively (it learns which branch they go to, so "never delinquent" in `mths_since_last_delinq` is not turned into an invented value), supports monotone constraints, and computes exact SHAP contributions itself (step 3.5).
- **Consequences**: the image needs the system library `libgomp1`. scikit-learn, scipy and numpy (needed by the logistic regression) will push the image past 500 MB: a separate decision.

<a id="d-073"></a>
### D-073 Hyperparameters are tuned on an inner time split of the training set; validation stays clean

Date: 2026-11-23 · Step: 3.2 (closes part of the open point of [D-042](#d-042)) · Status: Active

- **Context**: tuning tries many settings and keeps the one that scores best on some set. The winner always looks better on that set than it is, because part of its lead is luck (the winner's curse), and the more settings tried and the smaller the set, the larger the bias. If the same set is then used to compare with the baseline, measure the metric noise and calibrate, all of these come out optimistic.
- **Decision**: inside the training set, the last 6 listing months of each term (as in [D-069](#d-069)) form an **inner validation set**; the earlier months form the inner training set. Each candidate's hyperparameters are tuned on this inner split; the candidate is then refitted on the whole training set with the chosen values. The validation set ([D-069](#d-069)) is used only after tuning: comparison of candidates, comparison with the baseline and the champion, metric noise, calibration.
- **Alternatives considered**: (A) tune on the validation set directly: simple, but it is then spent and every later comparison is optimistic; (C) time-series cross-validation inside training (several expanding windows): the most robust, but several times dearer at every retraining, and at T0 its first windows (2007 and 2008) hold very few defaults.
- **Why**: the same time logic as the outer split, at little cost, and the validation set stays honest for the decisions that matter most.
- **Consequences**: at T0 tuning works with little data: about 4,700 inner training and 3,000 inner validation loans (estimated from listing counts); it grows by itself at later retrainings. A term with no loans in the inner window is tuned on the other term only. Whether calibration needs its own part of validation, and whether to refit on training plus validation, are still open.

<a id="d-074"></a>
### D-074 Search: Optuna TPE with 50 seeded trials for LightGBM, a grid over `C` for the logistic regression

Date: 2026-11-23 · Step: 3.2 · Status: Active

- **Context**: the search runs at every retraining ([D-067](#d-067)) on the inner split ([D-073](#d-073)). LightGBM has about six hyperparameters that matter; the logistic regression has one, the strength of its regularisation `C`.
- **Decision**: **LightGBM**: Bayesian search with Optuna's TPE sampler, **50 trials**, fixed seed, early stopping on the inner validation set (so the number of trees is chosen by the data). **Logistic regression**: a grid of about 20 values of `C` on a log scale. The budget is a number of trials, never a time limit.
- **Alternatives considered**: (A) grid search for both: exhaustive, but the grid explodes with six hyperparameters; (B) random search with a fixed number of trials: simple and good, but it does not learn from earlier trials.
- **Why**: TPE spends its trials where results are good and can stop bad trials early; Optuna records trials in a way MLflow can log (step 3.2). With a single hyperparameter, a grid is already the best search. A time budget depends on the machine's speed and load, so the same code, data and seed could give a different model; a fixed number of trials keeps the run reproducible (playbook 3.2: the same seed gives the same metrics).
- **Consequences**: Optuna becomes a training dependency only, not needed to serve predictions. The 50 trials and the ranges searched are fixed in code and logged with every run; changing them is a new decision.

<a id="d-075"></a>
### D-075 "Better by more than the noise": the 95% paired bootstrap interval of the difference lies above zero

Date: 2026-11-23 · Step: 3.2 (defines the noise rule used by [D-042](#d-042) and [D-068](#d-068)) · Status: Active

- **Context**: "better by more than the metric noise" decides three things: logistic regression against LightGBM ([D-068](#d-068)), the chosen model against the baseline, and later a challenger against the champion. [D-042](#d-042) fixed that noise is measured by bootstrap on the validation set, but not how two models are compared.
- **Decision**: **paired bootstrap of the difference**. The validation set is resampled with replacement 1,000 times, with a fixed seed, stratified by label (each resample keeps the number of defaults and non-defaults). In each resample both models are scored on the same loans and the difference of the metric (new minus current) is computed. The new model wins only if the 95% interval of the 1,000 differences lies entirely above zero (below zero for a metric where lower is better, such as the Brier score). Otherwise there is no clear winner and the simpler or the current model stays.
- **Alternatives considered**: (A) a separate interval for each model, with a win only if they do not overlap: intuitive, but it counts the noise the two models share twice and misses real gains; (C) DeLong's test: a closed formula, but for AUC only.
- **Why**: two models scored on the same loans move up and down together from one resample to the next; that shared movement is most of the noise of each AUC and cancels in the difference. A simulation with the size of the T0 validation set (4,324 loans, 429 defaults) and two models sharing most of their signal gave AUC 0.655 (95% interval 0.628 to 0.684) and 0.681 (0.655 to 0.707): the intervals overlap, but the paired difference, 0.026, had an interval from 0.012 to 0.040 (spread 0.007 against 0.014 for each model). The method works for any metric.
- **Consequences**: one shared function computes the paired comparison for every use (candidates, baseline, champion and challenger). Its intervals and the 1,000 differences are logged with each run.

<a id="d-076"></a>
### D-076 The PD is calibrated with Platt scaling fitted on the validation set

Date: 2026-11-23 · Step: 3.2 (closes part of the open point of [D-042](#d-042)) · Status: Active

- **Context**: AUC measures only ranking and does not change under any transformation that keeps the order, so a model can rank well with the wrong level. The PD multiplies into expected loss ([D-002](#d-002)), so its level matters. At T0 the training set defaults at 13.2% (1,019 of 7,733, listed 2007 to 2010-02) and the more recent validation set at 9.9% (429 of 4,324): a model trained as is keeps the older level. Regularisation also pulls predictions towards the mean.
- **Decision**: the chosen model's output is calibrated with **Platt scaling** (a logistic regression with two parameters on the model's log-odds) fitted on the validation set. The calibration quality reported for a model (Brier score and calibration by segment, [D-006](#d-006)) is measured by 5-fold cross-fitting inside validation: the calibrator is fitted on four parts and measured on the fifth, five times.
- **Alternatives considered**: (A) no calibration: the PD keeps the level of the training period and expected loss is inflated; (C) split validation into a selection half and a calibration half: clean, but more noise in both with 429 defaults. Isotonic regression instead of Platt: no fixed shape, but it overfits with a few hundred defaults.
- **Why**: it moves the level to the most recent known period with only two parameters, stable with 429 defaults. Platt keeps the order, so the AUC and every paired AUC comparison of [D-075](#d-075) are not affected by it.
- **Consequences**: the deployed model is the pair model plus calibrator. Isotonic calibration may enter later as a challenger once data are larger. Whether to refit the model on training plus validation is a separate decision.

<a id="d-077"></a>
### D-077 No refit on training plus validation: the deployed model is exactly the one measured

Date: 2026-11-23 · Step: 3.2 (closes the open point of [D-042](#d-042)) · Status: Active

- **Context**: refitting the chosen model on training plus validation is common practice: at T0 validation adds 4,324 loans to 7,733, the most recent ones. But here validation compares candidates and the baseline ([D-075](#d-075)) and fits the calibrator ([D-076](#d-076)).
- **Decision**: no refit. The deployed model is the one trained on the training set, with the calibrator fitted on validation: exactly the pair that was measured.
- **Alternatives considered**: (B) refit and reuse the calibrator: more data, but the calibrator was fitted on the outputs of another model, and the deployed model was never measured; (C) refit and calibrate on out-of-sample predictions from time windows: uses everything, but far more complex, and the deployed model is still not measured directly.
- **Why**: after a refit no clean data would remain to check that the final model beats the baseline: only the forward test, years later, after it had already been deciding purchases. In a regulated field such as credit, the artefact deployed is the artefact validated. The recent months are not lost: the calibrator moves the level to them, and the next retraining puts them in training.
- **Consequences**: the ranking at each date is learned without the latest 6 matured months of each term. Option C may be tried later as a challenger.

<a id="d-078"></a>
### D-078 Two images from one Dockerfile: `serve` (budget 800 MB) and `train` (budget 1.5 GB)

Date: 2026-11-23 · Step: 3.2 (supersedes [D-052](#d-052), changes test B5) · Status: Active (budgets to be confirmed by measuring the real images)

- **Context**: the image is at 466 MB of a 500 MB budget ([D-052](#d-052)). Installed size added by the F3 libraries, measured on 2026-11-23 in clean environments (approximate, they share some dependencies): scikit-learn and LightGBM 209 MB; plus mlflow-skinny 280 MB; scikit-learn, LightGBM, Optuna and full MLflow 643 MB; SHAP 252 MB. Serving needs only to load a model and predict; training also needs the search, tracking and reports.
- **Decision**: two build targets of the same Dockerfile, from the same `uv.lock`. **`serve`**: the package with scikit-learn, LightGBM and mlflow-skinny, budget **800 MB**. **`train`**: everything in `serve` plus Optuna, full MLflow and SHAP, budget **1.5 GB**. The training-only libraries go into a `train` dependency group.
- **Alternatives considered**: (A) one image with everything, budget about 1.5 GB: simple, but the API carries hundreds of MB it never uses; (C) no MLflow in serving, with a home-made model format: the smallest image, but custom code to save and load models, which MLflow already solves, and a source of errors.
- **Why**: each image carries only what it uses. The serving image matters most: it is pulled at every deployment and every scale-out (start-up time and transfer cost), and it runs all the time exposed to the network, so every extra library is attack surface and more findings for Trivy. The training image runs now and then, as a batch job, exposed to nobody.
- **Consequences**: CI builds, tests and scans two images. Test B5 checks each image against its own budget (the test change needs approval). Per-prediction SHAP values do not need the `shap` library in the API: LightGBM computes them itself and for the logistic regression they are coefficient times value. The budgets are set from the measured images in the F3 pull request.

<a id="d-079"></a>
### D-079 Tracking: an MLflow server in docker compose, metadata in its own Postgres database, artefacts in object storage

Date: 2026-11-23 · Step: 3.2 · Status: Active

- **Context**: every training produces what must be found months later: the hyperparameters tried, metrics and their bootstrap intervals ([D-075](#d-075)), the commit, the snapshot hash ([D-059](#d-059)), library versions and the model itself. The model registry is also what will name the champion (step 3.4). MLflow stores metadata (small and queryable) and artefacts (models, figures, reports).
- **Decision**: an **MLflow tracking server** as a docker compose service. Metadata go to a separate database, `mlflow`, in the existing Postgres; artefacts go to object storage: a local folder (volume) now, an S3 bucket in AWS. Every run must carry a fixed list of required fields (commit, snapshot hash, seed, library versions, metrics with their intervals), and a test checks that no run is logged without them (playbook 3.2).
- **Alternatives considered**: (A) MLflow without a server, in a local `mlruns/` folder: no infrastructure, but no reliable concurrent access, the model registry needs a database, and it looks nothing like production; (C) a managed service (Weights & Biases, Databricks): polished, nothing to run, but an external account, cost, data leaving the system, and the chosen cloud is AWS.
- **Why**: the same split as [D-059](#d-059): large immutable files to object storage, queryable metadata to the database. Moving to AWS changes only the artefact address. Large binaries in Postgres would bloat its backups and pay for a database without using what makes it useful.
- **Consequences**: one more service in compose and in the integration tests. The MLflow server image is pinned by version and digest like the others ([D-030](#d-030)), and Dependabot watches it.

<a id="d-080"></a>
### D-080 Monotone constraints on nine features with an undisputed direction; sign test for the logistic regression

Date: 2026-11-23 · Step: 3.3 · Status: Active

- **Context**: some features have a clear direction of effect on risk. A flexible model such as LightGBM can learn stretches the wrong way through noise, above all with 7,733 training loans, which would give explanations such as "refused for having a higher FICO". A monotone constraint, applied with every other feature held equal, lets the prediction move in one direction only along that feature. LightGBM supports it; a logistic regression cannot enforce it, but the sign of its coefficients can be checked.
- **Decision**: LightGBM is constrained on nine features. **Risk does not fall when these rise**: `int_rate`, `dti`, `revol_util`, `inq_last_6mths`, `delinq_2yrs`, `pub_rec`. **Risk does not rise when these rise**: the FICO midpoint, `annual_inc`, the length of credit history. For the logistic regression, a model test fails if any of these nine coefficients has the opposite sign. `grade` and `sub_grade` are categorical in v1 and are not constrained.
- **Alternatives considered**: (A) no constraints, with a directional test that rejects the model if it fails: most flexible, but with little data it fails through noise and there is no fix short of changing the model; (C) constraints on every numeric feature: most interpretable, but it forces a made-up direction where none is clear (`total_acc`, `revol_bal`).
- **Why**: consistent explanations, more robustness to changes in the data, and standard practice in regulated scoring, limited to where the direction is beyond dispute. The constraint holds everything else equal, so a borrower who earns more but borrows much more is still riskier, through `dti`. Before relaxing a constraint, an apparent reversal is checked against the number of loans in that range (bootstrap interval) and against `verification_status`, since high unverified incomes may be inflated.
- **Consequences**: a small loss of AUC is possible if a real effect is not monotone; a constraint is removed only by a new decision with that evidence. The list is fixed in code and logged with every run.

<a id="d-081"></a>
### D-081 Key segments: grade, covered term and listing quarter; a new model fails if it is clearly worse in any of them

Date: 2026-11-23 · Step: 3.3 · Status: Active

- **Context**: a model can raise the global AUC while getting worse in one group, for example ranking grades A to C better (most loans) and grades E to G worse. Testing many segments has its own problem: with 20 segments and two equally good models, the chance that at least one fails by luck is about 40% (1 - 0.975^20).
- **Decision**: blocking segments are `grade` (F and G merged), `term` (covered terms only, [D-070](#d-070)) and the listing quarter inside validation; a segment with fewer than 50 defaults is merged with its neighbour. In each segment two things are compared with the paired bootstrap of [D-075](#d-075): the AUC inside the segment, and the calibration error (absolute difference between the mean predicted PD and the observed default rate). A new model **fails** if, in any segment, the 95% interval of the difference shows it clearly worse (AUC difference entirely below zero, or calibration error difference entirely above zero). It need not improve everywhere. `purpose`, `home_ownership` and `verification_status` are reported in the model card but do not block.
- **Alternatives considered**: (A) global metrics only: a loss in one group goes unseen; (C) many segments: wide watch, but frequent false alarms.
- **Why**: the blocking segments follow how the investor decides (grade, term) and how the world changes (time), with few false alarms.
- **Consequences**: the baseline uses `grade` only, so it gives one PD per grade and its AUC inside a grade is 0.5; the segment test against the baseline is easy to pass, and does its real work for a challenger against the champion.

<a id="d-082"></a>
### D-082 Automatic promotion when every rule passes, with evidence, an alert and a tested rollback

Date: 2026-11-23 · Step: 3.4 · Status: Active

- **Context**: in F4 and F6 the simulation retrains unattended over five simulated years. The rules are strict: better than the champion by more than the noise ([D-075](#d-075)), not clearly worse in any key segment ([D-081](#d-081)), signs and monotonicity ([D-080](#d-080)), and the behavioural tests of step 3.3.
- **Decision**: a challenger that passes every rule becomes champion automatically: the registry alias `champion` moves to it. Safeguards: no rule can be skipped (there is no "force" option); every promotion stores its full evidence in MLflow (intervals, segments, test results); every promotion sends an alert; going back to the previous champion is one command, covered by a test (step 3.4).
- **Alternatives considered**: (B) automatic up to "approved candidate", then a person confirms: human control, but the simulation stops at every retraining waiting, and such approvals tend to be given without looking; (C) shadow mode for some months before promotion: catches operational problems, but gives no evidence of better performance, because labels arrive years later.
- **Why**: the rules are reviewed code, not a judgement made on the day; the simulation must run by itself; any promotion can be undone at once.
- **Consequences**: a bank would add the human approval of B for regulatory reasons; this is a deliberate difference from real production, stated in the model card and the README. The quality of the rules is what makes this safe, so each rule has its own tests, including a deliberately bad model that must fail them (playbook 3.3).

<a id="d-083"></a>
### D-083 The API returns the four main reasons of each prediction; the full SHAP vector is stored with it

Date: 2026-11-23 · Step: 3.5 · Status: Active

- **Context**: SHAP explains one prediction as a base value (the model's mean prediction) plus one contribution per feature, in log-odds, and the contributions add up exactly to the prediction minus the base value. LightGBM computes them itself and for the logistic regression they are coefficient times value, so the API does not need the `shap` library ([D-078](#d-078)); one loan takes milliseconds. Platt calibration ([D-076](#d-076)) is a straight line in log-odds (`a x prediction + b`), so after it every contribution is multiplied by `a`, the base value becomes `a x base + b`, and the sum still holds.
- **Decision**: the API returns, with each PD, its **four main reasons** (the four largest contributions, with sign). The full vector of contributions and the base value are stored with the prediction in the database.
- **Alternatives considered**: (A) explanations only in reports: the investor sees a PD without knowing why, and a single decision cannot be audited later; (C) the full vector in the API response: hard to read, and the detail is stored anyway.
- **Why**: every decision is explained and can be audited years later, as regulated credit requires (reasons for a refusal), without flooding the user.
- **Consequences**: slightly larger responses and about 30 numbers more per stored prediction. A model test checks, for every model, that base value plus contributions equals the prediction (playbook 3.5).

<a id="d-084"></a>
### D-084 Buy rule: buy when the expected return beats a minimum chosen on validation

Date: 2026-11-24 · Step: buy rule (left open in `problem.md` section 2 until F3) · Status: Superseded by [D-303](#d-303) (the score) and [D-304](#d-304) (how the cap is filled); in force until F7b PR 2 is merged

- **Context**: the buy rule turns PD and LGD into "buy / do not buy", and the business metric ([D-007](#d-007)) is measured on what it buys. Each loan is decided when it is listed ([D-008](#d-008)), so the rule must be a threshold, not "the best of the month".
- **Decision**: buy a loan when its **expected return** is at least a minimum: `expected return = (1 - PD) x scheduled interest - PD x LGD`, where scheduled interest is the total interest of the loan as a share of its amount, from `int_rate` and `term` with the amortisation formula. The minimum is chosen on the validation set. The baseline uses the same rule with its own PD and LGD by grade ([D-004](#d-004), [D-005](#d-005)).
- **Alternatives considered**: (A) buy when expected loss (PD x LGD) is below a threshold: simple, but it ignores the interest rate and refuses risky but well-paid loans, exactly what [D-002](#d-002) wanted to capture; (C) the same as the decision plus a prepayment model: more realistic, but a third model, outside the scope agreed in F0.
- **Why**: it weighs risk against return, which is what an investor decides on. Example with LGD 60% and 36-month loans: grade A at 7% (scheduled interest about 11%) and PD 4% gives 0.96 x 0.111 - 0.04 x 0.6 = 0.083; grade E at 20% (about 34%) and PD 25% gives 0.75 x 0.338 - 0.25 x 0.6 = 0.103, a better purchase despite six times the PD.
- **Consequences**: known simplifications, documented in the model card: prepayments (which cut interest) and the instalments a defaulted loan pays before default are ignored, so expected return is overstated, by more for riskier loans. Realised return ([D-007](#d-007)) is measured on actual payments, so it is not affected. The budget and how it is spent are a separate decision.

<a id="d-085"></a>
### D-085 Budget: one 25 dollar note per loan, a monthly cap of 10% of last month's listings, idle cash earns nothing

Date: 2026-11-24 · Step: buy rule · Status: Partly superseded by [D-302](#d-302) (every investor buys K notes; the rest of the decision stays); in force until F7b PR 2 is merged

- **Context**: [D-007](#d-007) compares portfolios "with the same budget" but does not say how much it is or how it is spent. On Lending Club an investor bought 25 dollar notes of each loan (a share of it), not whole loans. Loans are decided one by one as they are listed ([D-008](#d-008)).
- **Decision**: one **25 dollar note** per loan bought. Each month the investor can buy at most **K notes**, with K equal to 10% of the loans listed the month before (known at the time). Loans that pass the buy rule ([D-084](#d-084)) are bought in listing order until K is reached. Money not invested counts with a return of zero. Our model and the baseline play by exactly the same rules.
- **Alternatives considered**: (A) one note for every loan that passes, with no cap: simple, compares return per dollar, but the money invested differs, so a very selective rule looks better than it is; (C) amounts proportional to expected return: better use of capital, but it is portfolio management, outside the scope agreed in F0.
- **Why**: the same money, spent the same way, by both investors. Counting idle money at zero stops a rule that buys one safe loan a month from looking excellent: idle cash has an opportunity cost.
- **Consequences**: 10% is a judgement: enough room to be selective without running out of loans to buy; the business metric is also reported at 5% and 20% to show how sensitive it is. Loans out of coverage ([D-070](#d-070)) are never bought by either investor.

<a id="d-086"></a>
### D-086 Behavioural model tests: invariance, direction, minimum cases, prediction time, and bad models that must fail

Date: 2026-11-24 · Step: 3.3 · Status: Active (each test approved before it is written)

- **Context**: the performance tests compare metrics ([D-075](#d-075), [D-080](#d-080), [D-081](#d-081)). Behavioural tests check that the model acts with common sense on concrete cases, without looking at metrics. The playbook (3.3) asks for invariance, direction, minimum cases and prediction time, and for a deliberately bad model that fails.
- **Decision**: the battery has five kinds. **Invariance**: changing fields the model does not use (`id`, `emp_title`, `addr_state`) leaves the PD unchanged, and a loan scored alone or inside a batch gets exactly the same PD. **Direction**: on real validation loans, raising each of the nine features of [D-080](#d-080) in its risk direction never lowers the PD (and the reverse for the protective ones). **Minimum cases**: a clearly good profile (grade A, FICO 800, `dti` 5, no delinquencies) gets a lower PD than a clearly bad one; every PD is between 0 and 1; a loan with empty optional fields is scored without error; a loan of a term out of coverage gets no PD ([D-070](#d-070)). **Time**: one prediction with its explanation takes under 50 ms (p95) in process, so that the API keeps its 200 ms (`problem.md`). **Bad models**: a constant model and a random model must fail the full battery.
- **Alternatives considered**: (A) direction and bad models only: quick, but batch against single scoring and the edge cases go untested; (C) the battery plus fairness tests by protected group: very relevant in credit, but the data hold no protected attributes, and proxies were handled in F0 ([D-018](#d-018)); a separate decision if wanted.
- **Why**: it covers what step 3.3 asks for and shows the tests catch something. A constant model at the mean PD is perfectly calibrated overall, so calibration alone would let it through; it is stopped by the comparison with the baseline (AUC 0.5), by the segment test against the champion and by the minimum cases (a good profile must score lower than a bad one).
- **Consequences**: each test gets its ID in `docs/tests.md` and is approved before it is written ([D-057](#d-057)).

<a id="d-087"></a>
### D-087 LGD candidates: regularised linear regression and LightGBM against the mean by grade, with the PD machinery

Date: 2026-11-24 · Step: 3.2 · Status: Active

- **Context**: LGD is hard to predict loan by loan: in the research phase the best model (CatBoost) reached R² 0.064, while its mean level matched (52.2% predicted against 52.2% observed). What matters for expected loss is the level by segment. The baseline is the mean LGD by grade ([D-005](#d-005)). At T0 there are about 1,400 matured defaults between training and validation.
- **Decision**: the same machinery as the PD. Candidates: a **regularised linear regression** and a **LightGBM regressor**, tuned on the inner split ([D-073](#d-073), [D-074](#d-074)), compared with the mean by grade on validation with the paired bootstrap of [D-075](#d-075) on RMSE, and with the calibration by segment of [D-081](#d-081) (mean predicted against mean observed LGD). Predictions are clipped to [0, 1]. Same split by term ([D-069](#d-069)). If no candidate beats the baseline by more than the noise, the mean by grade is the LGD champion.
- **Alternatives considered**: (A) the baseline only, never challenged: simple, but a model that beats it with more data would never be found; (C) LGD-specific models (beta regression, two-stage models: does it recover anything, and how much): closer to the shape of LGD, but more complex, and they did not win in the research phase.
- **Why**: it reuses every rule already decided, and lets the data of each date say when a model beats the mean by grade. A mean by grade as LGD champion at T0 is an honest result, not a failure.
- **Consequences**: the champion/challenger logic must also accept a baseline as champion. The level by grade matters even with a low R², because expected loss multiplies it: a level error in one grade shifts the expected loss, and the buy decision, of every loan in that grade.

<a id="d-088"></a>
### D-088 The LGD label is a column of the training file, computed when the snapshot is built

Date: 2026-11-24 · Step: 3.2 (changes step 2.3, [D-060](#d-060)) · Status: Active (implemented in the first F3 pull request, data)

- **Context**: a snapshot has two files ([D-060](#d-060)): `features.parquet`, the only one training reads (features and the default label), and `evaluation.parquet`, with payments and recoveries, read only by evaluation. LGD is computed from payments and recoveries (data audit, section 4.5), so LGD training had no label.
- **Decision**: `features.parquet` gets an `lgd` column, computed when the snapshot is built: `(EAD - principal repaid - (recoveries - collection fee)) / EAD`, with EAD the funded amount, only for loans charged off at least 12 months before T ([D-017](#d-017)); empty for every other loan. Values outside [0, 1] are kept as computed and clipped by the model step.
- **Alternatives considered**: (B) LGD training also reads `evaluation.parquet`: no change to F2, but it breaks the guarantee of [D-060](#d-060), since training code would have future payments at hand and a mistake could turn them into features; (C) a separate LGD snapshot: full separation, but two data versions per training to keep in step.
- **Why**: the same reasoning as for the default label: a label may come from the future because it is what is predicted, never an input. The raw payment columns could be used as features by mistake; one derived number for the eligible loans only cannot.
- **Consequences**: `sql/training_ids.sql` (or its companion query), the snapshot schema and test T5.5 change (test changes need approval); every snapshot gets a new content hash (only test snapshots exist so far). The rule of [D-017](#d-017) lives in one place, versioned with the snapshot.

<a id="d-089"></a>
### D-089 F3 is delivered in three pull requests: data, training, explanation and business

Date: 2026-11-24 · Step: F3 (cross-cutting; adjusts the one-pull-request-per-phase default of the way of working) · Status: Active

- **Context**: F3 is far larger than F2: snapshot changes, PD and LGD training, MLflow, two images, model tests, registry, explainability, model card and buy rule. Every pull request is reviewed.
- **Decision**: three pull requests, in order. (1) **Data**: validation split per term ([D-069](#d-069)) and the `lgd` label ([D-088](#d-088)). (2) **Training**: PD and LGD, MLflow, the `serve` and `train` images, model tests, registry and promotion. (3) **Explanation and business**: SHAP, the model card, the buy rule and the business metric. The tests of each pull request are proposed and approved, group by group, just before they are written.
- **Alternatives considered**: (A) one pull request at the end, as in F2: one review, but thousands of lines at once, and a problem found early surfaces only at the end.
- **Why**: each pull request makes sense on its own and carries its tests; reviews stay thorough; failures appear sooner. The data pull request goes first because training reads the snapshot it changes: training on the old split or without the LGD label would be work thrown away.
- **Consequences**: three reviews and three CI runs. After each merge the work branch restarts from `main`.

<a id="d-090"></a>
### D-090 With no PD champion yet, the first model must beat the grade-only baseline; otherwise the baseline is the champion

Date: 2026-11-24 · Step: 3.4 · Status: Active

- **Context**: promotion ([D-082](#d-082)) compares a challenger with the champion, but at the first training there is no champion. For the LGD, [D-087](#d-087) already lets the mean by grade be the champion. For the PD this was not written down. Found while proposing test T11.5.
- **Decision**: when there is no PD champion, the chosen model is compared with the grade-only logistic regression ([D-004](#d-004)) under the same rules as any promotion: paired bootstrap ([D-075](#d-075)), segments ([D-081](#d-081)), signs ([D-080](#d-080)) and the behavioural battery ([D-086](#d-086)). If it passes, it becomes the first champion. If not, the baseline is registered and becomes the champion, and the next retraining competes against it.
- **Alternatives considered**: (A) the first model becomes champion without comparison: simple, but a model no better than the grade alone could start buying; (B) no champion until a model beats the baseline, so nothing is scored: the simulation stops buying for no reason, when the baseline is a valid model that the business metric already uses as reference ([D-084](#d-084)).
- **Why**: the same rule as the LGD ([D-087](#d-087)) and as every later promotion; nothing enters production without beating what it replaces, and something always does the scoring.
- **Consequences**: the baseline is trained, logged and registered like any model, with the same required fields ([D-079](#d-079)). The battery for the baseline has to accept that its PD is constant inside a grade: every test of [D-086](#d-086) applies as it is, and the direction test passes without effort for the features the baseline does not use, because its PD does not move with them. Each promotion writes on the new model version a tag with the previous champion and the date, so that rollback (T11.4) and the history of champions do not depend on the registry alias, which keeps only the current one.

<a id="d-091"></a>
### D-091 The MLflow server of docker compose runs from our `train` image

Date: 2026-11-24 · Step: 3.2 (completes [D-079](#d-079)) · Status: Active

- **Context**: [D-079](#d-079) puts an MLflow tracking server in docker compose, with its metadata in Postgres, but does not say which image it runs from. The `train` image ([D-078](#d-078)) already carries the full MLflow and a Postgres driver (`psycopg`).
- **Decision**: the `mlflow` service of docker compose runs `mlflow server` from our `train` image. It is built by `make build` before `make up`.
- **Alternatives considered**: (B) the official MLflow image, pinned by version and digest: an external image to keep up to date apart from `uv.lock`, and, as far as known, without a Postgres driver, so it would need a Dockerfile of its own to extend it (not checked: the cloud machine cannot download from ghcr.io).
- **Why**: the server and the client that logs the runs have the same MLflow version always, fixed in `uv.lock` and updated by Dependabot with everything else; no new image to pin and scan.
- **Consequences**: `make up` needs the `train` image built first; CI builds it before starting compose. The server image is scanned by Trivy with the `train` image.

<a id="d-092"></a>
### D-092 The logistic regression keeps the signs of D-080 by removing a wrong-signed feature and refitting

Date: 2026-11-24 · Step: 3.2 (completes [D-080](#d-080)) · Status: Active

- **Context**: in the first training on the real data at T0 (2026-11-24), the logistic regression gave two of the nine features of [D-080](#d-080) the wrong sign: `pub_rec` (-0.04 per standard deviation) and the length of credit history (+0.01). The first is almost surely collinearity: `pub_rec > 0` and having `mths_since_last_record` are nearly the same thing, and the indicator of that gap takes the effect (raw default rate 21% with one public record, 13% with none). The second is practically zero. Under [D-080](#d-080) the logistic regression would fail and could never be champion, while [D-068](#d-068) picks it on a tie: the two rules clashed.
- **Decision**: the signs are enforced while fitting. While a feature of [D-080](#d-080) gets a coefficient with the wrong sign, the one with the largest wrong coefficient is removed and the model is fitted again, until every sign holds. The same procedure is used in the search ([D-074](#d-074)) and in the final fit. The removed features are logged with the run.
- **Alternatives considered**: (B) the same effect with an optimiser that bounds each coefficient (at least or at most zero), instead of scikit-learn: more code of our own to test and maintain; (C) let the logistic regression fail and write a rule for when the simpler model fails: a model a bank would never accept goes on being trained at every retraining.
- **Why**: it is the standard practice in bank scorecards, it uses scikit-learn as it is, and it leaves on record which features left and why. It is the counterpart of the monotone constraints of LightGBM.
- **Consequences**: the sign test of [D-080](#d-080) now checks the procedure (it must never return a wrong sign) as well as each model. A feature removed at one date may come back at the next retraining, with more data.

<a id="d-093"></a>
### D-093 A key segment blocks a promotion only if it is clearly worse by more than a margin

Date: 2026-11-24 · Step: 3.3 (amends [D-081](#d-081)) · Status: Active

- **Context**: in the first retraining on the real data at T0 (2026-11-24), the logistic regression beat the grade-only baseline clearly in AUC (improvement +0.04, interval [+0.021, +0.062]) but [D-081](#d-081) rejected it: in the segment of grades D to G its calibration error was 0.66 points of PD against 0.11 for the baseline, an interval of the difference of [-0.97, -0.12] points. Statistically clear, practically tiny. The baseline is a rate per grade, so inside each grade it is calibrated almost perfectly by construction. Worse, intervals narrow as data grow (140,000 validation loans in 2018), so any difference of a tenth of a point would become "clear" and almost no promotion would pass.
- **Decision**: a segment blocks only if the new model is worse for sure **and** by more than a margin: the whole 95% interval of the improvement lies below minus the margin. Margins: **0.01 of AUC** and **1 point of PD** in calibration error for the PD; **2 points of LGD** in calibration error for the LGD. The margins are fixed in code and logged with the evidence of every promotion.
- **Alternatives considered**: (B) judge calibration in a segment in absolute terms: the model's mean PD must lie inside the interval of the observed default rate of the segment; purer, but with many loans those intervals are very narrow and it would fail for differences just as small; (C) keep [D-081](#d-081) as it was: at T0 the baseline would be champion, and with more data almost no model could be promoted.
- **Why**: it separates what is statistically clear from what matters, which is how tolerances are set in model validation at banks. A real worsening still blocks.
- **Consequences**: with the margins the logistic regression is promoted at T0. Test T9.3 checks the rule with a model clearly worse in grade A (blocked), a tie (passes) and a model clearly worse but within the margin (passes).

<a id="d-094"></a>
### D-094 The level of every LGD model is corrected on validation, like Platt scaling for the PD

Date: 2026-11-24 · Step: 3.2 (amends [D-087](#d-087)) · Status: Active

- **Context**: in the data test T12.6 at T0 (2026-11-24) the LGD champion, the mean by grade, predicted a mean LGD of 0.592 in validation against 0.642 observed (95% interval [0.620, 0.664]). Ridge and LightGBM were just as low. The LGD rises with the listing year: 0.50 for 2007 loans, 0.57 for 2008, 0.60 for 2009, 0.62 for 2010 in training and 0.64 for 2010 in validation. A model fitted on every year of training averages them and lags the latest ones. Underestimating the loss inflates the expected return of every loan, so the buy rule of [D-084](#d-084) would take more risk than it believes. RMSE does not show it: every model lags by the same amount.
- **Decision**: after fitting on training, every LGD model, the baseline included, gets a level correction fitted on validation: one number, the observed mean LGD minus the mean predicted, added before clipping to [0, 1]. Candidates are compared, and the champion chosen, with their corrected predictions. The correction is logged as the tag `level_shift` of each run. The calibration error logged for each LGD run is cross-fitted within validation (five folds), as [D-076](#d-076) does for the PD, because on validation the corrected level is right by construction ([E-036](errors.md#e-036)).
- **Alternatives considered**: (B) give more weight to recent years in training: reduces the lag but does not remove it, and adds a weight to choose; (C) leave the model as it is, record the failing check as expected and let the monitoring of F6 watch the level.
- **Why**: it is the same logic as for the PD ([D-076](#d-076)): the shape is learned on training and the level is set on the most recent period with known outcomes. One number keeps it simple and cannot change the order of predictions.
- **Consequences**: at T0 the shifts are +0.050 (ridge), +0.054 (LightGBM) and +0.050 (baseline); validation RMSE goes from 0.221 to 0.216 for each; no candidate beats the baseline, which stays champion. On validation the mean predicted equals the observed mean by construction, so it can no longer be a check of the level: T12.6 changes. With a rising trend the model can still lag by the change between the validation window and the time it is used; the monitoring of F6 compares the predicted and observed LGD of each new group of resolved defaults.

<a id="d-095"></a>
### D-095 A model card is generated for every registered version and stored with it

Date: 2026-11-24 · Step: 3.5 · Status: Active

- **Context**: a model card states what a model is for and not for, the data it was trained on, how it performs overall and by segment, its known limits and which features weigh most. It is the first document a model validator asks for. Models here are retrained and promoted automatically ([D-082](#d-082)), so a document written by hand would be out of date after the first retraining.
- **Decision**: every registered version gets a `model_card.md` in the artefacts of its run, built from what the run recorded: training set version and dates, counts, metrics with intervals, segment results, battery, signs and removed features ([D-092](#d-092)), LGD level shift ([D-094](#d-094)), global importance (mean absolute SHAP contribution on validation, [D-083](#d-083)). The parts that do not come from data (intended use, uses not intended, features left out on purpose, known limits) are fixed text in the code, reviewed in every pull request. A copy of the card of the first champion (T0) is kept in `docs/`.
- **Alternatives considered**: (B) a card written by hand in `docs/`: easier to read, stale at the first retraining; (C) only the model description in MLflow: no structure, no segments.
- **Why**: each version that can become champion carries its own card, and the card can never disagree with the model it describes.
- **Consequences**: one more artefact per run; its content is checked by tests.

<a id="d-096"></a>
### D-096 The realised return is measured on the 12 months after T0; validation only chooses the minimum of the buy rule

Date: 2026-11-24 · Step: 3.5 (completes [D-007](#d-007), [D-084](#d-084), [D-085](#d-085)) · Status: Active

- **Context**: the minimum expected return of the buy rule ([D-084](#d-084)) is chosen on validation. Measuring the realised return ([D-007](#d-007)) on the same loans would report a result fitted to them, so optimistic.
- **Decision**: the business metric of F3 is measured on the loans listed in the 12 months after T0 (February 2014 to January 2015), with their final outcomes from the later deliveries, as an investor using the T0 models for a year would have earned. Validation only chooses the minimum, for our models and for the baseline alike. The later outcomes are used to measure, never to design or choose anything.
- **Alternatives considered**: (B) cross-fitting within validation: choose the minimum on four fifths and measure on the fifth left, five times; nothing after T0 is used, but only six months of loans; (C) validation alone: simplest, but optimistic.
- **Why**: it is the honest answer to "would it have made more money?", with both investors under the same rules and budget ([D-085](#d-085)).
- **Consequences**: the measurement needs every delivery up to the end of those loans, so it is a data test (local). It is a single year with a single pair of models; F4 and F7 repeat it as the models are retrained.

<a id="d-097"></a>
### D-097 The business result at T0 is reported as measured; improving the buy rule is a later decision

Date: 2026-11-24 · Step: 3.5 (follows [D-096](#d-096)) · Status: Active (the later decision: the business value of F7b, [D-300](#d-300) to [D-319](#d-319))

- **Context**: T15.7 measured the realised return at T0 ([D-096](#d-096)) on the loans listed from 2014-02 to 2015-01, with the same budget for both investors. Our models do not beat the grade baseline: +8.99% against +8.95% at a cap of 5%, +8.46% against +8.95% at 10%, +7.49% against +8.70% at 20%. Our investor chooses a higher minimum on validation, buys fewer notes (idle money earns zero) and the notes it buys default more often. A better PD ranking (AUC 0.677 against 0.636) does not turn into better choices under this rule.
- **Decision**: the result is reported as measured in the README, the technical document and the known limits of the model card, and the third pull request of F3 is opened with it. Looking for the cause and changing the buy rule is a separate decision, with its own tests, after this pull request.
- **Alternatives considered**: (B) investigate the cause before opening the pull request; (C) change the buy rule now (for example, rank by expected return and fill the cap), with new tests.
- **Why**: the measurement was designed before the result was known and is closed; changing the rule after seeing the answer, on the same year, would fit the rule to that year. A negative result stated plainly is worth more than one fixed without evidence.
- **Consequences**: the claim of the project at T0 is that the models rank and are calibrated better than the baseline, not that they earn more. The buy rule is open for review in a later step; any new rule is measured on loans it was not chosen on.

<a id="d-098"></a>
### D-098 Scope of F4: the orchestrated training flow and a simulated clock; batch prediction (step 4.2) moves to F5

Date: 2026-11-24 · Step: F4 · Status: Active

- **Context**: the playbook puts two steps in F4: 4.1, an orchestrated training flow, and 4.2, a batch flow that scores each month with the champion. [D-008](#d-008) decided in F0 that the API is the only prediction path: a replayer sends each month's loans to the API, and no monthly batch scores them again. The API arrives in F5.
- **Decision**: F4 is step 4.1 plus a simulated clock, a command that moves the system forward month by month (publish, load and validate, version and, when due, retrain and promote). Step 4.2 moves to F5 as the replayer that calls the API and stores the predictions. F4 is delivered in two pull requests: (1) the flow and the orchestrator in docker compose, with their tests; (2) the clock, the retraining cadence and the alerts.
- **Alternatives considered**: (B) build the predictions table and score in process now, and switch to the API in F5: two prediction paths for a while, against [D-008](#d-008); (C) step 4.1 only, without the clock: a smaller pull request, but the system does not yet live through time.
- **Why**: it keeps [D-008](#d-008) (a single prediction path) and closes F4 with a system that moves through time and retrains without anyone touching it.
- **Consequences**: the tracking sheet marks 4.2 as replaced by the F5 replayer.

<a id="d-099"></a>
### D-099 Orchestrator: Prefect 3

Date: 2026-11-24 · Step: 4.1 · Status: Active

- **Context**: step 4.1 asks for a flow that runs on its own, with retries, a schedule, a record of every run and alerts on failure. Cron only gives the schedule.
- **Decision**: **Prefect 3**. Flows and tasks are plain Python functions with decorators; a server in docker compose keeps the history and the web interface; a worker runs our code.
- **Alternatives considered**: (B) Airflow 3: the industry standard and the most asked for in job offers, but four or five more services (API server, scheduler, DAG processor, triggerer, a database migration job), at least 4 GB of memory, an image of its own over 1 GB, and either access to the Docker socket (whoever controls it controls the machine) or a second Python environment inside its image; (C) Dagster: its "assets" fit the versioning of F2 well, but a steeper learning curve and few job offers; (D) cron and make: no retries, history or interface.
- **Why**: it covers everything step 4.1 asks for with little infrastructure, and a flow reads as Python, so the logic stays in `src/` and the flow only coordinates. The infrastructure Airflow would add (the numbers above) weighed in the choice.
- **Consequences**: two more services in compose (server and worker); see [D-103](#d-103) for how Prefect is installed.

<a id="d-100"></a>
### D-100 Tasks are cut where their result is stored; only identifiers travel between them; PD and LGD apart

Date: 2026-11-24 · Step: 4.1 · Status: Active (amended by [D-105](#d-105): the publish task left the flow)

- **Context**: a task is what Prefect retries, records and lets fail on its own. Every existing command already stores its result: `publish` (files), `ingest` (raw, validation, clean), `snapshot` (versioned training set), `train` (PD and LGD, registry, promotion).
- **Decision**: one task per stored result, with the PD and the LGD as separate tasks. Between tasks only identifiers travel (a month, a training set version, a registered version, the covered terms), never data. `retrain()` is split into `retrain_pd()` and `retrain_lgd()`; the LGD receives the terms the PD covers, as before.
- **Alternatives considered**: (A) four tasks, one per command: no change to `src/`, but a failure in the LGD retrains and registers the PD again; (C) about ten fine tasks: more detail, but it breaks transactions that are one on purpose (a month is validated and written to clean at once, [D-049](#d-049), [D-055](#d-055)) or forces data between tasks.
- **Why**: every cut matches something already persisted, so a retry is safe and cheap, and a failure of one model does not repeat the other.
- **Consequences**: the flow of PR 1 has four tasks (`load`, `version`, `train-pd`, `train-lgd`, [D-105](#d-105)). The retraining cadence (PR 2) decides when the last three run.

<a id="d-101"></a>
### D-101 Training is idempotent by a key kept in MLflow: model, training set version and code commit

Date: 2026-11-24 · Step: 4.1 · Status: Active

- **Context**: with automatic retries a task can run twice, and the second run may come after the first did half its work. Publishing, loading and versioning were already idempotent ([D-049](#d-049), [D-061](#d-061)). Training was not: running it again created new runs and registered another version of each model.
- **Decision**: every registered version carries the tags `training_set`, `commit` and `role` (`challenger` or `baseline`). Before training, the task looks for a registered challenger with the same model, training set and commit; if found, nothing is trained and the registered version is reused. A training that logged runs but never registered its model does not count: it is trained again, and the runs left behind are marked `FAILED` and `orphan`. The promotion is idempotent too: the verdict, its evidence and what it was taken against are written first (`promotion.decision`), then the alias moves, then `promotion.outcome` is set; calling it again returns the stored verdict, and a promotion that stopped after deciding is carried out without judging again. The baseline is registered before the challenger, so a registered challenger means everything it needs is registered.
- **Alternatives considered**: (B) Prefect's result cache on the task inputs: almost no code, but the truth would live in Prefect's database; if it were lost, or if someone ran `make train` without Prefect, models would be duplicated again; (C) accept duplicates and let the promotion reject identical models: the registry fills with copies and the playbook test "running again does not duplicate" fails.
- **Why**: the guarantee lives with the models and in `src/`, works the same with or without the orchestrator, and is tested by unit tests.
- **Consequences**: a change of code (a new commit) retrains on the same data, as it should: it is another procedure. Images carry their commit (`CREDIT_RISK_COMMIT`, passed by `make build` and CI), because the key needs it.

<a id="d-102"></a>
### D-102 Only transient failures are retried: 3 attempts after 10, 30 and 90 seconds

Date: 2026-11-24 · Step: 4.1 · Status: Active

- **Context**: a failure is either transient (Postgres or MLflow do not answer for a moment; trying again usually works) or permanent (a critical validation failure, a malformed delivery, a checksum that does not match: trying again gives the same error, later). Retrying a permanent failure only delays the alert and, in training, spends minutes of computing again.
- **Decision**: Prefect's `retry_condition_fn` lets each exception decide. Retried: `psycopg.OperationalError` and MLflow requests that got no answer, timed out or got a 5xx answer; 3 attempts after 10, 30 and 90 seconds. Anything else stops the flow at once, including an error nobody foresaw: a needless alert costs less than a blind retry. The list is in `credit_risk.flows.is_transient`, with its tests.
- **Alternatives considered**: (A) the same retries for everything: simplest, but a validation failure is repeated three times and the alert comes late; (C) no retries: honest, but a one-second network cut at night leaves the month unprocessed until someone relaunches.
- **Why**: the flow stops dead on bad data, as the playbook asks, and rides out short cuts without help.
- **Consequences**: the alert on failure is designed in PR 2.

<a id="d-103"></a>
### D-103 Prefect in the `train` group, accepting three version downgrades; server and worker from the `train` image

Date: 2026-11-24 · Step: 4.1 · Status: Active

- **Context**: Prefect 3.9.4 (the latest) was added to the `train` group in a trial. It brings 49 packages and forces three downgrades in the whole lock: FastAPI 0.165 to 0.150 (Prefect asks for `<0.151`; MLflow's server uses it now, and the API of F5 will be built on it), python-dateutil 4.0 to 2.9 (`<3`) and python-slugify 9.2.0 to 9.1.3. `pip-audit` on that lock found no known vulnerability.
- **Decision**: Prefect goes into the `train` group and the downgrades are accepted. The Prefect server and the worker run from our `train` image, like the MLflow server ([D-091](#d-091)); the server keeps its metadata in a database `prefect` of the project's Postgres, created at start-up if missing.
- **Alternatives considered**: (B) Prefect isolated in its official image, with a Docker worker that starts our `train` container for each task: our lock is untouched, but the worker needs the Docker socket, the flow calls containers instead of Python, and tests are slower; (C) two Python environments in one image, Prefect's and ours, with tasks calling commands: isolation without the socket, but two locks to keep in step.
- **Why**: minor downgrades with no known vulnerability, one environment, and the flow calls `src/` directly.
- **Consequences**: the API of F5 starts on FastAPI 0.150 until Prefect relaxes its limit; Dependabot will show when it does. The `train` image grows to 1,387 MB of its 1,500 MB budget (B5). B7 checks that `serve` cannot import Prefect.

<a id="d-104"></a>
### D-104 The load task catches up every delivered month up to the one asked

Date: 2026-11-24 · Step: 4.1 · Status: Active

- **Context**: the load task receives a month. It can load only that month, or also any earlier month that is missing or changed.
- **Decision**: it goes through every delivered month up to the one asked, oldest first. A month already loaded from the same files is skipped by its hash ([D-049](#d-049)); a corrected delivery is loaded again; a month that failed before is tried again, and if it fails again the flow stops before versioning. The history before T0 is loaded by the first run.
- **Alternatives considered**: (A) only the month asked: more direct, but a month that failed and was never relaunched leaves a gap, the next month loads anyway and the training set is built over the gap; the history before T0 needs loading apart.
- **Why**: a training set is never built over a gap or an old delivery, the silent error that costs most to find.
- **Consequences**: each run writes about 280 `unchanged` lines in `ops.ingest_log` (about 17,000 over the five simulated years) and spends a fraction of a second per month on hashes (measured: 0.2 seconds for 56 unchanged months).

<a id="d-105"></a>
### D-105 Publishing deliveries is not a task of the system's flow (D-043 kept)

Date: 2026-11-24 · Step: 4.1 (amends [D-100](#d-100)) · Status: Active

- **Context**: the first version of the flow had a `publish` task that called the simulator. T1.11 failed: [D-043](#d-043) says only the simulator opens the 2019 file and system code never imports the simulator.
- **Decision**: the system's flow has four tasks and starts from the deliveries that have arrived in the landing folder, as it would with a real provider. Publishing belongs to the simulated world: `make flow PERIOD=...` runs the simulator first, the clock of PR 2 will do the same, and the tests publish before running the flow. [D-043](#d-043) and T1.11 are unchanged.
- **Alternatives considered**: (B) keep five tasks and relax [D-043](#d-043) so that the flow, and only the flow, may import the simulator: more convenient, but the system would be tied to something that would not exist in production, and T1.11 would change.
- **Why**: it is what [D-043](#d-043) is for: if a real provider replaced the file, the simulator would be thrown away and the system's flow would not change.
- **Consequences**: [D-100](#d-100) amended (four tasks in the system); T16.7 and T16.10 changed wording (the test publishes; the failing deployment run fails in `load`).

<a id="d-106"></a>
### D-106 Retraining every quarter (January, April, July, October); every month is loaded

Date: 2026-11-24 · Step: 4.1 · Status: Active

- **Context**: the flow loads and validates every month. The cadence decides in which months it also versions a training set and retrains the PD and the LGD. Each month adds only one matured cohort (the 36-month loans listed 41 months before), so the training set grows little from one month to the next, and a full-scale retraining (up to about 500,000 loans and 50 Optuna trials) can take minutes. The simulation runs 60 months, 2014-01 to 2018-12.
- **Decision**: retrain in January, April, July and October (20 retrainings in the simulation). The cadence is a parameter of the flow and of the clock (`monthly`, `quarterly`, `yearly`; anything else is refused); `quarterly` is the default. A month that does not retrain runs only the `load` task. F6 adds retraining triggered by drift.
- **Alternatives considered**: (A) every month: the freshest, but each challenger is almost the champion, promotion rejects it as within the noise, and the registry fills with versions that add nothing; (C) every year, as in a bank's annual model review: the system would barely show its improvement cycle in five years, and a change in 2015 could take a year to be noticed; (D) none fixed, only when the monitoring of F6 asks: until F6 the clock would never retrain, and F4 would not show the whole cycle.
- **Why**: each challenger brings three new cohorts and a real chance of improving; compute and registry stay reasonable; new fields ([D-016](#d-016)) enter with three months of delay at most. A fixed calendar plus a trigger on evidence is the usual pattern: the calendar keeps a model from ever getting too old, the trigger reacts sooner when something changes.
- **Consequences**: `flows.retrains(period, cadence)`; the flow returns early, after `load`, in the other months (`"retrained": False` in its summary). Tests T17.1 and T17.6.

<a id="d-107"></a>
### D-107 The simulated clock: an "advance one month" flow with its state in `sim.clock`

Date: 2026-11-24 · Step: 4.1 · Status: Active

- **Context**: in production the calendar is real: on the first of each month the orchestrator runs the flow for the month that has just arrived. In the simulation something must say what "now" is, keep it, and move it. The clock belongs to the simulated world, like the simulator ([D-043](#d-043)): it publishes the next month's delivery and then runs the system's flow for that month.
- **Decision**: a flow `advance` (in `credit_risk/simulator/clock.py`) reads the last completed month from `sim.clock`, publishes the next one (the whole history on the first run, from 2014-01, [D-041](#d-041)), runs the system's flow for it as a subflow and only then writes the month as done. If anything fails the clock does not move, and the next `advance` tries the same month again: a month is never skipped nor done twice. A flow `replay` calls `advance` until a given month. Both are deployments served by a new compose service, `clock`; `advance` has an interval schedule (one simulated month every 10 real minutes), paused by default. `make advance` and `make replay TO=YYYY-MM` run them through the server; they replace `make flow` of PR 1. The table lives in a schema of its own, `sim`, that the system never reads.
- **Alternatives considered**: (A) only a replay command looping over months: simple and deterministic, but "now" is kept nowhere (after a failure in 2016-03 someone has to remember to start again there), and it does not use the orchestrator's scheduling, which the playbook asks for; (B) only a Prefect schedule moving one simulated month every N real minutes: shows periodic scheduling, but replaying five years takes hours, and tests and demos need a faster way.
- **Why**: the stored state means the clock never skips or repeats a month, and the same flow serves the scheduled demo and the fast replay.
- **Consequences**: `publish` takes `since`, so a month delivers only its own files. The worker no longer mounts `data/landing`: deliveries arrive in the shared volume through the clock. Tests T17.3 (no system module mentions `sim`), T17.4, T17.5, T17.8 and T17.9.

<a id="d-108"></a>
### D-108 Alerts recorded in `ops.alerts`; the channel that delivers them is chosen in F6

Date: 2026-11-24 · Step: 4.1 · Status: Active (the channel was chosen in [D-148](#d-148), 2026-11-26; [D-149](#d-149) adds four kinds)

- **Context**: an alert has two parts: recording the event (what, when, which month and task, which error) and getting it to a person (email, Slack, phone). Step 4.1 asks for an alert when a flow fails; a change of champion, by promotion or rollback, was until now a WARNING line in the log ([D-082](#d-082)).
- **Decision**: one table, `ops.alerts`, records four kinds of event: `flow_failed` (severity error, written by an `on_failure` hook of the system's flow, with the month, the failed task and the error), `promoted` (warning: model, new version, previous champion), `rejected` (info, with the failed rules) and `rolled_back` (warning, written by `python -m credit_risk.registry rollback`). A verdict on a version is recorded once however many times its month runs (unique index on kind, model and version for promotions and rejections). Grafana reads the table in F6 and sends the alerts through the channel chosen then, together with the drift alerts. Until then they are read with SQL or in the Prefect UI.
- **Alternatives considered**: (A) only logs and the Prefect UI: free, but nobody finds out without looking, and there is no record to query; (C) the table plus a webhook now (Slack, Discord or ntfy.sh): the alert really arrives from today, but needs a webhook kept as a secret, leaves two alert paths in F6, and the real sending cannot be tested in CI; (D) Prefect automations (rules on the server): native and without code of ours, but they only see what Prefect sees (not a promotion or a rollback), and their configuration lives on the server, not in the repository.
- **Why**: one record of events that everything writes and F6 reads; the channel is decided once, with Grafana, for failures, promotions and drift together.
- **Consequences**: module `credit_risk/alerts.py`; `registry.rollback` takes a `notify` callback. Tests T17.2 and T17.7.

<a id="d-109"></a>
### D-109 Scope of F5 and three pull requests: the API, the replayer, the published image

Date: 2026-11-24 · Step: F5 · Status: Active

- **Context**: the playbook puts two steps in F5: 5.1, the API, and 5.2, a published image with continuous delivery. [D-098](#d-098) moved here the old step 4.2: a replayer that sends each month's loans to the API ([D-008](#d-008)), with every prediction stored.
- **Decision**: F5 is delivered in three pull requests, in order: (1) the API and the `serving` tables; (2) the replayer, inside the simulated clock; (3) continuous delivery of the image.
- **Alternatives considered**: (B) two pull requests, the API and the replayer together: fewer reviews, but a very large first one; (C) one pull request: hard to review in depth.
- **Why**: each pull request has one goal and is reviewable, as in F3 and F4; the replayer builds on an API that is already reviewed.
- **Consequences**: the tracking sheet marks 4.2 as delivered by the second pull request.

<a id="d-110"></a>
### D-110 The API loads the champions from the MLflow registry by their alias

Date: 2026-11-24 · Step: 5.1 · Status: Active

- **Context**: the flow of F4 promotes models every quarter by moving the alias `champion` in MLflow. The API needs the champion PD and LGD. The model can travel inside the image or be fetched from the registry.
- **Decision**: the API asks the registry which versions the alias `champion` points to and loads them (`registry.load`, already tested in `serve` by B8). Every answer carries the registered versions it used.
- **Alternatives considered**: (A) the model inside the image: immutable and independent of MLflow, but every promotion needs a new image and a deployment, which breaks the automation of F4 and mixes the life cycle of the code with that of the model; (C) the registry with a local copy as fallback: more resilient, but more code and the risk of silently serving an old model.
- **Why**: a promotion reaches the API without touching the image; the registry is the only source of truth. Usual where models are retrained often.
- **Consequences**: the API depends on MLflow to start serving: until it has loaded the champions `/health` answers 503 ([D-111](#d-111) decides how it learns of new ones).

<a id="d-111"></a>
### D-111 A new champion reaches the API by a notice from the flow, with polling as the safety net

Date: 2026-11-24 · Step: 5.1 · Status: Active

- **Context**: in the simulation the clock promotes in month m and the replayer sends the loans of month m right after. If the API still used the old model, those predictions would carry the wrong one.
- **Decision**: after any change of champion the monthly flow calls `POST /admin/reload` (task `reload`, never retried, never failing the flow; a failure is a `reload_failed` alert). Every `API_RELOAD_SECONDS` (60 by default) a thread of the API also asks the registry whether an alias moved. The PD, the LGD and the buy rule are loaded first and swapped in one assignment; a request takes the set once, so it never mixes versions. A load that fails keeps the set in use and records a `model_load_failed` alert, once while the same failure repeats. One process per container, since the notice must reach the process that serves: the API scales by containers.
- **Alternatives considered**: (A) only at start: a restart after each promotion; (B) only polling: up to a minute with the old model, and a simulation that is not deterministic; (C) only the notice: if it is lost, the old model stays indefinitely.
- **Why**: the notice makes the simulation deterministic; polling covers a lost notice.
- **Consequences**: `credit_risk/api/champions.py`; two new alert kinds (migration `20261124180100`); the worker gets `API_URL` and `API_ADMIN_KEY`. Tests T18.8, T18.9 and T19.2.

<a id="d-112"></a>
### D-112 The API returns the risk, the expected return and whether it passes the buy threshold; the monthly cap stays with the investor

Date: 2026-11-24 · Step: 5.1 · Status: Active

- **Context**: the buy rule ([D-084](#d-084), [D-085](#d-085)) has a part without state, the expected return against a minimum, and a part with state, the cap of K notes a month in order of arrival.
- **Decision**: for each loan the API returns PD, LGD, EAD (the amount of the listing, `loan_amnt`), expected loss `PD x LGD x EAD` and its rate `PD x LGD` (problem.md, section 3), expected return, the minimum and whether the loan passes it, the four reasons ([D-083](#d-083)) and the versions. The monthly cap is applied by the investor, on the side of the replayer.
- **Alternatives considered**: (A) only the risk: a pure risk service, but the rule validated in F3 would live elsewhere and could drift from it; (C) the whole decision with the cap: an API with state, hard to scale and to test, mixing risk with portfolio management.
- **Why**: the usual split: the risk service scores and recommends, the portfolio manages the budget. The rule validated in F3 stays next to the models that justify it, and the API keeps no state.
- **Consequences**: the minimum has to be stored with the champions ([D-120](#d-120)).

<a id="d-113"></a>
### D-113 `serving.predictions`: one row per prediction, columns for what is filtered, jsonb for what is audited

Date: 2026-11-24 · Step: 5.1 · Status: Active

- **Context**: each prediction is stored to audit a decision years later ([D-083](#d-083)), to monitor drift and performance in F6 and to know which model made it. About two million rows in a full simulation.
- **Decision**: one row per prediction in the schema `serving`: loan id, listing month, versions of PD, LGD, buy rule and API, coverage, PD, LGD, EAD, expected loss and rate, expected return, minimum and verdict, base value, as columns; the four reasons, the 30 features the model saw, the SHAP contributions and the request as delivered, as jsonb. Checks in the table: PD and LGD between 0 and 1, and a covered loan has its whole risk while an uncovered one has none.
- **Alternatives considered**: (B) normalised in three tables: a strict schema, but about 60 million rows of contributions and joins everywhere; (C) only the outputs in the database and the inputs in Parquet files: a small database, but auditing crosses two stores and the two are not written in one transaction.
- **Why**: the usual inference log: fast queries for monitoring on columns, a complete audit in one row, and drift measured in F6 on the exact features the model saw, never recomputed.
- **Consequences**: migration `20261124180000`; about 5 to 8 GB for the whole simulation. Test T18.11.

<a id="d-114"></a>
### D-114 A loan is stored once per pair of models (unique key in the database)

Date: 2026-11-24 · Step: 5.1 · Status: Active

- **Context**: a month of the replay may be sent again after a failure, and a client may retry after a timeout. Scoring the same loan again after a change of champion is legitimate (problem.md, section 4).
- **Decision**: a unique constraint on (loan id, PD version, LGD version). A repeat is not written: the API answers the stored prediction, marked `stored_earlier`. A new champion writes a new row.
- **Alternatives considered**: (B) an `Idempotency-Key` header per request: standard in payments, but it depends on the client, and two different requests for the same loan and models would still duplicate; (C) one row per loan, overwritten: loses which model scored the loan when it was listed; (D) the replayer checks first: the guarantee depends on one client, and the simulated world would read system tables.
- **Why**: the guarantee lives where it cannot be skipped, the database, and fits deterministic models: same input and same models give the same prediction.
- **Consequences**: a second identical request has no prediction row of its own; its request row records it ([D-115](#d-115)). Test T18.6.

<a id="d-115"></a>
### D-115 Every request: a JSON log line and a row in `serving.requests`; rejected ones keep body and errors

Date: 2026-11-24 · Step: 5.1 · Status: Active

- **Context**: some requests produce no prediction: invalid input (422), refused keys (401, 403), a database that is down (503). How many there are and why is part of data quality (F6) and of debugging.
- **Decision**: every request writes one JSON line to standard output (request id, path, status, latency, client, versions; never a key nor a body). Every request to `/predict`, `/predict/batch` and `/admin/reload` also writes a row in `serving.requests` (id, time, endpoint, client, status, latency, loans, rejected, versions); only a rejected one keeps its body and its errors. Each prediction points to its request. `/health` is only logged.
- **Alternatives considered**: (A) only the log lines: standard for operations and free, but they cannot be queried with the predictions and containers rotate them away; (C) the body and answer of every request in a table: duplicates `serving.predictions` and doubles its size.
- **Why**: the log serves the operator at the moment; the table serves monitoring and the audit of what was refused. Free text of valid requests (the loan description) is kept only with its prediction.
- **Consequences**: tests T18.3, T18.11 and T18.12.

<a id="d-116"></a>
### D-116 The API takes listings as the provider delivers them and cleans them with the code of the monthly load

Date: 2026-11-24 · Step: 5.1 · Status: Active

- **Context**: a listing can arrive as the provider publishes it (text such as `" 36 months"`) or already clean (36). This decides whether the API reuses the cleaning of F2.
- **Decision**: a Pydantic model with the columns of the delivery contract as text (strict: a number instead of text is refused). The columns the features read (`features.INPUTS`) must be present, their value may be null; the rest are optional; unknown columns are refused. Then `cleaning.convert` with the rules of the contract and `features.build_features`, the functions of training. A value that does not fit its rule is a 422 with the column, the rule and the value.
- **Alternatives considered**: (B) clean, typed fields: a nicer API, but someone must clean first, so cleaning is duplicated or moved to the client, the skew [D-045](#d-045) and [D-008](#d-008) avoid; (C) a free dictionary checked only by pandera: no schema in the OpenAPI documentation and less clear errors.
- **Why**: one cleaning path for the batch load and for real time ([D-045](#d-045)); refusing unknown columns makes a silent change of the provider a visible error.
- **Consequences**: `cleaning.convert` returns the typed frame and the rows that fail each rule, used by `clean` (which stops) and by the API (which rejects only those loans). The month rules of pandera (volumes, history) stay in the monthly load. Tests T18.3 and T18.15.

<a id="d-117"></a>
### D-117 A batch answers each loan on its own; only a malformed batch is refused whole

Date: 2026-11-24 · Step: 5.1 · Status: Active

- **Context**: the batch exists so that the replay does not take hours ([D-008](#d-008)); conceptually it is many single requests together.
- **Decision**: `POST /predict/batch` answers 200 with one result per loan in the same order, each a prediction or its errors. Valid loans are scored and stored; invalid ones are recorded in `serving.requests`. Only a structural error refuses the whole batch with 422: not a list, empty, more than `API_MAX_BATCH` (1,000) loans, broken JSON.
- **Alternatives considered**: (A) all or nothing: simple and atomic, but one odd loan blocks the other 999 of its month; (C) 207 Multi-Status: as the decision, with a WebDAV status few clients expect.
- **Why**: each loan is independent, as in reality, and a batch gives exactly what the loans one by one give.
- **Consequences**: the client checks each item, not only the status. A batch of 1,000 takes about one second (T18.13). Test T18.4.

<a id="d-118"></a>
### D-118 API keys, one list per permission, several valid at once for rotation

Date: 2026-11-24 · Step: 5.1 · Status: Active (its rotation in AWS superseded by [D-190](#d-190): the keys are new in each session)

- **Context**: everything runs in docker compose today, but the API will reach AWS (F7), and `/admin/reload` changes the model in use.
- **Decision**: a key in the header `X-API-Key`. Two lists of `name:key` pairs from environment secrets: `API_KEYS_PREDICT` (the replayer) and `API_KEYS_ADMIN` (the flow). Keys of at least 32 characters, compared in constant time against every configured key; no key or a wrong one gives 401, a key of the other permission 403. `/health` and `/health/live` are open. Logs and `serving.requests` record the name, never the key. Rotation without downtime: add the new key, move the clients, remove the old one; in AWS, Secrets Manager rotates it on a schedule.
- **Alternatives considered**: (A) no authentication, trusting the compose network: anyone reaching the port could predict or reload; (C) OAuth2 with JWT: the most complete, but an identity server for two machine clients.
- **Why**: the usual choice between internal services; it separates the permission to reload, and moves to Secrets Manager without changing the code.
- **Consequences**: `credit_risk/api/settings.py`; development keys in `.env.example`. Test T18.5.

<a id="d-119"></a>
### D-119 FastAPI and uvicorn in the main dependencies, at the version Prefect allows

Date: 2026-11-24 · Step: 5.1 · Status: Active

- **Context**: one `uv.lock` for the project. Prefect requires FastAPI below 0.151 ([D-103](#d-103)), so the lock has FastAPI 0.150.0 (19 October 2026).
- **Decision**: FastAPI and uvicorn in the main dependencies (the `serve` image), at the version the lock allows. Also `psycopg[pool]` for the connection pool, and `httpx` in the `dev` group for the test client.
- **Alternatives considered**: (B) two locks, one for the API: FastAPI free of the cap, but scikit-learn or LightGBM could differ between training and serving, and a model saved with one version may predict differently or not load with another; (C) Prefect in an image and lock of its own: its worker runs training, so it needs the same libraries; it ends up as (B).
- **Why**: serving with exactly the libraries of training is worth more than the latest FastAPI; pip-audit and Dependabot watch for vulnerabilities, and an unfixed one in 0.150 reopens this decision.
- **Consequences**: the `serve` image grows a few MB (B5 keeps its 800 MB budget).

<a id="d-120"></a>
### D-120 The buy rule is registered in MLflow like a model, and chosen again when the champion pair changes

Date: 2026-11-24 · Step: 5.1 (consequence of [D-112](#d-112)) · Status: Partly superseded by [D-304](#d-304) (no minimum chosen on validation; the rule stays a registered, versioned artefact); in force until F7b PR 2 is merged

- **Context**: the minimum of the buy rule is chosen on validation with one pair of models ([D-084](#d-084), [D-096](#d-096)); until now only the business report of F3 computed it. PD and LGD are promoted apart, so a change of either invalidates it.
- **Decision**: a registered "model" `buy_rule` with its own alias `champion`: a small object with the minimum, the PD and LGD versions it was chosen with and the training set version, logged as a run with every required field ([D-079](#d-079); metric: realised net return on validation at that minimum, with its bootstrap interval). A flow task `buy-rule` chooses it again whenever the champion PD or LGD changed (a pair that already has a rule reuses it, [D-101](#d-101)) and records a `promoted` alert. The API serves the threshold only when the rule matches the pair it uses; otherwise "threshold not available", with the risk still served.
- **Alternatives considered**: (B) a tag on the PD version: nothing new, but it goes stale when only the LGD changes; (C) a fixed value in the configuration: it does not follow the models and contradicts [D-084](#d-084).
- **Why**: the rule is a versioned artefact like the models; for each prediction we know which rule decided it.
- **Consequences**: `credit_risk/buy_rule.py`; the flow has six tasks (`buy-rule` and `reload` after the LGD). A manual rollback leaves the threshold unavailable until the next retraining. Tests T18.10 and T19.1.

<a id="d-121"></a>
### D-121 A prediction is written before it is answered, in the same transaction

Date: 2026-11-24 · Step: 5.1 · Status: Active

- **Context**: [D-008](#d-008) says every prediction is stored. The write costs a few milliseconds.
- **Decision**: the API scores, writes the request and its predictions in one transaction, commits, and only then answers. If the database fails, 503 and no prediction. A batch is one transaction.
- **Alternatives considered**: (B) writing in the background after answering: slightly faster, and the API answers with the database down, but a crash loses predictions already given; (C) an external queue (Kafka, SQS) and a consumer: what very high volumes use, but one more service to run for our volume.
- **Why**: in credit, being able to prove what was predicted is worth more than a few milliseconds, and the latency stays far within the objective (T18.13).
- **Consequences**: the API is not ready while the database is down (`/health`). Test T18.7.

<a id="d-122"></a>
### D-122 Latency is measured under an open load of 20 requests a second; capacity is measured apart

Date: 2026-11-24 · Step: 5.1 (changes T18.13) · Status: Active

- **Context**: T18.13 as approved sent requests from 20 clients without pause for 60 seconds. One process of the API answers about 70 requests a second (about 14 ms of work each), so with 20 requests always queued each waits for the other 19: p95 364 ms. That measures saturation, not latency.
- **Decision**: T18.13 sends 20 requests a second at a fixed rate for 60 seconds (an open load, as listings arrive) and requires p95 below 200 ms. The capacity, answers a second with 20 clients that never pause, is measured after it and recorded, without a threshold.
- **Alternatives considered**: (B) keep 20 clients and run several API containers behind a load balancer (nginx): the original test passes and horizontal scaling shows, but more infrastructure now, and real scaling is decided in AWS (F7); (C) keep it and optimise further: one process would need under about 9 ms a request, with no guarantee.
- **Why**: the standard split of a load test: latency at a given load under capacity, capacity apart. 20 a second is more than a thousand times Lending Club's peak (about 40,000 listings a month in 2018, less than one a minute).
- **Consequences**: measured here: p95 30 ms at 20 a second; capacity 70 answers a second for one process; a batch of 1,000 in about one second ([E-044](errors.md#e-044), [E-045](errors.md#e-045)).

<a id="d-123"></a>
### D-123 The replayer is the simulated investor: a step of `advance`, after publishing a month and before the system's flow

Date: 2026-11-25 · Step: 4.2, moved to F5 by [D-098](#d-098) · Status: Active

- **Context**: [D-098](#d-098) replaced the batch prediction flow of step 4.2 by a replayer that sends each month to the API ([D-008](#d-008)). In reality the caller of the API is the investor, outside the system. A loan listed in month M must be decided by the champions that existed when it was listed, trained up to M-1, as T18.15 did.
- **Decision**: the replayer is part of the simulated world ([D-043](#d-043)), in `credit_risk.simulator.replayer`. `advance` publishes month M, then the investor sends M's listings to the API and buys, then the system's monthly flow runs (load, and in the cadence months, retraining). A month the investor completed is recorded in `sim.invested` and is not sent again when the clock repeats it after a failure of the system's flow: the investor already acted.
- **Alternatives considered**: (B) the simulated world, after the system's flow: in January, April, July and October the new champion would score loans listed before it existed, a timing error; (C) a task of the system's flow: the simplest, but the system would call itself in batch, which is the old 4.2 that [D-098](#d-098) replaced, and it mixes the investor with the system.
- **Why**: each month is decided with the models of its moment, and the system stays apart from its client.
- **Consequences**: `advance` needs the API up (in compose, `clock` depends on `api`). Tests T21.2, T21.3.

<a id="d-124"></a>
### D-124 The investor reports what it bought to the API (`POST /purchases`, `serving.purchases`)

Date: 2026-11-25 · Step: 4.2 (in F5) · Status: Active

- **Context**: the investor applies the monthly cap of [D-085](#d-085) ([D-112](#d-112)). F6 will watch the realised return of what was bought, and the system never reads `sim` (T17.3). The first recommendation was to keep the purchases in `sim` and let F6 recompute what the rule would buy from `serving.predictions`; rejected because it measures the policy, not the real orders.
- **Decision**: the investor reports its purchases to the API, `POST /purchases` with its predict key, and they are stored in `serving.purchases`. F6 measures on these.
- **Alternatives considered**: (A) only in `sim.purchases`, recomputed by F6: the system does not depend on its client, but it sees the policy, not the orders; in reality they part (a loan filled by others, a purchase skipped by hand, a failed order, no cash) and F6 would measure a portfolio that does not exist; (C) not stored: nothing to check.
- **Why**: logging the actions taken, not only the predictions, is how a system that decides is monitored. In our simulation both lists are equal because the replayer follows the rule exactly; the design is the one production needs.
- **Consequences**: one more endpoint, table and tests (T20). [D-126](#d-126), [D-128](#d-128) and [D-129](#d-129) settle what a purchase carries.

<a id="d-125"></a>
### D-125 The investor retries an API that does not answer, then stops the clock; a refused listing is not bought and is counted

Date: 2026-11-25 · Step: 4.2 (in F5) · Status: Active

- **Context**: two failures differ: the API or its database not answering (passing), and one listing refused with 422 inside a batch (a data problem; it should not happen with real data, cleaned as by the monthly load).
- **Decision**: no connection, a timeout or a 5xx answer is retried three times, after 10, 30 and 90 seconds, as [D-102](#d-102); then `advance` fails, the clock does not move and the month is repeated later. A refused listing is not bought, stays in `serving.requests` ([D-115](#d-115)) and is counted in the month's summary, and the month goes on. A refused purchase stops the month: it would be a bug.
- **Alternatives considered**: (B) no retries: simpler, but a one-second cut repeats the month; (C) go on: what fails is not bought and the month counts as done, losing purchases with no warning.
- **Why**: it survives short cuts, never loses or duplicates a month ([D-114](#d-114), [D-129](#d-129)), and one bad listing does not stop the clock.
- **Consequences**: a long outage of the API stops the clock, which is what we want to see. Test T21.4.

<a id="d-126"></a>
### D-126 Every answer carries a `prediction_id`; a purchase names only that id; exceptions to the rule are recorded, not refused

Date: 2026-11-25 · Step: 4.2 (in F5) · Status: Active

- **Context**: to attribute each dollar to the models behind it, a purchase must point to the answer it was decided on; a loan can have several predictions, one per pair of models ([D-114](#d-114)). A first proposal had the client send the versions of PD and LGD; it was rejected: a client should know nothing of models.
- **Decision**: every answer of `/predict` and `/predict/batch` carries its `prediction_id`. To buy, the investor sends that id, like the number of a quote. An unknown id refuses that purchase (422). A purchase that does not pass the threshold, has no threshold or is of an uncovered term is accepted and marked (`policy`: `passes`, `below_minimum`, `no_threshold`, `not_covered`).
- **Alternatives considered**: (B) only the loan id, linked to the last prediction before the purchase: if the investor decided on an earlier answer, F6 would credit the wrong model; (C) no checks: purchases of loans never scored.
- **Why**: the simplest client and an exact link to the model; exceptions are what F6 must see.
- **Consequences**: one more field in every answer. Tests T20.1, T20.3, T20.4.

<a id="d-127"></a>
### D-127 The investor starts the month after T0

Date: 2026-11-25 · Step: 4.2 (in F5) · Status: Active

- **Context**: the first `advance` publishes the history up to T0 (2014-01) and the flow trains the first champions there. Before that there is no model.
- **Decision**: a fixed rule: the investor sends nothing for the history or T0 itself, and starts the month after (2014-02).
- **Alternatives considered**: (B) start when the API has a champion, asking `/health`: if a champion vanished by a bug in 2016, the investor would stop buying with nobody noticing; (C) send the history too: models would score the loans they were trained on, a leak that would fill `serving.predictions` with false results for F6.
- **Why**: it is what happens in reality (one invests once the model exists) and matches T18.15. An API with no model in a later month is an error that stops `advance` ([D-125](#d-125)), never read as "no model yet".
- **Consequences**: test T21.2.

<a id="d-128"></a>
### D-128 A purchase carries its amount, in notes of 25 dollars, up to the loan's amount

Date: 2026-11-25 · Step: 4.2 (in F5) · Status: Active

- **Context**: Lending Club sold notes of 25 dollars, several of the same loan if wanted. Our investor buys one note per loan ([D-085](#d-085)). F6 needs the money behind each purchase.
- **Decision**: a purchase carries `amount`, a positive multiple of 25 that, with what the client already holds of that loan, does not exceed the loan's amount. The replayer always sends 25.
- **Alternatives considered**: (B) no amount, always 25: simpler, but the API would assume the investor's strategy.
- **Why**: as the platform works; F6 weighs each purchase by its money; a change of strategy (more notes on safer loans, if the buy rule of [D-097](#d-097) is revisited) changes only the replayer.
- **Consequences**: an amount check (T20.3). The 25 is the strategy of [D-085](#d-085), under which the minimum of [D-084](#d-084) and the comparison of [D-097](#d-097) were measured.

<a id="d-129"></a>
### D-129 The client's own order number makes a repeated purchase harmless and allows repurchases

Date: 2026-11-25 · Step: 4.2 (in F5) · Status: Active

- **Context**: a month repeated after a failure ([D-125](#d-125)) must not buy twice. A first proposal made a purchase unique per loan, then per client and loan; rejected because this forbids an investor to add to its share later, an unwanted restriction.
- **Decision**: every purchase carries the client's own order number (`order_id`, an idempotency key, as payment APIs use). The same order again returns the stored purchase (`stored_earlier`); the same number with another content is a conflict (409); a new order on the same loan adds to the share (a repurchase), up to the loan's amount. Unique (client, order number) in the database; the replayer's numbers are the month and the loan, so repeating a month gives the same numbers.
- **Alternatives considered**: (B) one purchase per client and loan: no repurchases; (C) no control, everything adds: repeating a month would duplicate purchases.
- **Why**: the standard pattern: repurchases allowed and a repeated request harmless.
- **Consequences**: the request is answered with 200 and a status per purchase (`created`, `stored_earlier`, `refused` with 409 or 422), as a batch ([D-117](#d-117)). Each request locks the client's order and its share of the loan until it commits, so two at once cannot both create an order or overfill a loan. Tests T20.2, T20.5.

<a id="d-130"></a>
### D-130 The images are published to GitHub Container Registry; ECR comes with AWS in F7

Date: 2026-11-25 · Step: 5.2 · Status: Active (its ECR part superseded by [D-185](#d-185): AWS pulls from GHCR)

- **Context**: continuous delivery keeps every version of the product as an image in a registry, so that any machine can run exactly that version. The registry has to be reachable from CI and, later, from AWS.
- **Decision**: GitHub Container Registry (`ghcr.io`), next to the repository. CI pushes with the token GitHub gives each run (`GITHUB_TOKEN`), so no secret is stored. Amazon ECR is added in F7 with Terraform, when there is somewhere in AWS to deploy.
- **Alternatives considered**: (B) ECR from now on: AWS credentials stored in GitHub and an account to pay for before anything runs there; (C) Docker Hub: another account and a stored token, and pull limits for anonymous users.
- **Why**: no secret, no cost, the package page shows the history of versions next to the code.
- **Consequences**: CI needs `packages: write` in one job ([D-133](#d-133)). F7 decides how the images reach ECR.

<a id="d-131"></a>
### D-131 Both application images, serve and train, are published; the test image stays in CI

Date: 2026-11-25 · Step: 5.2 · Status: Active

- **Context**: the Dockerfile has three targets: `serve` (the API), `train` (the monthly flow, training, the MLflow server) and `test` (unit tests against the installed package).
- **Decision**: each version publishes `credit-risk-serve` and `credit-risk-train`, from the same commit. `test` is only used inside CI.
- **Alternatives considered**: (B) only serve: the flow would still be built by hand wherever it runs, and could differ from the code that serves; (C) also test: space taken by an image nobody runs outside CI.
- **Why**: production runs both; publishing them together guarantees that a model is trained and served with the same code.
- **Consequences**: two packages in GHCR; the smoke test starts both ([D-134](#d-134)).

<a id="d-132"></a>
### D-132 Tags: the commit (`sha-abc1234`) and `main` on every merge, the version `X.Y.Z` on a release tag `vX.Y.Z`

Date: 2026-11-25 · Step: 5.2 · Status: Active

- **Context**: a tag is a name on an image in the registry; one image can carry several. The tags decide which version is deployed and how to go back.
- **Decision**: every merge to main publishes each image as `sha-` and the first 7 characters of its commit, a tag that is never rewritten, and moves `main` to it, so `main` always names the last good version. A git tag `vX.Y.Z` adds `X.Y.Z` to the image its commit already published from main; the tag must be the version of `pyproject.toml`, and a version is never rewritten either. Any other branch or a pull request publishes nothing. GHCR takes only lowercase names, so the owner is lowered.
- **Alternatives considered**: (B) only the commit: no readable version and no name for the latest one; (C) `latest` and the version on every merge: the tag no longer says which code is inside and going back is not reliable.
- **Why**: the commit makes deploying and rolling back unambiguous; versions mark the releases, decided by hand.
- **Consequences**: two details found while implementing (2026-11-25): a release builds nothing ([D-133](#d-133)) and fails if its commit has no published images; a commit tag that already holds another image stops the publication. Test T22.1.

<a id="d-133"></a>
### D-133 Images are published by a fifth CI job, after the four pass on main, without building again

Date: 2026-11-25 · Step: 5.2 · Status: Active

- **Context**: the rule of continuous delivery is to build once and publish the very artefact that was tested. Two pull requests green on their own can break main together; and building the same commit twice gives two images with different digests.
- **Decision**: CI runs again on main after a merge. The job `integration` keeps the images it built and tested (`docker save`, an artefact of the run kept one day); a fifth job, `publish`, needs the four jobs, loads those images and publishes them. On a release tag it takes the images the commit published from main. It is the only job allowed to write packages. Runs on main and on tags are never cancelled by a newer one: they wait their turn, so a publication is never cut halfway.
- **Alternatives considered**: (B) a separate workflow on every push to main, building again without waiting for the tests: what is published is not what was tested and a broken main is published; (C) by hand: no longer continuous delivery, and the control is already the merge.
- **Why**: what reaches the registry is byte for byte what passed the tests.
- **Consequences**: publishing waits for the whole of CI, a few minutes. The steps are a Python program (`ci/publish.py`) rehearsed on every pull request against a local registry (T22.4). Tests T22.2, T22.4.

<a id="d-134"></a>
### D-134 The smoke test asks the published images for a real prediction; `main` moves only if it passes

Date: 2026-11-25 · Step: 5.2 · Status: Active

- **Context**: the tests already passed, but only after publishing can one see that the image downloads from the registry, starts with its real configuration and answers.
- **Decision**: after pushing the commit tag, `publish` pulls each image back by its digest, checks it is the one tested, and runs `tests/smoke.py`: under a compose project of its own it starts Postgres, the MLflow server (train) and the API (serve), applies the migrations and registers made-up champions; it then requires the commit and version inside train, `/health` 200 and one `/predict` with PD, LGD and expected loss in range. Only then `main` (or the version) moves to those images, in the registry, without pushing again.
- **Alternatives considered**: (B) only that it starts (`/health/live`): an image missing a driver or with a wrong setting starts and fails with the first real request; (C) no smoke test: the registry itself is never checked, and step 5.2 asks for one.
- **Why**: it shows that what is published serves predictions; `main` never names an image that does not.
- **Consequences**: two or three more minutes. A failed image stays in the registry under its commit, to be looked at. On its first run the smoke test found that the API of compose could not reach the MLflow server ([E-048](errors.md#e-048)). Tests T22.3, T22.4.

<a id="d-135"></a>
### D-135 Trivy scans each image before it is published and blocks on HIGH or CRITICAL

Date: 2026-11-25 · Step: 5.2 · Status: Active (amended by [D-265](#d-265))

- **Context**: an image carries Debian, Python and some 150 libraries; vulnerabilities (CVE) are found in them every week. Trivy already scanned rebuilt images every Monday ([D-029](#d-029)).
- **Decision**: `publish` runs Trivy on the images it is about to publish; a HIGH or CRITICAL finding not listed in `.trivyignore.yaml` (each exception with its reason and expiry date) publishes nothing. The Monday scan now scans the `main` images pulled from GHCR instead of rebuilding them.
- **Alternatives considered**: (B) only the weekly scan: a vulnerable image can be published for up to six days unseen; (C) scan and only report: a warning that never blocks ends up ignored.
- **Why**: no image with a known serious flaw reaches the registry, and the exceptions already have their reasoned place.
- **Consequences**: about a minute more; a new CVE in an untouched library can block an unrelated change until the library is updated or an exception is written. Test T22.2.

<a id="d-136"></a>
### D-136 The published images are public

Date: 2026-11-25 · Step: 5.2 · Status: Active

- **Context**: each GHCR package has its own visibility. GitHub does not allow a public package to become private again.
- **Decision**: both packages are public: anyone can `docker pull` any version without an account. The visibility is switched by hand once per package, after the first publication (the token of CI cannot).
- **Alternatives considered**: (B) private: reversible, but anyone outside needs access granted to try the product, and AWS would need a stored token.
- **Why**: the code is already public and the images carry no data, models or keys: `.dockerignore` lets in only `src/`, `tests/` and four files, and B5 checks every image for secrets on every pull request. API keys arrive as variables when the container starts.
- **Consequences**: irreversible. The weekly scan ([D-135](#d-135)) logs in anyway, so it also works while the packages are private.
- **Update 2026-11-25**: the manual step was not needed. Published by a workflow of this public repository with its token, both packages were linked to the repository and took its visibility: after the first publication (`sha-ff1c554`) they already pulled without logging in, with the digests the publish job printed.

<a id="d-137"></a>
### D-137 Scope of F6 and three pull requests: drift and metrics, dashboard and alerts, triggered retraining

Date: 2026-11-25 · Step: 6.1 · Status: Active

- **Context**: F6 has three steps in the playbook: 6.1 drift and metrics, 6.2 dashboard and alerts (Grafana, thresholds calibrated on history, the channel of [D-108](#d-108), the LGD shift above 0.15 left open in F3), 6.3 retraining when a threshold is crossed.
- **Decision**: one pull request per step, in that order.
- **Alternatives considered**: (B) two pull requests, 6.1 with 6.3 and then 6.2: measuring and reacting together, but one large pull request with two subjects, and the trigger designed before its thresholds are calibrated; (C) one pull request for the phase: one review, too large to review properly.
- **Why**: small pull requests, each built on the previous one already merged; the thresholds calibrated in 6.2 are the ones the trigger of 6.3 uses.
- **Consequences**: the integration job is close to its limit ([E-052](errors.md#e-052)): every integration test of F6 is kept small. F8 (public interface, after F7) is kept in mind: demo-friendly dashboards, read-only access noted for later.

<a id="d-138"></a>
### D-138 The drift reference is the 12 months of listings before the champions' cutoff, renewed with each promotion

Date: 2026-11-26 · Step: 6.1 · Status: Active

- **Context**: drift compares each month with a reference taken as normal. The models train on matured cohorts only, listed at least 41 months before the cutoff ([D-040](#d-040)): a champion trained in January 2014 learned from loans of 2007 to 2010, and Lending Club changed a lot in those years.
- **Decision**: the reference of a pair of champions is the listings of the 12 months before its cutoff (the later training cutoff of its PD and its LGD): `cutoff - 12` to `cutoff - 1`. A new pair gets a new reference; earlier ones are kept as history.
- **Alternatives considered**: (A) the champion's training set, the usual choice: it would raise an alarm every month because of the 41-month lag, and an alarm that always rings is useless; (B) a fixed window, 2013: simple, but never renewed, so by 2017 everything drifts against 2013 even after several retrainings; (C) a rolling window of the 12 months before each month: sees sudden changes but adapts to slow ones, which are the ones that wear a model down.
- **Why**: recent data, tied to the models in service, renewed with each promotion; slow changes add up until a retraining.
- **Consequences**: the reference depends on the pair ([D-142](#d-142)). The comparison with the training set can be shown for information in 6.2, without alerting.

<a id="d-139"></a>
### D-139 Drift is measured with the PSI, bins from the reference and a bin for missing and new values; KS for information

Date: 2026-11-26 · Step: 6.1 · Status: Active

- **Context**: each month brings tens of thousands of listings. With samples that large a hypothesis test calls tiny, harmless changes significant.
- **Decision**: the population stability index (PSI) of each of the 30 features and of the PD, the LGD and the expected loss rate. Numeric variables are cut at the deciles of the reference (repeated cut points kept once); categorical ones have a bin per category of the reference and one for categories never seen; both have a bin for missing values. Every share is floored at 0.01% so that an empty bin never gives infinity. The share of missing values and the number of new values (new categories, or numbers outside the range of the reference) are stored apart. The Kolmogorov-Smirnov statistic is stored for information only, for numeric variables, against a fixed sample of 5,000 values of the reference.
- **Alternatives considered**: (B) KS and chi-squared tests: a clear statistical basis, but with our samples they would fire almost every month, a p-value says nothing of the size of a change, and 30 variables need a correction for multiple tests; (C) Wasserstein or Jensen-Shannon distances: no bins, but Wasserstein is in the units of each variable, so each would need its own threshold, and they are less known in credit.
- **Why**: the PSI is the standard of credit risk, measures the size of a change on shares (not on counts) and works the same for numeric and categorical variables. The usual thresholds (0.1 watch, 0.25 act) are a habit: 6.2 calibrates ours on history.
- **Consequences**: module `credit_risk/monitoring/drift.py`. Tests T23.1 to T23.6. The worked examples of the PSI used to decide are T23.1.

<a id="d-140"></a>
### D-140 Drift is computed with our own code, not with Evidently

Date: 2026-11-26 · Step: 6.1 · Status: Active

- **Context**: Evidently, the library of module 5 of the MLOps Zoomcamp, computes drift metrics and an HTML report from a reference and a current frame.
- **Decision**: our own module on polars, numpy and scipy (already installed through scikit-learn). No new dependency.
- **Alternatives considered**: (B) Evidently for everything: the course's tool and a name seen in job offers, with a free HTML report; but a large dependency whose API changed a lot between versions, pandas instead of polars, and its own way of binning and treating missing and new values, to be checked against [D-139](#d-139); (C) our code for what is stored and alerts, Evidently for a monthly HTML report: two computations of drift that can disagree, and the dependency comes in anyway.
- **Why**: the PSI is a few dozen lines and every detail of [D-139](#d-139) is ours to control and test; the dashboards are Grafana's (6.2).
- **Consequences**: no change to the lock ([D-103](#d-103) already cost three downgrades).

<a id="d-141"></a>
### D-141 What is watched is what the models received and answered (`serving.predictions`)

Date: 2026-11-26 · Step: 6.1 · Status: Active

- **Context**: each month there are two places to look: the provider's delivery (`clean.listings`) and what the models received, since every prediction stores its 30 features and its PD, LGD and expected loss ([D-113](#d-113)). In the simulation the investor sends every listing to the API, so today both hold the same loans; in production a client may send only part of them, or the API may compute a feature differently from training (training-serving skew).
- **Decision**: drift is measured on the features and predictions of `serving.predictions`, the first prediction of each loan listed in the month, per pair of models that answered. The reference is built with the same feature module on the months of [D-138](#d-138).
- **Alternatives considered**: (B) the delivery: does not depend on the API being used, but sees nothing of the API, and the quality of the delivery is already watched by the validation of F2 (missing values per column R4.6, volume R5); (C) both: separates "the world changed" from "our API fails", but twice the metrics and dashboards, identical in the simulation.
- **Why**: the delivery is already watched; what was missing is what goes into and comes out of the models, including skew.
- **Consequences**: a month with no predictions has no drift, and says so (T27.2). Adding the delivery later is the same computation on another frame. Predictions are measured only on the loans a model covers.

<a id="d-142"></a>
### D-142 The reference is scored by the flow with the API's own scoring; only its bins are kept

Date: 2026-11-26 · Step: 6.1 · Status: Active

- **Context**: the PSI of the predictions needs the predictions of the pair on the 12 months of its reference, loans that never went through the API: when a champion is chosen, those months are past. [D-008](#d-008) makes the API the single prediction path, and already allows rescoring the held portfolio when the champion changes.
- **Decision**: when a pair of champions has no reference, the flow builds it: the listings of the 12 months exactly as delivered (`raw.listings`), cleaned and scored by the same function as the API (`credit_risk.api.scoring.score`). Only the bins and their shares are stored, in `monitoring.reference`; nothing goes to `serving.predictions`. A task `reference` does it after training when the pair changed, and `monitor` does it for any pair that answered and has none (a rollback, [D-090](#d-090)). Written as the second exception to [D-008](#d-008): the reference is only compared, never used to decide.
- **Alternatives considered**: (B) sending the 12 months to the API: [D-008](#d-008) to the letter, but about 200,000 predictions nobody asked for, dated 2013, mixed with the real ones in every query (purchases, audit, dashboards), and training would depend on the API being up; (C) no reference predictions, the first month in service as reference: no extra work, but features and predictions would have different references, one month is noisy, and a first month already changed would be taken as normal.
- **Why**: the same code as the API, so no two implementations can disagree (T24.2), and the predictions table keeps only real decisions (T24.3).
- **Consequences**: [D-008](#d-008) gets an update. A reference is built once per pair (about 135,000 loans for 2013 with the real data).

<a id="d-143"></a>
### D-143 Early warning: the 12-month default rate of a cohort against PD x the first-year share of defaults

Date: 2026-11-26 · Step: 6.1 · Status: Active

- **Context**: drift says the loans changed, not whether the models are right, and the full label arrives 3 to 5 years late. [D-003](#d-003) chose the default rate within 12 months as early warning; the audit checked it can be computed and is known about 17 months after listing (12 months plus the charge-off lag). The PD is a lifetime probability, so it must be turned into "what we would expect to see at 12 months".
- **Decision**: in month M, the cohort listed in M - 17 is measured. A loan counts as an early default when it is bad and its first missed payment (the month after its last payment, or issue + 1 if it never paid) is no later than issue + 12, as known from the outcomes delivered by M. Expected = sum over its loans of PD x the share of the defaults that came in the first year, by term and grade, among the cohorts matured at the PD's cutoff ([D-040](#d-040)); a grade with fewer than 50 defaults takes the share of its term. Stored: observed and expected rates, the ratio and a 95% Wilson interval of the observed rate divided by the expected one, per term and per PD version that predicted the cohort; the AUC of the PD on the 12-month default for information.
- **Alternatives considered**: (B) the 12-month rate against that of the reference cohorts, without the model: simple, but cannot tell "the model is wrong" from "riskier loans arrive", which drift already says; (C) only the AUC on the 12-month default: needs no translation of the PD, but a model can rank well and be miscalibrated, which costs the investor money.
- **Why**: it accounts for the mix of loans and checks the level of the PD early; the AUC watches the ranking too.
- **Consequences**: assumes the timing of defaults is stable: in a crisis defaults come earlier and the ratio rises even if the lifetime total is the same, which is also worth knowing. Tests T25.1 to T25.4.

<a id="d-144"></a>
### D-144 A matured cohort is measured with the metrics of promotion, the LGD and the realised return

Date: 2026-11-26 · Step: 6.1 · Status: Active

- **Context**: a cohort is fully known when it matures, at term + 5 months, the rule of training ([D-040](#d-040)); measuring earlier is biased because defaults end before good loans. In the simulation the investor starts in 2014-02 and the simulation ends in 2018-12: about 18 matured cohorts of 36 months, and none of 60 months (the first would mature in 2019-07).
- **Decision**: in month M, the cohorts listed in M - 41 (36 months) and M - 65 (60 months) are measured, per pair of models that predicted them: AUC, Brier score and calibration error of the PD with the functions of promotion (`credit_risk.compare`), overall and by grade, on the loans with a final outcome delivered by M (the others counted as unresolved); the RMSE and the level (mean predicted minus mean observed) of the LGD on the defaults resolved at least 12 months before M ([D-017](#d-017)); and the realised return of what the investor bought, with the payments of `credit_risk.business`.
- **Alternatives considered**: (B) only AUC and calibration of the PD: the essentials, but nothing of the LGD or of the money, where F3 found the model did not beat the baseline ([D-097](#d-097)); (C) also the cohorts not yet matured: numbers sooner, but biased, exactly what [D-040](#d-040) avoids; the early warning is there for that.
- **Why**: comparable with the validation of the champion, reuses tested code, and measures what matters to the investor.
- **Consequences**: known limitation: the 60-month loans have only the early warning in the simulation. Tests T26.1 and T26.2.

<a id="d-145"></a>
### D-145 Monitoring is a task of the system's flow, every month, after loading and before training

Date: 2026-11-26 · Step: 6.1 · Status: Active

- **Context**: in a simulated month the clock publishes M, the investor scores its listings through the API, then the system's flow runs for M ([D-107](#d-107), [D-123](#d-123)): when the flow starts, the month's predictions are stored.
- **Decision**: a task `monitor` runs every month right after `load` and before any training: drift of M, early warning of M - 17, performance of the cohorts that matured. It replaces the month's rows in one transaction, so running the month again changes nothing; it is retried only on transient failures ([D-102](#d-102)). If it fails, the month fails, a `flow_failed` alert names the task and the clock does not move.
- **Alternatives considered**: (B) a separate flow after the system's: a monitoring failure would not stop training, but the trigger of 6.3 would see the drift of M a month late, and in production two schedules can overlap; (C) inside the API, on every request: nothing gained with monthly data, and work that is not the API's.
- **Why**: the order is guaranteed and the trigger of 6.3 can decide in the same month; a month not monitored is a month in which we do not know whether the models are right, so it must show and be retried.
- **Consequences**: the flow has two more tasks, `monitor` (every month) and `reference` (retraining months). T16.8 and T17.6 list them. Tests T27.2 to T27.5.

<a id="d-146"></a>
### D-146 One table per kind of measure, in a schema `monitoring`

Date: 2026-11-26 · Step: 6.1 · Status: Active

- **Context**: what is stored is what Grafana reads in 6.2 and the trigger in 6.3. The measures have different shapes: drift by month and variable, early warning by cohort, performance by cohort and segment, and the reference by pair and variable.
- **Decision**: schema `monitoring` with `reference`, `drift`, `early_warning` and `performance`, each with its own typed columns and checks (PSI never negative, interval ordered around the ratio, the month of evaluation tied to the cohort), and a unique key per month and model so that a month run again replaces its rows.
- **Alternatives considered**: (A) one long table (month, model, subject, metric, value): no migration for a new metric, but weak types, no checks, and every query filters by metric name; (C) MLflow metrics of a monitoring run per month: next to the models, but MLflow is for experiments, not time series, and Grafana does not read it well.
- **Why**: types and checks in the database, direct queries for dashboards and trigger, the criterion of [D-113](#d-113).
- **Consequences**: migration `20261126090000_create_monitoring.sql`; a new metric needs a migration ([D-048](#d-048)). Test T27.1.

<a id="d-147"></a>
### D-147 The rules that decide an alert run in Python in the monthly flow; Grafana shows and delivers

Date: 2026-11-26 · Step: 6.2 · Status: Active

- **Context**: 6.2 asks for dashboards and for alerts on calibrated thresholds. Someone has to compare each month's measures with the thresholds and decide that something is an alert; 6.3 will retrain on the same signals.
- **Decision**: the task `monitor`, after measuring the month, applies the rules of `credit_risk/monitoring/alerting.py` to what it measured, with the thresholds of a file in the repository, and writes the alerts to `ops.alerts` in the same transaction. Grafana does not decide anything: one provisioned rule finds the warnings and errors of `ops.alerts` of the last 7 days, one instance per alert, and sends each once (grouped by alert, no repeat, no "resolved" message). It looks every 10 seconds; each look is one small indexed query.
- **Alternatives considered**: (B) rules of Grafana on the `monitoring` tables: the standard way and no code of ours, but Grafana evaluates on real time, not on the simulated clock, the rules are hard to test, and 6.3 would have to repeat them in Python; (C) Prometheus and Alertmanager: the industry pair, but two more services for monthly data that is already in Postgres.
- **Why**: one place for the rules, tested like the rest, run inside the simulated clock; the trigger of 6.3 reads the same `ops.alerts`.
- **Consequences**: Grafana needs read access to `ops.alerts` only ([D-155](#d-155)). Tests T29 (rules), T30 (in the flow) and T32.4 (delivery once).

<a id="d-148"></a>
### D-148 Alerts are delivered by a Telegram bot; with no secrets Grafana starts with no channel

Date: 2026-11-26 · Step: 6.2 · Status: Active

- **Context**: [D-108](#d-108) left the channel for F6. A person must get the warnings and errors without opening Grafana.
- **Decision**: a Telegram bot made with BotFather; its token and the id of the chat go in `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` (local `.env`, never in git). `grafana/start.sh` writes the contact point of each channel that is set before Grafana starts, and deletes the ones that are not. With neither secret Grafana starts with no channel and the alerts are only shown. The tests use a webhook (`GRAFANA_WEBHOOK_URL`) to a receiver inside the test process.
- **Alternatives considered**: (B) Discord, one webhook as secret: simpler, but a second app to watch; (C) email by SMTP with an app password: universal, but a password of a personal account as secret and slower to notice; (D) no channel until F7, with AWS SNS: nothing to set up now, but 6.2 would not deliver anything.
- **Why**: free, reaches the phone at once, two secrets, and Grafana supports it natively.
- **Consequences**: CI never sends to Telegram. Tests T32.4 and T32.5. Error [E-058](errors.md#e-058) (old contact points kept in Grafana's volume).

<a id="d-149"></a>
### D-149 Alerts by layers: input drift never alerts, prediction drift and early warning are warnings, a real drop is an error

Date: 2026-11-26 · Step: 6.2 · Status: Active

- **Context**: 6.1 measures 30 variables, 3 predictions, the early warning and the real performance every month. An alert on each of them would ring all the time; the history before T0 shows input PSIs above 1 ([D-150](#d-150)).
- **Decision**: the drift of an input variable never alerts; the Data dashboard shows it, to explain. The drift of a prediction above its threshold is a `prediction_drift` warning; an early warning whose whole interval is above its threshold is an `early_warning` warning; a matured cohort clearly worse than validation, or with an LGD level error beyond its threshold, is a `performance_drop` error; a new LGD with a level correction beyond its threshold is an `lgd_level_shift` warning ([D-151](#d-151)). A value equal to its threshold does not alert. Every alert carries a `signal` (what was measured, on which models), and a unique index records each signal once per month. `info` alerts are only shown.
- **Alternatives considered**: (B) everything alerts: nothing missed, but the messages stop being read; (C) only results (early warning and performance): few messages, but the population change seen in the predictions would arrive 17 months late.
- **Why**: the severity follows how sure and how serious the signal is: a different population is worth a look, a worse model is a problem.
- **Consequences**: four more kinds in `ops.alerts` (migration `20261126130000_alerts_for_monitoring.sql`), ten in all. T17.2 changes (history in tests.md). Tests T29 and T30.

<a id="d-150"></a>
### D-150 Thresholds calibrated by a study of the history known at T0; 2014 to 2018 is their exam

Date: 2026-11-26 · Step: 6.2 · Status: Active

- **Context**: the playbook asks for thresholds calibrated on history and justified in writing. The first proposal was to calibrate on the whole simulation 2014 to 2018; it was rejected because it uses the future to set the thresholds of the past.
- **Decision**: a study (`credit_risk/monitoring/calibrate.py`) reads only what was known at T0 (up to 2013-12) and refuses anything later. With the pair of champions trained at T0 it measures, on the history its PD never saw, the drift of every month at each age of the reference, the early warning of every cohort, the performance of the last matured cohorts and the level correction of the LGD. The values come out of it by rules ([D-156](#d-156)) and are frozen; the simulation 2014 to 2018 is their exam (`make exam`), and a change after it is a new decision. Written up in `docs/thresholds.md`.
- **Alternatives considered**: standard values (PSI 0.1 and 0.25 of the literature): no study, but nothing says they fit these loans; the 99th percentile of each signal: automatic, but a percentile always fires 1% of the months and needs a long history; (B) calibrate on 2014-15 and examine on 2016-18: honest, but the thresholds would not exist for the first two years; (C) the whole simulation with the bias written down: more data, but the exam would be no exam.
- **Why**: the only choice that a real system could have made at T0, and that leaves a real exam.
- **Consequences**: the study takes about a minute; the exam takes hours, so it is a resumable command and its tests (T33) are data tests, not CI. Tests T33.1 to T33.4.

<a id="d-151"></a>
### D-151 A new LGD with a large level correction is promoted by the usual rules, with a warning

Date: 2026-11-26 · Step: 6.2 · Status: Active

- **Context**: F3 left open what to do when a retrained LGD needs a level correction ([D-094](#d-094)) above 0.15: a sign that the loss changed between training and validation.
- **Decision**: the promotion follows the usual rules; if the correction is beyond the threshold, an `lgd_level_shift` warning goes to `ops.alerts` (and Telegram), saying whether the version was promoted.
- **Alternatives considered**: (B) block the challenger even if it wins, until a person acts: safer, but the simulation would stop learning on a correction that is exactly what fixes the level; (C) ignore it: no new rule, but the change would only be seen by whoever opens the panel.
- **Why**: the correction is the remedy, not the illness: a person should know, but the rules already decide whether the model is better.
- **Consequences**: the flow reads the tag `level_shift` of the LGD run after the verdict. Test T29.5.

<a id="d-152"></a>
### D-152 Three linked dashboards: System, Data and Model, on the simulated time

Date: 2026-11-26 · Step: 6.2 · Status: Active

- **Context**: three different questions: does the system run, did the population change, are the models still right. F8 will need a dashboard to show.
- **Decision**: three dashboards linked to each other. System: months loaded, failed attempts, seconds per task, latency and answers of the API, latest alerts, training sets. Data: PSI of every input variable by month, one variable in detail (PSI, KS, missing and new values). Model: PSI of the predictions with their thresholds, the early warning by term, AUC with its interval, calibration and LGD level, realised return, by grade, and the champions. The time axis is the simulated month, not the real clock.
- **Alternatives considered**: (B) one long dashboard with folding rows: everything in one place, but slow and hard to show; (C) one technical (system and data) and one of business (performance and return): good for a manager, but mixes system and data, which answer different questions.
- **Why**: one question per dashboard; Model is the base of the F8 demo.
- **Consequences**: `grafana/dashboards/system.json`, `data.json`, `model.json`; the API panels read `serving.requests` of the last 7 days (real time). Test T32.1.

<a id="d-153"></a>
### D-153 Dashboards as Grafana JSON in the repository, provisioned; a test runs the SQL of every panel

Date: 2026-11-26 · Step: 6.2 · Status: Active

- **Context**: a dashboard made by hand in the interface is lost with the volume and is not reviewed. A column renamed by a migration breaks a panel silently.
- **Decision**: the dashboards are the JSON files of `grafana/dashboards`, loaded by Grafana's file provisioning when it starts (not editable in the interface). `credit_risk.monitoring.grafana.queries` takes out the SQL of every panel, and a test runs each one as the read-only role on the migrated database, checking the columns each panel expects.
- **Alternatives considered**: (B) written by Python with grafana-foundation-sdk: typed, but one more dependency and one more layer to learn; (C) Terraform's Grafana provider: the industrial way for many instances, but state to keep and much more setup for one local Grafana.
- **Why**: what Grafana runs is what is reviewed, and CI catches a broken panel.
- **Consequences**: a change of a dashboard is a change of its JSON. Tests T32.1 and T32.2.

<a id="d-154"></a>
### D-154 Every attempt of every task is recorded in `ops.task_runs`

Date: 2026-11-26 · Step: 6.2 · Status: Active

- **Context**: the System dashboard needs how long each task takes and which ones fail. Prefect keeps that in its own database.
- **Decision**: a decorator around each task function writes one row per attempt to `ops.task_runs`: month, flow, task, flow run, attempt, start, seconds, state (completed or failed) and the error. A failure to write it is logged and never fails the task.
- **Alternatives considered**: (B) Grafana reads Prefect's database: no code of ours, but its schema is internal and can change with any upgrade; (C) no flow data: simpler, but the System dashboard would show only the API.
- **Why**: our own table, with its migration and tests, does not break on a Prefect upgrade.
- **Consequences**: migration `20261126130100_create_task_runs.sql`; `reference_task` now takes the month. Tests T31.1 and T31.2.

<a id="d-155"></a>
### D-155 Grafana reads with a read-only role and asks for a login; no anonymous access until F8

Date: 2026-11-26 · Step: 6.2 · Status: Active

- **Context**: the user of the application can write and delete. Grafana only needs to read the tables of its panels.
- **Decision**: a role `grafana_reader`, created by a migration with no login, has SELECT on the tables of the dashboards only (`monitoring.*`, `ops.alerts`, `ops.task_runs`, `ops.training_sets`, `serving.requests`), read-only transactions by default and a statement timeout of 30 seconds. Its login and password come from `GRAFANA_DB_PASSWORD`, set by `make migrate`, so no password is in a migration. Grafana asks for the admin login; anonymous access and sign-up are off.
- **Alternatives considered**: (B) the user of the application: nothing to set up, but a panel could write or delete; (C) read-only and anonymous from now: ready for the demo, but data shown to anyone who reaches the port before F8 decides how to publish it.
- **Why**: least privilege; the public question is F8's.
- **Consequences**: migration `20261126130200_create_grafana_reader.sql`; `credit_risk.monitoring.grafana.set_login`. Tests T32.3 and T32.6.

<a id="d-156"></a>
### D-156 The values of the thresholds, by rules written before reading the study

Date: 2026-11-26 · Step: 6.2 · Status: Active

- **Context**: the study of [D-150](#d-150) gives tables, not values. The rules that turn them into values must be fixed before reading them, or the values are chosen to fit.
- **Decision**: PSI of a prediction: the smallest value of the grid 0.10, 0.15, 0.20, 0.25 that no month exceeded with a reference 0 to 2 months old (0.25 for the PD and the expected loss rate, 0.15 for the LGD). Early warning: the whole interval above 1.0, chosen knowing that on the history it fires on 2011-04 and on 7 of the last 8 cohorts (a real gap: the T0 model underestimates the early defaults of the newer cohorts). Performance: the margins of [D-093](#d-093), 0.01 on the AUC and on the calibration error. LGD level error and level correction: the first value of the grid 0.05, 0.10, 0.15, 0.20 above every correction seen (0.15). Each value is in `thresholds.toml` with its reason; loading refuses a missing value, a value out of range or a missing reason.
- **Alternatives considered** (early warning): above 1.1: on the history it fires on 6 of the last 8 cohorts and on 2009-11; above 1.2: it would never have fired before T0, so it would not see the gap that is known to exist.
- **Why**: rules first, values after; and a threshold that sees the problem we know about.
- **Consequences**: expect early warnings in the first months of the exam. `calibrate.propose` applies the rules; T33.3 checks the file against them. Tests T29.1 and T33.3.

<a id="d-157"></a>
### D-157 The study of the thresholds runs whole in CI, on the history of the clock tests with dates of its own

Date: 2026-11-26 · Step: 6.2 · Status: Active

- **Context**: [D-064](#d-064) asks CI to cover 90% of the lines each pull request changes. The study of [D-150](#d-150) (`credit_risk/monitoring/calibrate.py`, about 680 lines) needs the models trained at T0 and the months before T0, so only the data tests T33.1, T33.2 and T33.4 ran it, locally, on the real data; in CI only its rules (`propose`, T33.3) ran. PR #22 merged it left out of the coverage measure (option A below) while this was decided.
- **Decision**: (C) the whole study runs in CI. Its dates (T0, the first pseudo cutoff of the drift, the first of the LGD level, the last month of the exam) are no longer fixed in the code: they travel together as a `Calendar` that the study takes as a parameter, with the dates of the real data (`calibrate.REAL`) as the default, so `make calibrate` and its results do not change. Its command line takes the folder to write into (`--root`). At the end of the story of the clock tests (T17, which already trains a pair of models at 2012-01 and runs to 2012-06), T33.5 runs the study with T0 at 2012-01 and T33.6 runs the command line on a copy of `docs/thresholds.md`. No line is left out of the coverage: the `omit` of `pyproject.toml` and the `pragma: no cover` of `main` are gone.
- **Alternatives considered**: (A) leave `calibrate.py` out of the coverage measure, since its real check is the data tests: rejected, as leaving code out reads like hardcoding a way around the rule; (B) unit tests of its pure parts and `pragma: no cover` on the parts that read the database: marked lines are the same patch on a smaller scale.
- **Why**: the study writes the thresholds the system runs with, so a change that breaks it should fail where every other change fails, in CI, not hours later in `make test-data`. Reusing the clock story costs no new training: the models and the history are already there, and the study on about 360 loans takes seconds.
- **Consequences**: the dates of the made-up history are in `tests/integration/test_clock.py` (`STUDY`), next to the story that makes it. T33.5 checks the mechanics (no month after T0, every part has rows, two runs agree), not the values: on 15 loans a month they mean nothing. There chance alone gives a PSI of the PD of about 3, so the rules of `propose` refuse to choose a threshold, and T33.5 and T33.6 check that refusal (raising the loans of the made-up history was rejected: it would slow every clock and flow test and still not promise a PSI below 0.25); that the rules choose values of their grids is T33.3, on the real study, and the values are checked on the real data by T33.2 and T33.4.

<a id="d-158"></a>
### D-158 A fresh start with no champion yet is an `info`, recorded and never delivered; a champion lost after serving stays an error

Date: 2026-11-28 · Step: 6.2 · Status: Active

- **Context**: when the API starts it asks the registry for the champions ([D-110](#d-110)). On a fresh system none is registered until the first training, so every new exam and every `make up` on an empty database wrote a `model_load_failed` of severity error ("no champion: pd None, lgd None"), which Grafana delivers to Telegram ([D-148](#d-148), [D-149](#d-149)). Nothing is wrong in that state, and a channel that cries wolf teaches to ignore it.
- **Decision**: a new kind, `no_champion_yet`, of severity `info`. The API records it when it has never loaded a pair and the registry has no PD or no LGD champion, once for the whole wait (the PD registered before the LGD adds nothing). Every other failure to load stays `model_load_failed`, an error: a registry with no champion after the API served one, a registry out of reach, a model that does not load. A migration adds the kind to `ops.alerts`.
- **Alternatives considered**: (B) the same case as a `warning`: a smaller change, but it is still delivered on every fresh start; (C) leave it as it is: no work, a false error every fresh start, and F8 (the public demo) will start from empty more than once.
- **Why**: It says what the state is, the normal wait before the first training; if that training fails, its own `flow_failed` is already an error, so nothing is hidden.
- **Consequences**: the Alerts panel of Grafana shows it like any other row; T32.4 already checks that an `info` is never delivered. Tests T34.1 to T34.3.

<a id="d-159"></a>
### D-159 Engineered features: a closed list of seven candidates, each with a meaning an analyst can explain, written before measuring

Date: 2026-11-28 · Step: 6.2 (before 6.3) · Status: Active

- **Context**: the models received the 30 listing features as they come ([D-063](#d-063)), plus what the model learns inside (filling gaps, encoding, scaling); no feature had been built from them. The exam 2014 to 2018 showed the PD under-predicting more and more. Ratios a credit analyst uses could help in every cohort, not only the first, so they are tested now, before step 6.3, and to measure the exam before and after.
- **Decision**: (A) a closed list of seven candidates, written before anything was measured, the same for the PD and the LGD: the instalment recomputed by the amortisation formula, payment to income, loan to income, log of the income, revolving balance to income, the DTI with this loan's instalment added, and the sub grade as a number from 1 (A1) to 35 (G5). Each is computed from the 30 features only, so it is visible at listing. **They were chosen because each has a meaning that can be explained** to someone who is not a data scientist (how much of the monthly income the loan takes, how large it is for the borrower, how much card debt the borrower already carries), so whatever enters the model can be defended in words.
- **Alternatives considered**: (B) an automatic search over hundreds of products and ratios of the features, keeping the winners: high risk of winners by chance, and a winner such as "open accounts times the square of the FICO" explains nothing; (C) the list of A, open to new candidates after seeing the first results: the list would be shaped by the results it is meant to test.
- **Why**: these variables let the system explain its answers. A short list fixed in advance keeps the risk of winning by chance small, and every feature that enters keeps a business meaning for the model card, the explanations (F3) and the public demo (F8).
- **Consequences**: `credit_risk.features.CANDIDATES` and `CANDIDATE_SOURCES`; a ratio over an income missing, zero or negative is missing, never infinite. The instalment is rounded to cents, so one listing and a whole month give the same value ([E-068](errors.md#e-068)). The original `installment` stays out (funded amount leak, F3). Tests T35.1 and T35.2; the full explanation in [features.md](features.md).

<a id="d-160"></a>
### D-160 The candidates are chosen on the inner split of the training data and confirmed once on validation by the rule of D-075

Date: 2026-11-28 · Step: 6.2 (before 6.3) · Status: Active

- **Context**: choosing among seven candidates on validation would make validation part of the training: after many comparisons, one wins there by chance, and the same split would then judge it.
- **Decision**: (A) the choice is made inside the training split, on its inner split (the last six listing months of each term, [D-073](#d-073)), and the set chosen is then compared once on validation against today's procedure, by the rule of every decision of the project ([D-075](#d-075): the 95% paired bootstrap interval of the improvement above zero). If nothing was chosen, validation is not looked at.
- **Alternatives considered**: (B) each candidate tested on validation with a stricter interval (99.3%, Bonferroni for seven): validation chooses and judges at once, and so strict a bar probably lets nothing in; (C) backtesting at several cutoffs before T0, keeping what wins in most: the older cutoffs have few matured loans, and it multiplies the cost.
- **Why**: Selection and judgement use different rows, as hyperparameters already do ([D-073](#d-073)), and the final test is the same one every model passed.
- **Consequences**: `selection.inner_frame` and `selection.confirm`. T35.4 checks that no validation row reaches the selection and that only a target that chose something is confirmed; T35.5 checks the confirmation.

<a id="d-161"></a>
### D-161 Forward selection, for the PD and the LGD apart, with the whole procedure each time

Date: 2026-11-28 · Step: 6.2 (before 6.3) · Status: Active

- **Context**: several candidates carry the same information (payment to income and DTI after the loan both hold the instalment over the income), so adding every one that helps alone would add copies.
- **Decision**: (A) forward selection. From today's features, each candidate left is added in turn; the one that improves the score most enters (by the rule of [D-162](#d-162)) and the step repeats on top of it, until none passes. PD and LGD are selected apart, and each trial runs the whole procedure of its target, search of hyperparameters included ([D-067](#d-067) for the PD, [D-087](#d-087) for the LGD). The PD is scored by the AUC, the LGD by the RMSE.
- **Alternatives considered**: (B) each candidate measured alone on top of the 30, all that improve entering together: overlapping candidates enter together; (C) all seven or none, letting the regularisation switch off the useless ones: LightGBM has no such switch, and a weak candidate could sink a good one.
- **Why**: Once a candidate is in, its copy no longer improves anything, so it stays out; every step is kept, so the path of the choice can be read afterwards.
- **Consequences**: `selection.forward`. T35.3 checks it on made-up data: it takes the signal, leaves its noisier copy and the noise. A full run tries up to 28 sets per target, so `make features` takes long.

<a id="d-162"></a>
### D-162 A candidate passes a step if the 80% paired bootstrap interval of its improvement is above zero

Date: 2026-11-28 · Step: 6.2 (before 6.3) · Status: Active

- **Context**: the inner validation has a few thousand loans, so a small improvement can be noise. A step needs a bar that rejects noise but is not as strict as the final test, which comes next anyway.
- **Decision**: (A) a candidate passes a step if the 80% paired bootstrap interval of its improvement on the inner validation ([D-075](#d-075)'s bootstrap, 1,000 resamples, stratified for the PD) is above zero. Among those that pass, the one with the largest improvement enters. The final confirmation keeps 95%.
- **Alternatives considered**: (B) any improvement, however small: more noise enters, and the confirmation is more likely to reject the whole set; (C) a fixed minimum set by hand (+0.002 of AUC, −0.001 of RMSE): it ignores how noisy each comparison is.
- **Why**: A step only proposes; the 95% test on rows the selection never saw decides.
- **Consequences**: `selection.STEP_LEVEL`; `compare.paired_bootstrap` takes the level of its interval. T35.3 checks that the step's interval is the 80% one.

<a id="d-163"></a>
### D-163 The new features of the PD keep fixed directions, as those of D-080; the instalment and the LGD have none

Date: 2026-11-28 · Step: 6.2 (before 6.3) · Status: Active

- **Context**: the PD keeps the directions of [D-080](#d-080) (monotone constraints in LightGBM, signs checked and removed in the logistic regression, [D-092](#d-092)), so that a model can never say that a higher interest rate lowers the risk. New features need the same guard, or the model could learn a reversed relation from noise.
- **Decision**: (A) six candidates keep a direction in the PD: payment to income, loan to income, revolving balance to income, DTI after the loan and the sub grade number raise the risk; the log of the income lowers it. The instalment alone has no direction (a large instalment can go with a large income). The LGD keeps no directions, as before.
- **Alternatives considered**: (B) no direction rules for the new features: the data decide alone, and a reversed relation could enter; (C) the same rules in the LGD as well: the LGD has never had them, and its relations with these ratios are not clear.
- **Why**: The directions are the ones any analyst expects, and they keep the explanations of the model sensible.
- **Consequences**: `model.CANDIDATE_DIRECTIONS`, and `model.DIRECTIONS` (the base directions and those of the candidates) used by the sign checks and the monotone constraints. T35.6.

<a id="d-164"></a>
### D-164 The selection runs once, at T0; what it accepts is the second version of the features, fixed for every retraining

Date: 2026-11-28 · Step: 6.2 (before 6.3) · Status: Active

- **Context**: the system retrains every quarter ([D-106](#d-106)). Choosing the features again each time would change the inputs of the models from one version to the next, and the monitoring, the API and the model cards would follow a moving list.
- **Decision**: (A) the experiment runs once, on the training set at T0 (2014-01). The accepted candidates become `features.ENGINEERED`, part of `FEATURES` (the second version of the features), the same in training, in the API and in monitoring, for every retraining. Choosing again would be a new experiment and a new decision.
- **Alternatives considered**: (B) select again at every retraining: features could change every quarter, and the exam would take about ten hours more; (C) fixed at T0 and selected again every January, with its confirmation: the same moving list, once a year.
- **Why**: A fixed list keeps every version comparable and the system simple; the monitoring tells when the models drift.
- **Consequences**: `make features` runs it on the exam's database at T0 and writes `reports/features/selection.json` and the tables of [features.md](features.md); T35.7 checks that it reads nothing after T0, that it is reproducible, and that the published result is its own. If something is accepted, the threshold study is run again with the rules of [D-156](#d-156) and then the exam, to compare before and after. Result of the run at T0 (2026-11-28): nothing accepted (payment to income entered the selection of the PD, but its confirmation interval on validation, [-0.0002, +0.0104], touches zero), so `ENGINEERED` stays empty and nothing needs to run again.

<a id="d-165"></a>
### D-165 Retraining is mixed: the quarterly calendar stays, and an outcome alert in another month starts the flow out of turn

Date: 2026-11-28 · Step: 6.3 (amends [D-106](#d-106)) · Status: Active

- **Context**: the system retrains every quarter ([D-106](#d-106)) and, since 6.2, records alerts in `ops.alerts` ([D-147](#d-147)). The exam 2014 to 2018 showed the early warnings from cohort 2016-11 on, months before the next quarter, and nothing in the system reacted to them.
- **Decision**: (A) mixed. The quarterly retraining stays. In a month out of the calendar, an outcome alert of that month ([D-167](#d-167)) starts the same retraining, with the same promotion rules, if the rule of [D-172](#d-172) says so. A month that neither retrains by the calendar nor is triggered runs `load`, `monitor` and `trigger`.
- **Alternatives considered**: (B) only by the trigger, no calendar: without alerts the model never sees new data, and it can grow old without anyone noticing; (C) only the calendar, as today: the alerts reach a person with a written procedure and nothing reacts by itself.
- **Why**: The calendar keeps a model from ever getting too old; the trigger reacts sooner when the evidence says something changed. It is the usual pattern, already announced in [D-106](#d-106).
- **Consequences**: new task `trigger` in `flows.monthly`, run only out of the calendar; the summary of a month says why it retrained (`triggered`). Tests T36.5 to T36.7; T17.6 and T31.1 now expect `trigger` in the months out of the calendar.

<a id="d-166"></a>
### D-166 A triggered retraining also corrects the level of the PD with a factor on the odds, fitted on the first year of recent cohorts

Date: 2026-11-28 · Step: 6.3 · Status: Active

- **Context**: a PD learns only from matured loans, listed more than 41 months before. The exam showed that retraining alone does not fix the level: the models rank well but predict too few defaults, and the early warning sees it 17 months after listing. Retraining earlier, by itself, would learn from the same old cohorts.
- **Decision**: (A) retrain, then correct the level of the PD with one factor `c` that multiplies its odds of default, so that the first-year defaults it expects on recent cohorts (PD times the share of the defaults that come in the first year, as the early warning counts them, [D-143](#d-143)) are the ones observed. On the odds, every PD stays between 0 and 1 and the order of the loans, hence the AUC, does not change. It is the same idea as the level of the LGD ([D-094](#d-094)): the shape comes from training, the level from the newest outcomes known. The factor is the same as adding `log c` to the intercept of the Platt scaling ([D-076](#d-076)), so a corrected model is an ordinary model and the API, the explanations and rollback do not change.
- **Alternatives considered**: (B) only retrain: the procedure as always, out of turn; the exam shows that it does not fix the level; (C) retrain giving more weight to the newest matured cohorts: they are still 41 months old, the gain is small and it adds a parameter.
- **Why**: It uses the only fresh evidence the system has, the first year of recent cohorts, and it cannot spoil the ranking.
- **Consequences**: `credit_risk.level` (`fit`, `corrected`, `measure`); the factor and its interval are solved by bisection on `log c`; its 95% interval is the Wilson interval of the observed first-year rate ([D-143](#d-143)) turned into factors the same way. A corrected model keeps its factor in `params["level"]`, and factors multiply. Test T36.1.

<a id="d-167"></a>
### D-167 Only the outcome alerts start a retraining: an early warning or a drop of real performance

Date: 2026-11-28 · Step: 6.3 · Status: Active

- **Context**: three kinds of alert of 6.2 could start a retraining: the drift of the predictions (warning), the early warning (warning) and the drop of real performance (error) ([D-149](#d-149)).
- **Decision**: (A) only `early_warning` and `performance_drop` start it. The drift of the predictions is still recorded and delivered, but starts nothing.
- **Alternatives considered**: (B) the outcome alerts and the drift: the drift comes before there are any outcomes to correct with, so the retraining would find nothing to fix; (C) only the drop of real performance: matured cohorts only, so in the exam the first trigger would have come in 2017-07, a year and a half after the first early warning.
- **Why**: The factor is fitted on outcomes, so only alerts about outcomes can have something to correct.
- **Consequences**: `level.TRIGGERS`. Test T36.5.

<a id="d-168"></a>
### D-168 The level of the PD is corrected in every retraining, scheduled or triggered

Date: 2026-11-28 · Step: 6.3 · Status: Active

- **Context**: if only the triggered retrainings corrected the level, the next quarterly retraining would replace the corrected champion with a model that has the old level again.
- **Decision**: (A) every retraining, quarterly or triggered, fits the factor of the champion it leaves on the recent cohorts. The trigger only brings the retraining forward.
- **Alternatives considered**: (B) only in the triggered one: the quarterly one would remove the correction three months later; (C) triggered, and inherited by the quarterly ones until another trigger: a factor fitted on another model, which grows old.
- **Why**: Each model gets the factor measured on itself, with the newest cohorts.
- **Consequences**: new task `level` after `train-pd` in every retraining. Tests T36.4 and T36.6; T17.6 and T31.1 now expect `level` in the retraining months.

<a id="d-169"></a>
### D-169 The factor is fitted on the six newest cohorts whose first year is known, scored again by the model it corrects

Date: 2026-11-28 · Step: 6.3 · Status: Active

- **Context**: the first year of a cohort is known 17 months after listing ([D-143](#d-143)). The window must be recent, so that it follows a change, and large enough that the factor is not noise.
- **Decision**: (A) in the month `M` of the retraining, the cohorts listed from `M − 22` to `M − 17`, with what is known of their outcomes at `M`. The model being corrected scores those loans again from the features the API received (the first prediction of each loan); the ratios stored by the early warning are not used, because they belong to the version that scored the cohort at listing. Loans of a term the model does not cover are left out.
- **Alternatives considered**: (B) the 12 newest cohorts: a whole year averages out the seasons, but follows a change with twice the delay; (C) every cohort since the training cutoff: the most stable, but it grows to about two years and dilutes a recent change.
- **Why**: In the exam six cohorts are 7,000 to 45,000 loans each, enough for an error of the factor of about 1.5%.
- **Consequences**: `level.window`, `store.window_loans` and `sql/level_loans.sql`; the shares of first-year defaults are those known at the training cutoff of the model ([D-143](#d-143)). Test T36.2.

<a id="d-170"></a>
### D-170 The factor applies only if its 95% interval excludes 1; otherwise it is 1

Date: 2026-11-28 · Step: 6.3 · Status: Active

- **Context**: a factor measured on six cohorts always differs a little from 1; applying every one would move the level with the noise.
- **Decision**: (A) the factor applies only if its 95% interval excludes 1, up or down; otherwise it is 1 and no level version is registered.
- **Alternatives considered**: (B) always the estimate: every retraining moves the level, also with noise; (C) always half of the excess: prudent, but with a number chosen by hand.
- **Why**: The same rule as every decision of the project: act only on what is clear of the noise ([D-075](#d-075)).
- **Consequences**: `Fit.applies` and `Fit.factor`. Test T36.1.

<a id="d-171"></a>
### D-171 The retrained model is judged without the factor; the champion that comes out gets it as a new version, promoted by its own rule

Date: 2026-11-28 · Step: 6.3 · Status: Active

- **Context**: found while designing 6.3: the promotion rules (`registry.judge`) ask a challenger to beat the champion's AUC beyond the noise ([D-075](#d-075)). A factor does not change the AUC, so a corrected champion could never be promoted; and the calibration on validation, older than the window, would punish a factor that is right on the recent cohorts.
- **Decision**: (A) two steps. The retrained model is judged without the factor, by the usual rules. Then the champion that comes out (the new model, or the old champion if it was rejected) gets its factor; if it applies ([D-170](#d-170)), a new version is registered: the same model with the factor, tagged with its base version, its month, the factor, its interval and the cohorts. It is promoted by its own rule (the factor clear of the noise, and built on the current champion), with its evidence and its card in MLflow, and its promotion recorded in `ops.alerts` like any other.
- **Alternatives considered**: (B) the factor as a separate layer, versioned outside the model and applied by the API: the API, the registry and rollback all change; (C) change the rules, so that a corrected PD is promoted if it does not make the AUC worse: the rule is relaxed for every model, and the champion itself is never corrected.
- **Why**: The usual rules still choose the ranking; the level is a separate, documented and reversible step; rollback goes back to the version it corrects.
- **Consequences**: `level.update` and `registry.promote_level`; the role of a level version is `level`; its card says what it corrects and that segments and battery are those of its base version. Run again in the same month, it registers nothing twice ([D-101](#d-101)). Tests T36.3 and T36.4.

<a id="d-172"></a>
### D-172 An outcome alert starts a retraining only if the factor of the current champion is also out of the noise

Date: 2026-11-28 · Step: 6.3 (completes [D-165](#d-165)) · Status: Active

- **Context**: an alert measures the version that scored the cohort at listing, up to 17 months before (early warning) or 41 (performance). After a correction, the same alerts keep coming for up to 17 months about cohorts the new champion already corrects, and every one would start another retraining.
- **Decision**: (A) on an outcome alert, the factor of the current champion is measured on the window of the month ([D-169](#d-169)); the retraining starts only if its 95% interval excludes 1. Otherwise the alert is recorded and delivered as usual, and nothing retrains.
- **Alternatives considered**: (B) a fixed wait, no trigger in the two months after a retraining: a number chosen by hand, which leaves almost no gap with the quarterly calendar; (C) every alert triggers: in the exam the system would retrain every month from 2016-02 on, for a problem already corrected.
- **Why**: It asks the question that matters, whether the model in service still misses, with the same measure as the correction itself.
- **Consequences**: `level.trigger` and `Trigger.fires`; the summary of the month keeps the alerts, the champion and its factor. Test T36.5.

<a id="d-173"></a>
### D-173 After the exam, the level correction stays as it was designed and its result is recorded as it came

Date: 2026-11-29 · Step: 6.3 (after T36.8) · Status: Active

- **Context**: the exam 2014 to 2018 run again with 6.3 (T36.8) showed nine whole cycles of the trigger and 19 level versions, but a mixed level: the early-warning ratio of the cohorts 2016-11 to 2017-07 went from 1.38 to 1.07, and that of the cohorts 2015-08 to 2016-10 from 1.10 to 1.46. The window of the factor is 17 to 22 months old ([D-169](#d-169)); the first factors were fitted on the cohorts of 2014, which defaulted less than expected, and lowered the PD (0.74 and 0.64) just before the defaults rose. Over the 24 cohorts reached, the mean distance of the ratio from 1 went from 0.21 to 0.31.
- **Decision**: (A) keep the design of [D-165](#d-165) to [D-172](#d-172) and document the result in [level.md](level.md): the correction follows the level with a delay, helps while a trend lasts and hurts when it turns. Correcting only upwards is noted there as a candidate, not tested.
- **Alternatives considered**: (B) correct only upwards (a factor below 1 is not applied), out of prudence: it would have avoided the two factors below 1, but it is chosen with the exam in view, would need the exam again (about six hours) without being a clean test, and keeps the PD high when the risk really falls; (C) remove the level correction and keep only the trigger: the first exam already showed that retraining alone leaves the level of 2017 at ratios of 1.3 to 1.4.
- **Why**: The design was fixed before measuring, as the thresholds were ([D-150](#d-150)); a change chosen after seeing the exam would be fitted to it, and the exam could no longer judge it. The result and its explanation are worth more than a tuned number.
- **Consequences**: no change of code; [level.md](level.md) sections 2 and 3; the tracking sheet and README record step 6.3 as done in this pull request.

<a id="d-174"></a>
### D-174 The unit tests run once in each place: their coverage is joined with that of the integration tests in a job of its own, and the tests inside the image get a job of their own

Date: 2026-11-29 · Step: F7, before 7.1 (follows [E-070](errors.md#e-070)) · Status: Active

- **Context**: the job `integration` of CI reached its limit of 35 minutes on the push of PR #26 to main and was cancelled, so nothing was published ([E-070](errors.md#e-070)). Of those 35 minutes: 5.5 building the three images, 4 running the unit tests inside the test image, 1 starting compose, 6.5 running the unit tests again to measure the coverage of unit and integration tests together ([D-064](#d-064)), 18 the integration tests; the destructive tests did not start. The unit tests ran three times in each pull request: in the job `tests`, inside the image and again in `integration`. F7 will add an end to end test.
- **Decision**: (B) each run of the unit tests has one place. The job `tests` keeps its coverage data (`.coverage.unit`) and the job `integration` runs only the integration tests and keeps theirs (`.coverage.integration`); a new job `coverage (unit + integration)` waits for both, joins them with `coverage combine` (`make coverage`) and applies the two minimums of [D-064](#d-064) (85% of branches, `diff-cover` at 90%). The unit tests inside the image move to a new job, `image (unit tests on the installed package)`, in parallel. `publish` waits for the six jobs. `make check` runs everything in the same order as before, with `make coverage` before `make diff-cover`.
- **Alternatives considered**: (A) only the job `coverage`: saves 6.5 minutes, the job stays at about 29, still close to its limit; (C) raise the limit to 50 minutes: no work, but every pull request still waits more than 35 minutes and the cause keeps growing; (D) split the integration tests into parallel shards: the largest saving, but the tests, the images and the coverage must be shared out among them, too much for the present size.
- **Why**: It removes work done twice without losing any check, and leaves about ten minutes of margin for F7. The three runs keep their purpose: `tests` is fast feedback, `image` proves the installed package works without `src/`, and `coverage` measures what the two families cover together.
- **Consequences**: two new required checks, `image (unit tests on the installed package)` and `coverage (unit + integration)`, are added to the ruleset `protect-main` ([E-025](errors.md#e-025): the ruleset names jobs). T22.2 changes (six jobs) and T37.1 keeps the coverage rules from being lost. The wall time of a pull request does not grow: `coverage` takes about one minute after `integration`.

<a id="d-175"></a>
### D-175 Scope of F7: five pull requests, with step 7.2 in two (the base of the account, then the deployed system)

Date: 2026-11-29 · Step: F7 · Status: Active (the deployed system comes in two pull requests, so six in all: [D-193](#d-193))

- **Context**: the playbook has three steps in F7: 7.1 end to end and reproducibility, 7.2 cloud with infrastructure as code, 7.3 final documentation; 7.2 takes 7.1 as an input. Step 7.2 mixes two subjects: the base of the AWS account (Terraform state, budget and spending alerts, access of GitHub to AWS without stored keys, ECR) and the deployed system (database, API, MLflow, the monthly flow, Grafana, destroy and create again).
- **Decision**: (B) five pull requests, in this order: (1) CI back under its limit ([D-174](#d-174)); (2) step 7.1; (3) step 7.2, the base of the account; (4) step 7.2, the deployed system; (5) step 7.3.
- **Alternatives considered**: (A) one pull request per step: the playbook as it is, but the one of 7.2 would be very large and a fault of the base would appear only at the end; (C) 7.2 before 7.1: AWS sooner, but against the order of the playbook, deploying something whose reproducibility is not yet shown.
- **Why**: Spending is watched before anything that costs money exists, and each pull request has one goal, as in F5 and F6.
- **Consequences**: the tracking sheet lists 7.2 in two rows. AWS credentials are needed when the third pull request starts.

<a id="d-176"></a>
### D-176 The end to end test runs on a made-up world in every pull request, and the real file is followed up to T0 every week to reproduce the published results

Date: 2026-11-29 · Step: 7.1 · Status: Active (amended by [D-254](#d-254))

- **Context**: step 7.1 asks for two things: a test that starts the whole system, ingests, trains, predicts, monitors and queries the API; and a guide with which a clean clone gives the published model with the same metrics by following only the README. The second needs the real file (1.6 GB from Kaggle, with a token). Nothing followed the README from nothing: the story of the clock (T17) lives months on made-up data inside pytest, and T17.9 lives a real year only locally.
- **Decision**: (B) two levels. In every pull request, a job `e2e` runs on a fresh runner the commands of the README's block marked `e2e`, read from the README itself, on the made-up world ([D-177](#d-177)), and checks what the system left (T38.3); a unit test keeps the block to those commands (T38.4). Every Monday and by hand, the workflow `reproducibility.yml` runs on a fresh runner the block marked `repro`, with the real file up to T0, and compares the training set, the champions and every metric of every run, to 4 decimals, with `reports/reproducibility/t0.json` (T38.5). `publish` waits for `e2e` too.
- **Alternatives considered**: (A) only the made-up world in every pull request: cheap, but does not show that the real metrics come back; (C) only the weekly run on the real file: nothing added to pull requests, but a pull request that breaks the path is found days later; (D) only locally, like the data tests: nothing in CI, against the playbook, which asks for CI or a scheduled run, and nobody else could see it.
- **Why**: It covers the two criteria of the playbook: the system works together in every pull request, and a clean clone reproduces the metrics every week. Training is deterministic (Optuna seeded with a fixed number of trials, LightGBM with `deterministic=True` and fixed threads), so the comparison can be almost exact instead of within the noise.
- **Consequences**: the README's two blocks are the test: a change to the path that is not in the README fails. The job `e2e` takes about 4 minutes in parallel with the others and is a required check. A difference in the weekly run fails it and GitHub e-mails the owner, like the audit notebook. Measured on 2026-11-29 in the cloud machine: the made-up path 3 min 33 s, the real path up to T0 2.5 min after the download.

<a id="d-177"></a>
### D-177 The simulated world is configuration: source file, its hash and first month by environment variables, the real ones by default; the made-up source moves into the package

Date: 2026-11-29 · Step: 7.1 · Status: Active

- **Context**: to follow the README (`make up`, `make replay`), the services of compose must read a source file. The simulated world was fixed in the code (`World` in `simulator/clock.py`): the file of Kaggle, its hash and T0 2014-01. The integration tests went around it by calling the flows from pytest with a world of their own, made by `tests/synthetic_source.py`; a test that follows the README cannot.
- **Decision**: (A) three optional variables, `SIM_SOURCE`, `SIM_SOURCE_SHA256` and `SIM_T0`, read by `WorldSettings`; unset or empty, the world is the real one, so nothing changes. Another source gets a cache of its own. The made-up source and the valid rows move from `tests/` to `credit_risk.simulator.synthetic` and `credit_risk.simulator.rows`; `make synthetic` writes `data/raw/synthetic.csv.gz` (listings from June 2007 to June 2012, T0 2012-01) and points `.env` at it, and `make data` downloads nothing then.
- **Alternatives considered**: (B) a pytest test that drives compose but swaps the file and its hash behind it: no change to production code, but it is a shortcut and no longer follows the README; (C) a small sample of the real data in git: real data in every pull request, but reaching T0 needs history from 2007, several MB in git, and the fixed hash would need A anyway.
- **Why**: Configuration is what changes between environments (twelve-factor); it is the only option that tests exactly what another person would do, and F8 reuses it for a demo that starts from nothing in minutes.
- **Consequences**: production code has a made-up mode, but the hash is checked before anything is published, so worlds cannot be mixed by mistake (T38.1). Going back to the real file means emptying the three variables and starting from an empty database.

<a id="d-178"></a>
### D-178 The system lives in AWS on demand: one command creates it, another destroys it; only the base stays

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: in the cloud you pay for the hours a resource is on, not for its use. The managed system of [D-179](#d-179) costs about 0.15 to 0.25 USD an hour. The project has a new account of its own (2026-12-01) and aims for the lowest cost: the system is shown in interviews, and nothing should keep spending for ever.
- **Decision**: (B) on demand. `aws-up` creates the whole system and `aws-down` destroys it, leaving only the base (state bucket, trust in GitHub, budget), which costs cents a month. A check creates, tests and destroys it every week and by hand. When the job search ends, the last teardown of `bootstrap.sh` removes the base too.
- **Alternatives considered**: (A) always on: a fixed URL at any moment, but about 110 to 180 USD a month with nobody using it; (C) mixed, a small always-on part for the public demo: a fixed and cheap URL, but it designs the demo of F8 before its time.
- **Why**: Only the hours of use are paid, and "one command creates it, another destroys it" (the done-when of step 7.2) is tested for real instead of claimed. The always-on public part, if any, is decided in F8.
- **Consequences**: the free plan of the new account (no charge possible for 6 months, 160 USD of credits) covers everything: the estimate for the 6 months, building included, is 5 to 15 USD. There is no fixed URL between uses; a demo starts about 15 minutes after `aws-up`.

<a id="d-179"></a>
### D-179 The system runs on managed services: ECS Fargate for the containers, RDS for Postgres, a load balancer and S3 for the artifacts

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: the system is seven containers in docker compose (Postgres, MLflow, Prefect, its worker, the clock, the API, Grafana). AWS offers a virtual machine that runs the same compose, or managed services where AWS starts each container and runs Postgres.
- **Decision**: (B) ECS Fargate for the containers, RDS for Postgres, an application load balancer for the public URL, S3 for the artifacts of MLflow.
- **Alternatives considered**: (A) one EC2 machine with docker compose: almost nothing to change, the cheapest (0.05 to 0.10 USD an hour) and 3 to 5 minutes to create, but it is a laptop in the cloud, with Postgres unmanaged; (C) EKS: in demand, but its control plane alone costs about 0.10 USD an hour and Kubernetes is out of proportion for seven containers.
- **Why**: With credits and on-demand use ([D-178](#d-178)) the difference with A is cents a month, and B is the architecture companies run and interviews ask about.
- **Consequences**: more Terraform (network, roles, service discovery) in the second pull request of 7.2; about 15 minutes to create, RDS being the slowest. Forgetting it on costs about 5 USD a day, which [D-184](#d-184) caps.

<a id="d-180"></a>
### D-180 One region, Ireland (eu-west-1)

Date: 2026-12-01 · Step: 7.2 · Status: Superseded by [D-211](#d-211) (Stockholm, the region of the account)

- **Context**: everything in AWS lives in a region; prices and services differ between them, and the free plan has no cross-region features. Latency does not matter for a demo.
- **Decision**: (A) Ireland, `eu-west-1`, for everything.
- **Alternatives considered**: (B) Spain, `eu-south-2`: the closest, but about 5 to 10 % dearer and newer, with services and machine types arriving later; (C) North Virginia, `us-east-1`: the cheapest and first to get everything, but the system of a credit-risk project would sit outside the EU.
- **Why**: Cheap, complete, in the EU, and the default region of Europe in documentation and examples, so no surprises while writing the Terraform.
- **Consequences**: the role that applies can act only in Ireland; the global services (IAM, STS, Budgets) are the exception ([D-181](#d-181)).

<a id="d-181"></a>
### D-181 GitHub enters AWS with OpenID Connect and no stored key; plans are read-only, only main applies, and the workflows may be launched while building

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: Terraform needs credentials. The classic way is an access key: a user and a password that never expire, kept as a secret; if it leaks, anyone can spend in the account. With OpenID Connect, AWS trusts GitHub: each workflow run gets a signed token naming its repository and branch, traded for credentials that last one hour. That trust must exist before GitHub can use it, so it is created once from AWS CloudShell, the terminal of the console, already signed in.
- **Decision**: (C) OIDC, with two roles. `plan` reads only and any run of this repository may take it: plans of pull requests and the drift check. `apply` creates and destroys, only from runs of the branch `main` (manual runs and schedules of main). While building, the create and destroy workflows may also be launched by the AI agent, saying so each time and always destroying afterwards. The apply role can act only in Ireland, cannot touch the base, and can create roles only with a permissions boundary, so it cannot make itself an administrator.
- **Alternatives considered**: (A) the same OIDC, but the workflows are launched only by hand: as safe, slower to build with; (B) access keys of an IAM user stored as secrets: the simplest, but permanent keys, the anti-pattern, to be rotated and a risk for the bill.
- **Why**: No key exists anywhere, which is the current standard and an interview question, and building does not wait for someone to press each test.
- **Consequences**: the base is applied once by the owner as the root user from CloudShell (`infra/bootstrap/bootstrap.sh`), the only step done by hand, documented. GitHub needs the variable `AWS_ACCOUNT_ID` and the secret `BUDGET_ALERT_EMAIL`. No workflow holds a key of AWS and only the drift job asks for a token (T39.3).

<a id="d-182"></a>
### D-182 The infrastructure is written in Terraform

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: the playbook asks for Terraform or another tool of infrastructure as code: files that describe what must exist, and a tool that creates, changes or deletes what differs.
- **Decision**: (A) Terraform (1.17, AWS provider 6.73), run from images pinned by digest.
- **Alternatives considered**: (B) OpenTofu, the open fork of the Linux Foundation, written the same way, but far less present in job offers; (C) AWS CDK or CloudFormation, infrastructure in Python, but for AWS only and weaker in the market.
- **Why**: It is what offers ask for, it works with any cloud, and its BSL licence only limits building a product that competes with HashiCorp, which does not apply here. Moving to OpenTofu later is almost renaming the executable.
- **Consequences**: `terraform test` with a simulated provider checks what is planned without AWS (T39.2); tflint and Trivy check the code (T39.1).

<a id="d-183"></a>
### D-183 The Terraform states live in an S3 bucket of the account, versioned and encrypted, with the lock in S3 itself

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: Terraform records in its state which real resource each line of code is; without it, it cannot know what to create, change or destroy, and an `aws-down` would leave resources behind, spending. The state must be shared (every GitHub run is a new machine), locked (two runs must not write it at once) and protected (it holds the database password).
- **Decision**: (A) one bucket, `credit-risk-tfstate-<account>`: versioned, encrypted, never public, HTTPS only, old versions kept 90 days. Since Terraform 1.10, S3 also holds the lock (`use_lockfile`). The base creates it, with a local state on its first run that then moves into it.
- **Alternatives considered**: (B) S3 with a DynamoDB table for the lock: the classic pattern of tutorials, now deprecated by Terraform, one piece more for nothing; (C) HCP Terraform: HashiCorp keeps the state and runs Terraform, with a free tier, but another account and service, and control leaves AWS and GitHub; (D) the state in git: secrets in the repository and no lock, a common mistake.
- **Why**: The current standard, no deprecated pieces, no extra account, everything inside the AWS account.
- **Consequences**: the read-only plans run with `-lock=false`, since they cannot write the lock. Encryption uses the key of S3 instead of one of KMS (1 USD a month, nothing more protected here), an exception written next to the code for Trivy.

<a id="d-184"></a>
### D-184 Spending is watched by a budget that warns and by an expiry that destroys the system by itself

Date: 2026-12-01 · Step: 7.2 · Status: Active (amended by [D-218](#d-218): a build lasts 20 hours)

- **Context**: the free plan cannot charge, but the risk is burning the credits: a system forgotten on spends about 5 USD a day. After the free plan, it would be real money. A budget of AWS only warns, hours late; an expiry acts.
- **Decision**: (B) both. A budget of 10 USD a month, counted before credits (otherwise it would stay at zero and never warn), e-mailing at 25, 50 and 100 % of the actual cost and 100 % of the forecast. And, with the system (second pull request of 7.2), `aws-up` takes how many hours the system lives (4 by default, 12 at most), and a workflow destroys every hour what has expired.
- **Alternatives considered**: (A) only the budget: simple, but a forgotten system is noticed late and nothing stops; (C) B plus budget actions that cut permissions at the limit: stopping services really needs AWS Organizations, which the free plan lacks.
- **Why**: The budget warns and the expiry acts: forgetting costs a few hours, about 1 USD, without relying on memory. It is also a concrete answer to "how do you control the cost?", the interview question of step 7.2.
- **Consequences**: the address of the alerts is never in the repository: it is given to `bootstrap.sh` and kept as the GitHub secret `BUDGET_ALERT_EMAIL` for the drift check. Amended on 2026-12-12 by [D-218](#d-218): a session that builds the photo lasts 20 hours, set by `aws-golden`.

<a id="d-185"></a>
### D-185 AWS pulls the images straight from GitHub Container Registry; no copy in ECR

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: [D-130](#d-130) published the images to GHCR and left to F7 how they reach ECR, the registry of AWS. The images are public, published only after all of CI and Trivy, and named by commit.
- **Decision**: (B) ECS pulls the published images from GHCR. No ECR.
- **Alternatives considered**: (A) a copy in ECR, pushed by the job `publish` with OIDC: images inside AWS with their scan and access control, but every merge to main would depend on AWS, with a small permanent cost and a copy to keep in sync; (C) ECR as a pull-through cache of GHCR: for GHCR, AWS requires a GitHub token stored in Secrets Manager, a permanent secret and 0.40 USD a month, what OIDC avoids.
- **Why**: For an on-demand system with public images, ECR adds a copy, a cost and a coupling, and gains nothing. With private images, ECR would be the choice.
- **Consequences**: [D-130](#d-130) stays for GHCR; its ECR part is superseded. A deployment needs GitHub to answer.

<a id="d-186"></a>
### D-186 Every part of the system goes to AWS

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: the system is seven pieces in compose: Postgres, MLflow, the Prefect server, its worker, the clock, the API and Grafana. Some could stay outside AWS: training could run elsewhere and only serving go up, or the clock could advance the months from a laptop or a workflow.
- **Decision**: (A) all of them: RDS for Postgres and one ECS service for each of the other six.
- **Alternatives considered**: (B) only serving (API, MLflow, RDS): cheaper, but no retraining or monitoring in the cloud; (C) everything but the clock: the simulator outside AWS, driving the months from GitHub or a laptop.
- **Why**: The difference is cents per demo, and what an interview values is the whole cycle (ingest, train, serve, monitor) running by itself in the cloud.
- **Consequences**: six services and two one-off tasks (the migrations and the replay up to T0) in `infra/system/services.tf`.

<a id="d-187"></a>
### D-187 The containers live in private subnets and reach the internet through one NAT gateway

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: the containers need to go out to the internet (the images on GHCR, the APIs of AWS), but nobody on the internet should reach them. A container with a public address is reachable unless its security group says no; one in a private subnet has no address at all, and goes out through a NAT, which costs by the hour (about 0.05 USD) and by the GB.
- **Decision**: (B) private subnets for the tasks and others, with no way out, for the database; one NAT gateway in a public subnet; a gateway endpoint for S3, free, so that data and artifacts do not pass through the NAT. The load balancer is internal ([D-188](#d-188)).
- **Alternatives considered**: (A) public subnets with public addresses and no NAT: the cheapest, protected only by the security groups; (C) private subnets with a small EC2 machine as NAT: almost free, but a server to patch and keep.
- **Why**: Two layers of protection and the standard design in companies; since it exists only during a demo, it costs cents per session.
- **Consequences**: one NAT for the two zones, not one per zone as production would have: if its zone fails, the system loses its way out, acceptable for a demo. The NAT is what a task restarting in a loop would make expensive, hence the alarm of [D-197](#d-197).

<a id="d-188"></a>
### D-188 The system is reached through CloudFront, with HTTPS and a password in front of MLflow, Prefect and Grafana

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: MLflow and Prefect have no login of their own, and HTTPS needs a certificate, which needs a domain, or a service that brings its own.
- **Decision**: (B) four CloudFront distributions (API, MLflow, Prefect, Grafana), each with HTTPS on its free `*.cloudfront.net` address. They reach an internal load balancer through a VPC origin, so the load balancer has no public address, and each adds a header `X-Service` that the load balancer uses to choose the service. A CloudFront Function asks for a user and password on MLflow, Prefect and Grafana; it keeps only the SHA-256 of the expected header, not the password. The API keeps its keys ([D-118](#d-118)). Nothing is cached.
- **Alternatives considered**: (A) a public load balancer open only to the owner's address, over HTTP: free and simple, but unencrypted and only from one network; (C) a domain of its own, a certificate and Cognito: the most professional, about 15 USD a year and more work.
- **Why**: Encrypted, nothing exposed directly, and free. A domain fits F8 better, and moving from B to C is a small change.
- **Consequences**: the password is new in each session, in Parameter Store (`/credit-risk/web-password`), and the end of `aws-up` says where to find it. The addresses change with each session. A distribution takes some minutes to create and to delete.

<a id="d-189"></a>
### D-189 The real file is kept once in a data bucket that outlives the sessions, filled from GitHub

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: the system starts from the real Lending Club file (1.6 GB from Kaggle, with a token). Downloading it at every start would carry it through the NAT each time, put the token of Kaggle inside AWS, and make each demo depend on Kaggle answering.
- **Decision**: (C) a bucket `credit-risk-data-<account>`, its own Terraform stack (`infra/data`), never destroyed by `aws-down`. The workflow `aws-data`, by hand and once, creates it, uploads the file after checking its hash, and keeps beside it the prepared copy the clock reads. The token stays in GitHub. What a session writes goes under `sessions/`, deleted by the bucket after 2 days.
- **Alternatives considered**: (A) the made-up world: fast and with no secret, but its metrics mean nothing; (B) the real file from Kaggle at every start: the token in AWS, 1.6 GB through the NAT each time, and Kaggle needed on the day of the demo.
- **Why**: It shows the real results, starts fast, does not depend on Kaggle on the day, and the token never enters AWS.
- **Consequences**: about 4 cents a month while the project lives. The bucket cannot be destroyed by Terraform (`prevent_destroy`), so emptying it is a deliberate step of the last teardown.

<a id="d-190"></a>
### D-190 RDS keeps the database password; the other secrets are new in each session, in Parameter Store

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: the system needs the password of the database, the keys of the API ([D-118](#d-118)), those of Grafana and the web password ([D-188](#d-188)). [D-118](#d-118) planned that Secrets Manager would rotate the keys on a schedule; with sessions of a few hours, a schedule would never fire.
- **Decision**: (C) mixed. RDS creates and keeps the master password in Secrets Manager itself (`manage_master_user_password`), so it never passes through Terraform or GitHub. The other five are made by Terraform at each `aws-up` and kept as SecureString in Parameter Store, which is free. The tasks get them as references, never as values in their definition (T42.3).
- **Alternatives considered**: (A) everything in Parameter Store: free and simple, but the database password would pass through the Terraform state; (B) everything in Secrets Manager with scheduled rotation, as [D-118](#d-118) said: it needs a Lambda of its own that would never run.
- **Why**: The most sensitive secret never leaves AWS, the rest rotate at every start, and it costs cents.
- **Consequences**: supersedes the rotation part of [D-118](#d-118) in AWS: each session is a rotation. The other secrets are in the encrypted state while the session lives and disappear with it.

<a id="d-191"></a>
### D-191 A golden state of the system, lived once from 2014 to 2018, is restored at each start

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: a system started from T0 has little history to show: about 40 minutes of replay give three months. Living the five years from 2014 to 2018 takes about 6 hours.
- **Decision**: (C) live 2014 to 2018 once in AWS (about 6 hours, 2 to 3 USD), keep the dump of the database and the artifacts in the data bucket, and restore them at each `aws-up`. It comes in the second pull request of the deployed system ([D-193](#d-193)).
- **Alternatives considered**: (A) nothing kept, every session from T0: no fixed cost and reproducible, but little to show; (B) everything kept with a snapshot at each `aws-down`: carries on where it was left, but the state drifts between demos and the snapshot grows and is paid.
- **Why**: Each demo shows five years of the life of the system, always the same, for cents a month, and it can be made again identically.
- **Consequences**: until that pull request, `aws-up` starts from T0.

<a id="d-192"></a>
### D-192 The containers run on Fargate, x86, on demand

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: Fargate can run the tasks on normal capacity, on Spot (about half the price, but AWS can take a task back with two minutes of warning) or on ARM processors (Graviton, about 20 % cheaper).
- **Decision**: (A) normal Fargate, x86: about 0.31 USD an hour for the whole system, 1.25 USD for a demo of 4 hours.
- **Alternatives considered**: (B) Spot for everything: about 0.15 USD an hour, but a container can vanish in front of an interviewer; (C) ARM: cheaper and stable, but every image must also be built and tested for ARM.
- **Why**: The difference is cents per demo, and nothing should disappear during one.
- **Consequences**: the images stay as they are published (x86). The size of each task is in `infra/system/services.tf`; T42.4 checks normal Fargate on x86, and T42.8 that there is no Spot.

<a id="d-193"></a>
### D-193 The deployed system comes in two pull requests: first on and off from T0, then the golden state

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: [D-175](#d-175) planned one pull request for the deployed system. With the decisions above it holds the network, the database, six services, the web entry, the data bucket, the workflows of on, off and expiry, the kill switch and the golden state.
- **Decision**: (B) two pull requests: (2a) the system that starts from T0 and turns itself off; (2b) the golden state of [D-191](#d-191).
- **Alternatives considered**: (A) one pull request, as planned: huge to review, and nothing merges until everything works; (C) three: network and data, services and start, golden state; the first could not be tested alone.
- **Why**: Each pull request is reviewed properly, and the first already gives a useful system tested in AWS that does not depend on the restore.
- **Consequences**: F7 has six pull requests instead of the five of [D-175](#d-175).

<a id="d-194"></a>
### D-194 The files the clock and the worker share live in S3, through local mirrors

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: in compose the clock and the worker share a volume: the landing zone, the training sets, the reports of validation and the cache of the simulator. In AWS each task has its own disk, lost when it stops.
- **Decision**: (B) the code reads and writes through a store that is a local folder or an S3 prefix; in AWS it is the data bucket, under the session. The local paths do not change.
- **Alternatives considered**: (A) EFS, a shared disk: no change to the code, but one more piece, and the golden state would need to copy the disk; (C) both in the same task: free, but the disk is lost on a restart and it ties the simulator to the system.
- **Why**: It is how a company would build it, it keeps the golden state naturally, and it tells better the story of a data provider apart from the system.
- **Consequences**: five modules tested on local paths now also run on S3, checked against an S3 simulated in the integration tests (T40).

<a id="d-195"></a>
### D-195 Grafana runs from an image of the project, with its provisioning inside

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: compose mounts the dashboards, the data source and the alerts of Grafana as files. ECS has no files to mount.
- **Decision**: (A) an image of our own, `grafana/Dockerfile`, from the official one with the provisioning copied in, published to GHCR with the others and used by compose too.
- **Alternatives considered**: (B) the official image and a helper container that downloads the files from S3 at start: what runs is not a tested image; (C) configured through its API after starting, by Terraform or a script: needs a way in from GitHub.
- **Why**: What each pull request tests is exactly what is deployed, as with the API and training.
- **Consequences**: Trivy scans it like the others; three findings of the official image without a fix have dated exceptions. T41.

<a id="d-196"></a>
### D-196 The services find each other by private DNS names of Cloud Map

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: in compose a service reaches another by its name (`mlflow`, `prefect`). In ECS each task gets a new address when it starts.
- **Decision**: (B) a private namespace of Cloud Map, `credit-risk.local`, where each service registers its tasks; names live 10 seconds, so a restarted task is found quickly.
- **Alternatives considered**: (A) ECS Service Connect: a proxy in each task with retries and metrics, about 0.06 USD an hour more and a piece in the middle; (C) through the internal load balancer: nothing new, but MLflow, Prefect and Grafana would have to live under sub-paths.
- **Why**: The simplest and practically free; with one task per service, Service Connect costs 20 % more and adds nothing.
- **Consequences**: the names are `<service>.credit-risk.local`; the variables of the services point there.

<a id="d-197"></a>
### D-197 A kill switch inside AWS stops what costs if GitHub did not turn the system off, or if the NAT moves too much

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: [D-184](#d-184) turns the system off from GitHub, every hour. If GitHub fails (an outage, schedules disabled after 60 days without activity, a broken workflow), the system stays on until someone notices. A task restarting in a loop also spends, through the NAT, before its time is up.
- **Decision**: (C) a Lambda in the system stack that sets the services to zero and deletes the database, the load balancer, the NAT and its address, only for resources tagged `Stack=system`. It is called by EventBridge Scheduler an hour after the session should have ended (when it ends since [E-099](errors.md#e-099): GitHub runs the hourly turn-off only a few times a day), and by a CloudWatch alarm when the NAT moves more than 10 GiB in an hour.
- **Alternatives considered**: (A) only GitHub, hardened: one mechanism, and if it fails the system stays on; (B) GitHub plus the scheduled kill switch, without the alarm.
- **Why**: To spend more, GitHub and AWS would have to fail at once, and it is the only option that limits a loop of restarts, for almost no cost.
- **Consequences**: the base lets the apply role give roles to Lambda and Scheduler ([E-075](errors.md#e-075)). What the switch leaves costs nothing at rest and goes with the next `aws-down` or the hourly turn-off. The 10 GiB are a first guess, to calibrate with the real runs. T45.

<a id="d-198"></a>
### D-198 Grafana stays on 12.4; the major version 13 of Dependabot is closed for now

Date: 2026-12-01 · Step: 7.2 · Status: Superseded by [D-208](#d-208) (13.3.2 with only its Postgres plugin)

- **Context**: Dependabot proposed Grafana 13.3.2 in compose (PR #29). Scanned with Trivy, 13.3.2 still has the three vulnerabilities of 12.4.16 that have exceptions, and adds about twelve more in plugins it bundles and the project does not use.
- **Decision**: (A) close #29 and stay on 12.4.16; decide 13 when Dependabot proposes it on `grafana/Dockerfile`, the image of [D-195](#d-195).
- **Alternatives considered**: (B) merge it, moving the image to 13.3.2 with about twelve more exceptions; (C) 13.3.2 without the bundled plugins it does not use: fewer findings, but a new test to approve and more to maintain.
- **Why**: 13 fixes none of the findings and adds new ones; waiting costs nothing and avoids clashing with this pull request.
- **Consequences**: the exceptions of 12.4.16 keep their dates; when they expire, or when 13 comes on the Dockerfile, option C is the first to look at.

<a id="d-199"></a>
### D-199 The photo of the system lives up to 2018-10; the demo lives November and December live

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: [D-191](#d-191) keeps a golden state lived once from 2014 to 2018. The months the interviewer sees advance live after it; the photo had to stop somewhere. Measured in the cloud machine: about 6 minutes a month, 5 h 50 the whole exam.
- **Decision**: the photo reaches 2018-10, so the October retraining is inside it; the demo advances 2018-11 and 2018-12 live, about 5 to 10 minutes each (to be measured in AWS, T47.3).
- **Alternatives considered**: the photo at 2018-12, with nothing left to show live; at an earlier month, with more waiting in front of the interviewer.
- **Why**: Two live months show the system working without long waits.
- **Consequences**: the pointer moves only to a photo of 2018-10 (T46.8).

<a id="d-200"></a>
### D-200 The databases of the photo are a pg_dump in the data bucket, restored by a one-off task at each start

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: the photo must hold the three databases of the system (its own, MLflow's and Prefect's) and come back in a new RDS at each start.
- **Decision**: (B) `pg_dump` in the custom format, without owners, of each database into the data bucket, with its hash; a one-off task of the train image restores them with `pg_restore` at `aws-up`. The tools come from the official Postgres image of the same major version (T46.5).
- **Alternatives considered**: (A) an RDS snapshot: restoring creates a new instance, outside Terraform's plan, and snapshots cost while kept; (C) replaying the five years at each start: hours.
- **Why**: Portable, cheap to keep, and tested locally against Postgres (T46.1, T46.2).
- **Consequences**: the role Grafana reads with belongs to the server, not to a database, so the restore creates it before the dumps ([E-080](errors.md#e-080)). If the restore takes more than 30 minutes in AWS (T47.2), this is discussed again.

<a id="d-201"></a>
### D-201 The files of the photo are read-only under golden/; each session gets a copy made by S3 in its own folder

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: the files of a session (landing, training sets, MLflow artefacts) live in `sessions/<session>/`, which expires after 2 days ([D-189](#d-189)). MLflow stores its artefact addresses as `mlflow-artifacts:/`, relative to the destination of the server, so they do not depend on the folder.
- **Decision**: (A) the photo's files live under `golden/<version>/files/`; each start copies them, by S3 itself, into the folder of its session. Only the task that restores a photo can read it, and only the task that saves one can write it; no service reaches `golden/` (T46.4).
- **Alternatives considered**: (B) the services read the photo in place: a running system could change it.
- **Why**: The photo cannot be damaged by a session, and the copy costs nothing (it never leaves S3).
- **Consequences**: each session's copy expires with its folder.

<a id="d-202"></a>
### D-202 The photo is built in five chunks of a year, each a session of its own

Date: 2026-12-01 · Step: 7.2 · Status: Superseded by [D-214](#d-214) (from 2016 a year did not fit in the 135 minutes of a chunk)

- **Context**: GitHub stops a job after 6 hours, and living 2014-01 to 2018-10 takes about that long in the cloud machine, more in AWS.
- **Decision**: (B) one workflow, `aws-golden`, with five chained jobs, one per year: each turns a session on through the same path as `aws-up`, restores the photo of the one before (the first starts from T0), replays its year, saves its photo and is destroyed. The only new piece is the save.
- **Alternatives considered**: (A) one long session outside GitHub (a task in AWS that drives itself): a second path to keep; (C) a self-hosted runner: something always on.
- **Why**: Reuses the tested path, and a chunk that fails costs one year, not five.
- **Consequences**: every step of a session has a time limit, and all of them, the destroy included, fit in the job (T46.7). A chunk asks for 6 hours, the most its job can last.

<a id="d-203"></a>
### D-203 Photos are versions with a manifest; a pointer moves to a new one only after the whole build, and the last two are kept

Date: 2026-12-01 · Step: 7.2 · Status: Active (amended by [D-220](#d-220): no second attempt; a failed build is resumed in a new run)

- **Context**: a build can fail halfway, and a demo must never start from half a photo.
- **Decision**: (B) each build writes `golden/<version>/` with a manifest written last (commit, month, hash of each dump, size of each file); `golden/current.json` points to the photo the demos use and moves only after the whole build ended well; the current photo and the one before are kept; builds are started by hand. The summary of `aws-up` shows the photo, its commit and its age, and the migrations the photo lacks are applied on top.
- **Alternatives considered**: (A) one fixed folder, overwritten: a failed build breaks the demos; (C) rebuilt by itself on every change of main: hours of AWS that nobody asked for.
- **Why**: A failed build never touches what the demos use, and costs only when it is launched on purpose.
- **Consequences**: the version is the run's id, so "Re-run failed jobs" continues the same build (amended by [D-220](#d-220): a second attempt is refused, and a failed build goes on in a new run that resumes it). `aws-golden` asks for the word `build` and refuses to build again for the commit of the current photo unless forced (T46.9).

<a id="d-204"></a>
### D-204 aws-up starts from the current photo by default, or from T0

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: a demo starts from the photo; developing and checking the system still needs the start from T0 of PR 2a.
- **Decision**: (B) `aws-up` has an input `start`: `golden` (default) restores the current photo; `t0` replays up to T0 as before. With `golden` and no whole photo, it fails before writing the end of the session, so nothing is created.
- **Alternatives considered**: (A) only from the photo; (C) two workflows.
- **Why**: One workflow, and the old path stays tested.
- **Consequences**: T46.6.

<a id="d-205"></a>
### D-205 While a photo is built, the clock has 4 vCPU and 8 GB

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: in ECS the clock runs the monthly flow, training included ([E-056](errors.md#e-056)), with 1 vCPU. The training uses 4 threads (`THREADS = 4`) and 50 trials, and the times measured (about 70 minutes a year) are from a machine with 4 cores. With 1 vCPU a year would take 2.5 to 4.5 hours, more than the 140 minutes a chunk gives the replay.
- **Decision**: (A) while a photo is built (a session that saves one), the clock has 4 vCPU and 8 GB; the demos keep 1 vCPU and 3 GB.
- **Alternatives considered**: (B) 4 vCPU always, demos included: faster live months, about 0.14 USD an hour more in every demo; (C) keep 1 vCPU and measure first: if it does not fit, chunks paid for nothing.
- **Why**: The build costs about 0.14 USD an hour more but ends sooner, and every hour saved of the whole system (about 0.31 USD) pays for it; the demos cost the same.
- **Consequences**: T42.8 allows that size only in a build, and T46.4 checks it. T47.3 measures a live month with 1 vCPU, which decides whether the demos need more. Since [D-214](#d-214) there are no chunks: the clock keeps this size for the whole session that builds, and the database is bigger too ([D-215](#d-215)).

<a id="d-206"></a>
### D-206 Each chunk of a build saves its own version of the photo

Date: 2026-12-01 · Step: 7.2 · Status: Superseded by [D-216](#d-216) (no more chunks; checkpoints instead)

- **Context**: in [D-203](#d-203) the five chunks saved into the same version: each restored the photo of the one before and overwrote it. A save starts by deleting the manifest, so a save cut halfway would leave neither the photo before nor its own whole, and the build would start again from 2014 (about 7 USD lost).
- **Decision**: (B) chunks 1 to 4 save `v<run>-1` to `v<run>-4`, the last one `v<run>`. Each chunk reads only the photo of the one before and writes only its own, and IAM enforces it. Pruning keeps the current photo and the newest other of 2018-10, and deletes the chunks and the remains of failed builds.
- **Alternatives considered**: (A) one version for all: simpler, but a cut save costs the whole build.
- **Why**: A cut save never breaks anything, and running the failed chunk again continues from the one before.
- **Consequences**: the chunk photos take a few GB until the next successful build prunes them (cents a month). T46.7, T46.8.

<a id="d-207"></a>
### D-207 Every session checks the quota of Fargate of the account before creating anything

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: AWS limits the vCPU of Fargate an account may run at once, and new accounts sometimes get a low limit. A chunk of a build runs up to about 8 vCPU at once (the services with the clock of [D-205](#d-205), and a one-off task), a demo about 5. With a lower quota the clock never starts, the wait fails after 20 minutes, and the session is paid for nothing; a build could never end.
- **Decision**: (A) before writing the end of the session, a step reads the quota (Service Quotas, read only; AWS's default when it was never changed) and refuses below 8 vCPU for a chunk and 5 for a demo, saying how to ask for more.
- **Alternatives considered**: (B) only a note in the README to check it before the first build.
- **Why**: A second per start turns a paid failure into a free refusal.
- **Consequences**: T46.11 checks the step and, in Terraform, that each kind of session fits in its number. Raising the quota is free and asked once in Service Quotas.

<a id="d-208"></a>
### D-208 Grafana moves to 13.3.2 with only its Postgres data source plugin

Date: 2026-12-01 · Step: 7.2 · Status: Active

- **Context**: Dependabot proposed Grafana 13.3.2 on `grafana/Dockerfile` (#36), the moment [D-198](#d-198) left to decide it. Scanned by Trivy (HIGH and CRITICAL): 12.4.16 needs three exceptions of its own (OpenFGA and two of Tempo, in its binary); 13.3.2 as it comes needs about nine, most in 14 data source plugins it bundles and the system never uses (only Postgres). In 13 Tempo lives in its plugin. Its CI passed whole, our dashboards, alerts and provisioning included.
- **Decision**: (B) 13.3.2 keeping, of its bundled plugins, only `grafana-postgresql-datasource`; built in two stages (the trimmed files copied into an empty image, its configuration written again), so the image does not grow (1,282 MB, against 1,190 for 12.4.16 and 2,030 for 13.3.2 whole); `GF_PLUGINS_PREINSTALL_DISABLED=true` in the image itself. Two exceptions remain: OpenFGA, and a new one in `golang.org/x/net/html` inside the Postgres plugin (denial of service with crafted HTML; the plugin parses no HTML).
- **Alternatives considered**: (A) close #36 and stay on 12.4.16 until its exceptions expire on 2026-12-22; (C) wait for a 13.x whose Postgres plugin fixes x/net, then do B. Before choosing, ([D-198](#d-198)'s option C) the trimmed image was built and scanned.
- **Why**: Fewer components and one exception less, on the current version; a vulnerability in a plugin the system never uses can no longer reach it.
- **Consequences**: Grafana 13 downloads, at every start, the plugins it lacks and a few apps from grafana.com, which in AWS goes through the NAT, paid and unscanned; it was already off in compose and in AWS, and is now in the image too, so no deployment can forget it. Measured at rest: 173 MB of memory against 113, within the 512 of its task. T41.3 checks the plugins, the size (at most 1,400 MB), the configuration against the official image and that it installs nothing at start. When a 13.x arrives, the `find` of the Dockerfile keeps trimming whatever it bundles.

<a id="d-209"></a>
### D-209 The base images of the Dockerfile go in FROM lines of their own, and dbmate has one source

Date: 2026-12-03 · Step: 7.2 · Status: Active

- **Context**: [E-085](errors.md#e-085). Dependabot reads only images written in a `FROM` line, and the `Dockerfile` named its four base images (Python, uv, dbmate, Postgres) as `ARG` read by `FROM ${...}`, so it never proposed their updates. dbmate was also written twice more, in the `Makefile` and in the integration tests, and would drift from an updated `Dockerfile`.
- **Decision**: (A) each base image in a `FROM image:version@digest AS name` line at the top of the `Dockerfile` (`uv`, `dbmate`, `postgres`, `python-base`), and the stages use those names (`FROM python-base AS builder`, `COPY --from=dbmate ...`). The `Makefile` and the integration tests read dbmate from its `FROM` line, and stop with a clear message if it is missing; T46.5 reads the major version of Postgres from its `FROM` line. Dependabot does not propose a new minor or major of Python: the project stays on 3.12 (`requires-python`), and a new minor is changed on purpose, like the major of Postgres.
- **Alternatives considered**: (B) keep the `ARG` and check the digests with a scheduled job of our own; (C) keep the `ARG` and check by hand each week.
- **Why**: Dependabot already reads `FROM` lines (it does for Grafana, #36), so no code of our own has to be kept; one source per image means one pull request updates every place that uses it.
- **Consequences**: Dependabot proposes, in its weekly grouped pull request, the patch digests of Python and the new versions of uv and dbmate; Postgres comes in two pull requests (compose and the `Dockerfile`) that are merged together, so T46.5 keeps both on the same major. The exceptions of `.trivyignore.yaml` for the Python image can again rely on Dependabot to bring the fixed digest. Building the images is unchanged (same images, same digests).

<a id="d-210"></a>
### D-210 The account moves to the paid plan with the advanced features of AWS, and the system lives in its project account

Date: 2026-12-03 · Step: 7.2 · Status: Active

- **Context**: [E-087](errors.md#e-087). The account was opened with the new sign-up of AWS, organized in projects: one region given by the country (Stockholm for Spain), and rules of AWS (service control policies) that cannot be changed. On its free plan, the console refuses to add the OpenID Connect provider of GitHub ("activate advanced features"), which the base needs ([D-181](#d-181)); AWS asks for the paid plan before the advanced features.
- **Decision**: (B) the paid plan, then the advanced features, both done in the console on 2026-12-03. The account becomes an AWS organization: a management account (billing, no workloads), an account AWS creates for the sign-ins of the team, and the project account, where the base and the system live. The provider of GitHub was then created and deleted by hand as a check.
- **Alternatives considered**: (C) a new account with the classic sign-up ("advanced"), keeping the free plan and the design unchanged, but with another email, another verification, and credits for a second account not assured; asking AWS support first, a day or two later.
- **Why**: The credits stay, no new verification, and the paid plan has no monthly fee: only what is used is paid, the credits first.
- **Consequences**: the free plan's promise that AWS never charges the card is gone: past the credits, what stays on is charged. What guards against it is ours: the budget with its alerts ([D-184](#d-184)), the expiry of each session and the kill switch ([D-197](#d-197)). Both steps cannot be undone. The project's spend limit of AWS is not used (it is removed with the advanced features). `bootstrap.sh` runs from CloudShell inside the project account, never the management one. The organization's rules still allow only the region of the project, plus a few global services in us-east-1 ([D-211](#d-211), [E-088](errors.md#e-088)).

<a id="d-211"></a>
### D-211 One region, Stockholm (eu-north-1), the region of the account

Date: 2026-12-03 · Step: 7.2 · Status: Active

- **Context**: the rules of the organization (RegionFloor) allow only Stockholm, plus a few global services in us-east-1 ([D-210](#d-210)). The code used Ireland ([D-180](#d-180)) in about 45 places. Every service the system uses exists in Stockholm, CloudFront's VPC origins included.
- **Decision**: (1) the whole system moves to Stockholm, `eu-north-1`, zones `eu-north-1a` and `eu-north-1b`.
- **Alternatives considered**: (2) stay in Ireland and add it by hand to the rule RegionFloor from the management account: no change of code, but a security rule edited by hand, outside the code, without review or test, to be repeated by whoever builds the project again.
- **Why**: No delicate manual step; everything stays code that is reviewed and tested.
- **Consequences**: measured with the official prices of AWS on 2026-12-03, the system costs about 4 % more an hour (0.014 USD): Fargate is about 10 % dearer (0.0445 USD per vCPU-hour against 0.0405, 0.0049 per GB-hour against 0.0044), while the NAT gateway (0.046 against 0.048), the load balancer (0.0239 against 0.0252) and the database (0.016 against 0.017) are cheaper. A demo of 4 hours costs about 0.05 USD more. The apply role works only in Stockholm (T39.5).

<a id="d-212"></a>
### D-212 Dependabot sends one pull request a week for every ecosystem together

Date: 2026-12-09 · Step: 7.2 · Status: Superseded by [D-213](#d-213) (it took majors in, and one failing update held back the whole pull request)

- **Context**: Dependabot grouped minor and patch updates only inside each ecosystem ([D-029](#d-029)). On 2026-12-08 it opened seven pull requests (#46 to #52): one per ecosystem with changes, one per major version, and loose cases such as a new digest of the Python image and changes of ranges in `pyproject.toml`. The rules of main ask that each pull request be up to date with main before merging, so each merge leaves the others behind, and each needs its CI again (about 40 minutes, by the job `integration`). The repository is public, so the minutes of GitHub Actions are free; the cost is review time.
- **Decision**: (1) one group across ecosystems (`multi-ecosystem-groups`, group `weekly`, every Monday) holds the updates of uv, the two Dockerfiles, docker compose and GitHub Actions, so a normal week brings one pull request. Majors should still come one by one, because they can change behaviour.
- **Alternatives considered**: (2) everything in one pull request, majors included: always one, but a major that breaks something holds back every other update. (3) as (1), monthly: fewer pull requests, but ordinary fixes wait up to a month. (4) one group per ecosystem with everything but the majors: documented behaviour, but up to five pull requests a week.
- **Why**: The documentation of GitHub does not say whether a group across ecosystems keeps majors out or takes in new digests of images ([options reference](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference), [discussion #12437](https://github.com/dependabot/dependabot-core/discussions/12437)); trying it and looking at the first run was preferred to the documented (4). The worst case is one week as (2), undone by changing one file.
- **Consequences**: the first run after the merge and the first Monday are checked: whether majors came apart, and whether digests came in. If not, the file moves to (4) or the rule is adjusted. Security updates are opened when published, outside this schedule. With one pull request, an update that breaks the CI is found in its log, not by the title of the pull request.

<a id="d-213"></a>
### D-213 Dependabot goes back to one group per ecosystem, majors one by one

Date: 2026-12-09 · Step: 7.2 · Status: Active

- **Context**: the first run of [D-212](#d-212), right after its merge, showed in the logs of Dependabot: the file was accepted; new digests of images came into the group (the Python image); majors came in too (diff-cover 11 to 12, inside the group `weekly`); and no pull request was opened, because the update of the Python packages failed on `boto3` ([E-092](errors.md#e-092)) and the group across ecosystems is one pull request for all.
- **Decision**: (1) back to the groups of [D-029](#d-029): minor and patch updates in one pull request per ecosystem, majors one by one. `boto3` is no longer proposed alone ([E-092](errors.md#e-092)).
- **Alternatives considered**: (2) keep [D-212](#d-212) and take majors in the weekly pull request: always one pull request, but a major, or any update that fails, holds back every other one.
- **Why**: Majors stay apart, as in [D-212](#d-212); the behaviour is documented; a failure in one ecosystem does not stop the others.
- **Consequences**: a busy week can bring up to five grouped pull requests plus one per major. New digests of an image may still come in a pull request of their own, as #47 did. The rules of main still ask each pull request to be up to date before merging, so they are merged one by one.

<a id="d-214"></a>
### D-214 The photo is built in one long session, driven month by month by a task inside AWS

Date: 2026-12-12 · Step: 7.2 · Status: Active (supersedes [D-202](#d-202))

- **Context**: the full local rehearsal of 2014-01 to 2018-10 (after [E-107](errors.md#e-107) and [E-109](errors.md#e-109)) took about 7.5 hours on 4 cores, and its later years grow with each retraining: 2015 took 25 minutes, 2016 71, 2017 136 and the ten months of 2018 212. In AWS the first months of the second build ([E-107](errors.md#e-107)) were 2 to 3 minutes against 20 seconds locally, mostly the database. A chunk of [D-202](#d-202) gives a year 135 minutes of replay, because GitHub cuts a job at 6 hours and a chunk must also create, restore, save and destroy within it; from 2016 a year cannot fit.
- **Decision**: (D) one session of AWS lives the whole world, from T0 (or a checkpoint, [D-220](#d-220)) to 2018-10. Inside it a one-off task, `build` (1 vCPU and 2 GB, the train image, `python -m credit_risk.simulator.build`), asks the clock for one month at a time through the deployment `replay/replay` of Prefect, takes the checkpoints of [D-216](#d-216) and the photo at the end, in the same process. GitHub only starts the session, watches the task (T46.18) and destroys everything at the end, whatever happened.
- **Alternatives considered**: (A) chunks of half a year from 2016 (8 chunks, about 20 to 26 hours of wall time, 13 to 16 USD); (B) chunks cut by time (each replays while it has time and saves where it reached); (C) wait and decide later. For the driver itself: (A') a smaller driver that launches a save task for each photo (needs to run tasks and pass roles); (B') the jobs of GitHub drive it (each job hands the month to the next).
- **Why**: One session pays the start (create, restore, wait) once instead of 5 to 8 times, no job of GitHub has to fit a year, and the driver inside AWS keeps going between the jobs that watch it. The start of a session stays the same steps as a demo's (`aws-session.yml`), so they cannot drift apart.
- **Consequences**: about 9 to 11 hours and 6 to 8 USD if the bigger database of [D-215](#d-215) speeds up the slow months, about 16 hours and 10 to 12 USD if it does not; at most 20 hours ([D-218](#d-218)), about 14.5 USD. The build role writes and never deletes (T46.3). `aws-golden` chains check, start, four watches, end (always) and promote (T46.7). [E-111](errors.md#e-111) was found while writing these jobs.

<a id="d-215"></a>
### D-215 While a photo is built, the database is a db.t4g.large; demos keep the db.t4g.micro

Date: 2026-12-12 · Step: 7.2 · Status: Active (amended by [D-223](#d-223): a demo from the photo has the large too)

- **Context**: the database of the system was a db.t4g.micro: 1 GB of memory, and its disk reads at a baseline of about 11 MB/s (87 Mbps), with a burst of 30 minutes a day. At 2018-10 the databases hold about 10 GB, so most reads go to that slow disk: the monthly load took 66 seconds in AWS against 4 locally.
- **Decision**: (B) a db.t4g.large (8 GB of memory, a disk baseline of 695 Mbps) only in a session that builds a photo; demos keep the micro.
- **Alternatives considered**: (A) the micro always: cheapest per hour, likely the slowest build; (C) a db.m7g.large (0.177 USD an hour, no credits to run out of).
- **Why**: The large costs 0.13 USD an hour against 0.016 (Stockholm, official price list of 2026-12-12); if it shortens the build by more than about an hour it pays for itself, and if it does not help the loss is about 2 to 3 USD.
- **Consequences**: a T4g database runs in unlimited mode: past its CPU credits each extra vCPU-hour costs 0.075 USD, which earlier estimates did not count ([E-110](errors.md#e-110)); the estimates of [D-214](#d-214) include it. T42.8 allows the large only when building.

<a id="d-216"></a>
### D-216 A checkpoint once 90 minutes of work have passed since the last photo

Date: 2026-12-12 · Step: 7.2 · Status: Active (supersedes [D-206](#d-206))

- **Context**: in one long session a failure late in 2018 would lose everything since T0. A photo is consistent only between months, when no flow runs, and takes a few minutes (pg_dump of about 10 GB: 165 seconds locally).
- **Decision**: (A) after each month, the driver saves a checkpoint `checkpoints/v<run>/<YYYY-MM>` when at least 90 minutes of work have passed since the last photo; never after the last month, which is the photo of the build itself, `golden/v<run>`.
- **Alternatives considered**: (B) every 6 months; (C) every year.
- **Why**: A failure costs at most about 90 minutes of work again, whatever the speed of each year, with about 6 to 8 checkpoints in all.
- **Consequences**: the driver writes a line for each month and each photo (`build: ...`), which the watch of GitHub reads (T46.18) and the end of the run prints with their times. T46.13.

<a id="d-217"></a>
### D-217 Checkpoints live under checkpoints/, which S3 empties after 7 days

Date: 2026-12-12 · Step: 7.2 · Status: Active

- **Context**: checkpoints are only useful to resume a failed build ([D-220](#d-220)); kept, they would cost about 2 GB each, every month.
- **Decision**: (A) a rule of the data bucket deletes everything under `checkpoints/` 7 days after it was written; nothing else expires but the sessions ([D-189](#d-189)). The bucket keeps no old versions, so what expires is gone (T46.17).
- **Alternatives considered**: (B) keep the last two of each build, deleted by the code; (C) keep them all.
- **Why**: No code deletes them, so the build role never needs to delete anything (T46.3), and a failed build has a week to be resumed.
- **Consequences**: the rule is applied by the workflow `aws-data` (stack `infra/data`). `prune` never touches checkpoints.

<a id="d-218"></a>
### D-218 A session that builds the photo lasts 20 hours at most; demos keep 1 to 12

Date: 2026-12-12 · Step: 7.2 · Status: Active (amends [D-184](#d-184))

- **Context**: the end of a session is written before anything is created, and the kill switch ([D-197](#d-197)) stops what costs at that moment. Demos may ask for 1 to 12 hours; a build needs more than 12.
- **Decision**: (A) 20 hours for a build, set by `aws-golden` itself, not asked. The marker of the session says its kind (`demo` or `build`), and the check of the hourly turn-off accepts each kind up to its own longest (12 or 20 hours); an unknown kind counts as ended.
- **Alternatives considered**: (B) 14 hours (worst case about 10 USD, but a slow build would be cut); (C) 24 hours (about 17 USD worst case).
- **Why**: It covers the slow estimate (about 16 hours) with room, and bounds the worst case at about 14.5 USD.
- **Consequences**: the four watches of `aws-golden` cover more than 20 hours (T46.7); the last fails if the build still runs, and the end destroys everything. T43.1, T43.2.

<a id="d-219"></a>
### D-219 A build gives up when a month does not end within 120 minutes

Date: 2026-12-12 · Step: 7.2 · Status: Active

- **Context**: a month that hangs would hold the whole system, paid by the hour, until the session ends. The slowest month of the local rehearsal (a retraining month of 2018) took 35 minutes.
- **Decision**: (A) the driver gives each month 120 minutes; past them it cancels the run on the Prefect server, so nothing goes on without anyone waiting for it, and fails with its reason (T46.14). The watch of GitHub fails on its own when the build writes nothing for 130 minutes after a line, or 40 after the line that starts a photo (30 for the photo and 10 of margin), so the build says why first; a watch also fails when AWS keeps failing for 5 minutes, never going on blind (T46.18).
- **Alternatives considered**: (B) 90 minutes; (C) 180 minutes.
- **Why**: 120 minutes cover the months of 2018: the limit is per month and starts again each month.
- **Consequences**: the limit of each month and of the watch are read from the code, so they cannot drift (T46.7). The watch measures the quiet time from the last line of any kind, not only between months: a slow month, its checkpoint and the next month can take more than 130 minutes between two months that ended, and the build is healthy all along.

<a id="d-220"></a>
### D-220 A failed build is resumed by hand, from its newest whole checkpoint made with the same commit

Date: 2026-12-12 · Step: 7.2 · Status: Active (amends [D-203](#d-203))

- **Context**: with checkpoints, a failed build need not start again from T0. But a photo made by two versions of the code would hold decisions no single commit takes, and the fingerprint of [D-316](#d-316) compares it month by month with the rehearsal.
- **Decision**: (A) `aws-golden` takes an input `resume`, the number of the run that failed: the check finds its newest whole checkpoint and refuses one made with another commit, or none. The session restores it and the driver goes on from its month; the manifest of the photo says from where it resumed. A run of `aws-golden` never runs a second attempt: it would write over names the first one used (T46.9).
- **Alternatives considered**: (B) allow another commit with a forced input; (C) no resume, always from T0.
- **Why**: Never mixes code in one photo, and costs nothing until it is needed.
- **Consequences**: [D-203](#d-203)'s "Re-run failed jobs continues the same build" no longer holds: a new run with `resume` does. Within the 7 days of [D-217](#d-217). T46.15, T46.9.

<a id="d-221"></a>
### D-221 One version of uv, in pyproject.toml: every workflow reads it and a test holds the image and uv_build on it

Date: 2026-12-14 · Step: 7.3 · Status: Active (amends [D-066](#d-066))

- **Context**: [D-066](#d-066) moves uv in three places at once, by hand. Dependabot sees two of them and not the third, and they drifted apart without a failure ([E-116](errors.md#e-116)).
- **Decision**: (A) `[tool.uv] required-version` in `pyproject.toml`, an exact pin, is the one version. The workflows give `setup-uv` no version, so it reads that line; a test (T37.2) holds the `astral/uv` image of the `Dockerfile` and the lower bound of `uv_build` on it.
- **Alternatives considered**: (B) keep `UV_VERSION` in every workflow and add the same test: every update of uv touches twelve places by hand; (C) no test, only a note: what already failed.
- **Why**: The workflows can no longer drift, the image cannot drift without a red CI, and uv refuses to run with another version, also on a developer's machine and in the build of the image.
- **Consequences**: uv is 0.13.13 everywhere. A Dependabot pull request that moves the image or `uv_build` alone fails T37.2 and needs a commit that moves `required-version` and the other place with it. Whoever works locally needs that exact uv (`uv self update 0.13.13`). The pin is exact because a range would let `setup-uv` install the newest uv that fits it.

<a id="d-222"></a>
### D-222 The worker and the clock are healthy by a file of their own, written once their deployments exist: no health check asks another service

Date: 2026-12-14 · Step: 7.3 · Status: Active (changes the health checks of [E-072](errors.md#e-072))

- **Context**: since [E-072](errors.md#e-072) the worker and the clock were healthy when the Prefect server listed their deployments, so `make up` returned only when they could be run. In ECS the same check ran every 15 seconds for the whole life of the task, and in the first live month of a demo from the photo (T47.3) the server answered too slowly for about two and a half minutes: ECS killed both containers in the middle of a healthy month ([E-119](errors.md#e-119)).
- **Decision**: (A) each process writes `/tmp/credit-risk-ready`, with the names of its deployments, only after every one of them is registered on the server, and deletes it first at every start. Its health check reads only that file. No health check of compose or ECS may ask another service.
- **Alternatives considered**: (B) keep the question to Prefect with more patience (a longer timeout and more retries): the same failure, only later, and a health check that depends on another service would still kill a working task; (C) ask the runner's own health endpoint of Prefect (`/health` of `serve` with `PREFECT_RUNNER_SERVER_ENABLE`): local, but a second web server inside each container and a setting of Prefect we do not otherwise use.
- **Why**: A health check answers "is this container broken", and a slow neighbour does not make it broken. `make up` still waits for the deployments ([E-072](errors.md#e-072)), because the file exists only after they do; a process that died is still seen by ECS and compose, since its container stops.
- **Consequences**: a worker or clock that cannot reach Prefect after its start keeps running and its runs wait or fail in Prefect, where they are seen, instead of the container being killed. T16.12 checks the file, T16.10 and T17.8 read it inside the real containers, and T42.12 guards every health check of compose and ECS.

<a id="d-223"></a>
### D-223 A demo from the photo has the db.t4g.large of a build; a demo from T0 keeps the micro

Date: 2026-12-14 · Step: 7.3 · Status: Active (amends [D-215](#d-215))

- **Context**: the photo holds 11.6 GB of database. It was built on a db.t4g.large ([D-215](#d-215)), and no demo had run on it with the micro until T47.3: the micro spent all its CPU credits from the restore on, had 80 to 100 MB of memory free, and the queries of Grafana on `serving.requests` hit their 30 second limit ([E-120](errors.md#e-120)). The micro is the likely cause of [E-119](errors.md#e-119) too; it could not be confirmed, because the logs were destroyed with the session.
- **Decision**: (C) a session that starts from the photo gets a db.t4g.large, like a build; a session from T0, whose database is small, keeps the micro.
- **Alternatives considered**: (A) the micro: 0.016 USD an hour, with the failures seen; (B) a db.t4g.small (2 GB, 0.033 USD an hour) or a medium (4 GB, 0.065 USD an hour): cheaper, but still below the size the photo was built and measured on, and each of them untested with 11.6 GB.
- **Why**: The demo runs on the size the photo is known to work with; the difference is about 0.11 USD an hour (a demo of 0.42 USD an hour in all against 0.31, Stockholm, official price list of 2026-12-12), and a demo lasts a few hours at most.
- **Consequences**: T42.8 allows the large in a build and in a demo from the photo, and the test of the infrastructure checks both sizes. A rerun of T47.2 and T47.3 in AWS confirms it.

<a id="d-224"></a>
### D-224 The worker has a role of its own that reaches only its session; only the clock reaches the source of the world, in AWS as in compose

Date: 2026-12-14 · Step: F7c (audit of the code by families of errors) · Status: Active (refines [D-043](#d-043) and [D-194](#d-194))

- **Context**: [D-043](#d-043) keeps the simulated world, the only code that opens the 2019 file, apart from the system. In compose the boundary is physical: only the clock mounts `data/raw`. In ECS the worker and the clock shared one role, `flow`, which could read `raw/*` and `simulator/*`, and the worker received `SIM_SOURCE` and the other variables of the world. Nothing read them, because the code of the system never imports the simulator (T1.11), but in AWS the boundary rested on the code alone. Found by the audit of the family "wiring between layers".
- **Decision**: (A) the worker gets a role of its own, `worker`, that reads, writes and deletes only the files of its session; the clock keeps the source, its prepared copy and its session (role `clock`), and only the clock receives the variables `SIM_*`.
- **Alternatives considered**: (B) leave it and document it: no change, but the boundary that matters most against data from the future would stand on the code alone in AWS.
- **Why**: AWS enforces the boundary as compose does, at no cost: roles of IAM are free and nothing new runs.
- **Consequences**: T42.5 checks the two roles; T42.14 checks the boundary in compose, in the variables of ECS and in the roles; T42.13 compares the variables of each service in compose and in ECS, with a closed list of the differences allowed.

<a id="d-225"></a>
### D-225 A rollback puts the buy rule and the thresholds of the next month in step with the new pair, and the API alerts a month with thresholds but none for its pair

Date: 2026-12-14 · Step: F7c (audit of the code by families of errors) · Status: Active (extends [D-090](#d-090) and [D-312](#d-312))

- **Context**: [E-121](errors.md#e-121). The monthly flow is the only code that kept the buy rule and the thresholds of the next month in step with the champions. A rollback ([D-090](#d-090)) moves a champion outside the flow, and the investor of the next month would buy nothing, with no alert.
- **Decision**: (C) both: (1) `make rollback` (`credit_risk.thresholds.rollback`) puts the previous champion back, makes the champion rule match the new pair (the one registered for it, [D-101](#d-101), or else one fitted on the training set of the rule it replaces, as the flow would do), records a `rolled_back` alert for the rule too, and writes the thresholds of the newest month with thresholds for the new pair; (2) the API records an alert `no_threshold` (error, once per month and pair, by a unique index) when a month has thresholds, but none for the pair and rule it serves, or the rule does not fit the pair. A month with no thresholds at all is normal (not reached yet, or before the first rule): not alerted, and looked at again at most once a minute, never once per loan.
- **Alternatives considered**: (A) only the rollback fixed: the case known is closed, but a champion moved by hand in MLflow would still leave a silent month; (B) only the alert: the month would still be lost, at least someone would know.
- **Why**: The rollback is the documented way to react to a bad model; it must leave the system able to buy. The alert covers any other way the same state can be reached. The newest month with thresholds is the one the investor acts on next, so the system still never reads the clock of the world ([D-043](#d-043)).
- **Consequences**: a new kind of alert, `no_threshold` (migration `20261214120000`); `make rollback` needs the database, MLflow and the training sets, as the flow does; T64.8 and T64.9.

<a id="d-226"></a>
### D-226 A hyperparameter search keeps its best trial with a score; with none, the champion stays that month with an alert of error

Date: 2026-12-14 · Step: F7c (audit of the code by families of errors) · Status: Active (extends [D-074](#d-074) and [D-082](#d-082))

- **Context**: [E-122](errors.md#e-122). A NaN score in a search comes from the data (one class in the inner validation, rows with no prediction), and the four searches either chose a value at random or stopped the month with an obscure error.
- **Decision**: a search keeps the best trial among those that scored a number, with a warning when some did not (as Optuna does). When none did, nothing can be chosen: the training of that model stops with a clear error naming the search, and the flow keeps the champion for the month (A1), records an alert `training_skipped` (error, once per month and model) and goes on with the thresholds, the investor and the monitoring. The next retraining month tries again. With no champion yet, the grade baseline becomes the champion, as when the first model does not beat it ([D-090](#d-090)), and the month goes on too.
- **Alternatives considered**: (B alone) leave out the NaN trials and stop only when all are NaN, with no automatic answer: the clock would stop until someone looks. (A2) widen the inner validation by itself until it has both classes: always a new model, but the method would change from month to month and a NaN from rows with no prediction is an error that must be seen. (A3) train with the champion's hyperparameters: with one class inside, the outer validation is likely as poor and the comparison with the champion fails the same.
- **Why**: it joins two answers (A, stop on NaN, with an automatic answer; and keeping the best trial with a score when only some are NaN, and the baseline when there is no champion to keep). When in doubt the champion is not changed, the clock keeps running, and the alert says why no model was trained.
- **Consequences**: a new kind of alert, `training_skipped` (migration `20261214130000`); T7.6 and T16.13.

<a id="d-227"></a>
### D-227 One advance of the clock at a time: an advisory lock of Postgres, and a second advance fails at once

Date: 2026-12-14 · Step: F7c (audit of the code by families of errors) · Status: Active (extends [D-107](#d-107))

- **Context**: [E-123](errors.md#e-123). Two advances at once would live the same month twice; in a demo a double click on Run is enough.
- **Decision**: (A) every advance, those inside `replay` included, takes the advisory lock of the clock in Postgres when it starts, without waiting; if another advance holds it, it fails at once with "another advance is running" and publishes, invests and trains nothing.
- **Alternatives considered**: (B) the clock runs one flow at a time: nothing fails, but a second click waits in the queue and then lives one more month, a surprise in a demo. (C) a concurrency limit of Prefect per deployment that cancels the new run: a feature of Prefect, but per deployment, so it does not cover an advance while `replay` runs, and it depends on a Prefect server that answers ([E-119](errors.md#e-119)).
- **Why**: It covers every case, never lives a month more, and does not depend on Prefect; the same in compose and in AWS.
- **Consequences**: the second run shows as failed in Prefect, with a clear message; T17.10.

<a id="d-228"></a>
### D-228 The reference of a new pair is scored without explanations: past loans are never explained again

Date: 2026-12-14 · Step: F7c (local rehearsal of a demo) · Status: Active (refines [D-142](#d-142))

- **Context**: [E-125](errors.md#e-125). The reference of a pair of champions ([D-138](#d-138), [D-142](#d-142)) is the picture of normal the drift of each month is measured against: bins of the features and of the PD, the LGD and the expected loss over the 12 months before its cutoff. The PD of a new model is not that of the old one, so each pair needs the bins of its own predictions; otherwise the PSI would jump at each change of champion with the same loans. Building them explained every past loan again, for nothing.
- **Decision**: (A) the same reference, the same 12 months and the same bins, scored with the API's own features and risk, without the explanation of each loan. A loan is explained once, by the API, when it arrives, with the champion of that moment; that history is never recomputed.
- **Alternatives considered**: (B) the reference is the model's own validation set, scored once at training: no work after a rollback, but those loans are four to five years old (they must have matured), so the PSI would mostly measure the distance in time, and every drift already measured would change.
- **Why**: An explanation of a past loan can no longer support any decision, so it is useless information; the drift measured does not change.
- **Consequences**: the month after a new pair no longer spends half an hour on 1 vCPU; T24.2 keeps checking that the reference scores as the API did.

<a id="d-229"></a>
### D-229 The clock has 4 vCPU and 8 GB in every session, so that a demo can retrain

Date: 2026-12-14 · Step: F7c (local rehearsal of a demo) · Status: Active (extends [D-205](#d-205) to every session)

- **Context**: [E-124](errors.md#e-124). The clock runs the monthly flow in its own process, training included ([E-056](errors.md#e-056)). A month that retrains needs 3.7 GB, and the PD alone takes 38 minutes with 4 vCPU. A demo had 1 vCPU and 3 GB, so any retraining in a demo was killed.
- **Decision**: (A) 4 vCPU and 8 GB in every session, the size a build already had. The services use 6.5 vCPU and 13.5 GB, 7.5 vCPU at once with the biggest one-off task: a demo needs the same quota of Fargate as a build (8).
- **Alternatives considered**: (B) 1 vCPU and 8 GB: 0.025 USD an hour more, but a month that retrains would take 4 to 5 hours in AWS and would not fit a demo; (C) 2 vCPU and 8 GB: 0.07 USD an hour more, 2 to 3 hours. Not now: training in a task of its own, created only while it trains, so the clock stays small and the 4 vCPU are paid only for that hour; it changes [E-056](errors.md#e-056) and is noted as a later improvement.
- **Why**: One size, already proved by the build of the photo, compose the same as AWS, and a month that retrains fits a session of 3 to 4 hours.
- **Consequences**: about 0.16 USD an hour more (3 vCPU at 0.0445 and 5 GB at 0.0049): a demo from the photo costs about 0.58 USD an hour, one from T0 about 0.47. No new resource; the TTL, the kill switch and the sweep of `aws-down` bound it as before. A month that retrains takes some 1.5 to 2 hours in AWS.

<a id="d-230"></a>
### D-230 A task writes its row when it starts and beats every minute; a silent running row is a task that died, alerted once

Date: 2026-12-14 · Step: F7c (audit of the code) · Status: Active (extends [D-154](#d-154))

- **Context**: [E-126](errors.md#e-126). A killed process writes nothing, so a task that died left no row and no alert. To see a death, something must notice that a task never came back.
- **Decision**: (A) each task writes its row as `running` when it starts and updates `seen` every 60 seconds from a thread of its own; at the end the same row gets its state, duration and error. A running row not seen for 5 minutes is dead: the panel "Failed attempts" counts it at once, and the next task to start, whatever flow it belongs to, marks it `failed` with the error of a dead process and records one alert `task_killed` (error). A new stat panel shows the task running now and its month. If the row of the start cannot be written, the task writes its whole row at the end, as before.
- **Alternatives considered**: the first form of (A) let the next advance of the clock, under its lock ([D-227](#d-227)), mark every running row as dead; but the flow `monthly` can also run from the worker, outside that lock, and a live task would have been taken for dead. (B) Ask Prefect at the next advance for its runs marked Crashed: it makes the record depend on another service, which [E-119](errors.md#e-119) taught us to avoid, and Prefect does not know which of our tasks died. (C) A hook `on_crashed` of Prefect: it runs inside the process that was killed, so it never runs.
- **Why**: it uses only our database, needs no lock and no next month, and a live demo shows what is running.
- **Consequences**: one migration (the state `running`, the column `seen`, the kind `task_killed`). A task that outlives a database outage of more than 5 minutes may be alerted as dead; its real end still overwrites the row.

<a id="d-231"></a>
### D-231 The simulated world ends in its last month with new loans, 2018-12

Date: 2026-12-14 · Step: F7c (local rehearsal of a demo) · Status: Active (completes [D-043](#d-043), [D-107](#d-107))

- **Context**: [E-128](errors.md#e-128). The source of 2019 holds listings up to 2018-12; from 2019-01 to its snapshot, 2019-03, it holds only outcomes of older loans. The clock had no end.
- **Decision**: (A) the world ends in its last month with new loans, read from the source itself (`core.last_listing_month`), so a made-up world ends where its own listings end. The clock refuses an advance past it, and a replay asked to reach past it, before publishing anything, with "the simulated world ends in 2018-12, its last month with new loans".
- **Alternatives considered**: (B) end at the snapshot, 2019-03: three more months of outcomes for the monitoring, but with no loan to score or buy, the API and the investor have nothing to do, the shortfall of K is 100% and those months look broken in a demo; their K would need a decision of its own.
- **Why**: A lending system with no new loans has nothing to decide. The measurement of the business value already ended in 2018-12 ([D-305](#d-305)).
- **Consequences**: from the photo (2018-10) a demo has two clicks, 2018-11 and 2018-12; the second retrains ([E-124](errors.md#e-124)). The outcomes of 2019-01 to 2019-03 are never delivered.

<a id="d-232"></a>
### D-232 The clock records its own tasks and alerts its own failures, one alert per failure and none for a refusal

Date: 2026-12-14 · Step: F7c (audit of the code) · Status: Active (extends [D-154](#d-154) and [D-108](#d-108) to the clock)

- **Context**: [E-127](errors.md#e-127). The tasks of the clock, `publish` and `invest`, wrote no row of `ops.task_runs`, and the flows `advance` and `replay` had no alert on failure.
- **Decision**: (A) `publish` and `invest` are recorded with the flow `advance`, with the beat of [D-230](#d-230). `advance` and `replay` have an `on_failure` hook that writes one `flow_failed` with the month the clock was living and the failed tasks. It writes nothing for a refusal, which is the right answer to a click (`ClockBusyError`, `WorldEndedError`), and nothing when a `flow_failed` was already written since the flow started: the monthly flow inside an advance, or the advance inside a replay, alerted the same failure.
- **Alternatives considered**: (B) only the alert, with no rows: simpler, but Grafana would still not show the investor nor its time; (C) leave it: a failure of the investor seen only in Prefect.
- **Why**: It reuses the record with the beat, and shows in Grafana the longest task of a month that does not retrain.
- **Consequences**: `ops.task_runs` holds rows of two flows; the panels that count months read the task `load`, so they do not change.

<a id="d-233"></a>
### D-233 A bootstrap with a resample that has no value fails loudly

Date: 2026-12-14 · Step: F7c (audit of the code) · Status: Active (amends [D-075](#d-075) and [D-309](#d-309))

- **Context**: [E-129](errors.md#e-129). Three bootstraps dropped NaN resamples in silence; the callers prevent them by design, so one would be a bug of ours.
- **Decision**: (A) `compare.percentiles` raises `BootstrapError` when any resample has no value; the paired bootstrap, the interval of one metric and the corrections of the buy rule all use it. No module of the package calls a numpy function that drops NaN (T9.6).
- **Alternatives considered**: (B) leave it, documented as unreachable with the measurement of 3,655 values.
- **Why**: What cannot happen must fail loudly if it does: the month fails with its alert instead of deciding on a thinner or empty interval.
- **Consequences**: none on the months run so far. Polars still skips nulls in its means where that is meant (loans with no outcome yet); the rule covers numpy only.

<a id="d-234"></a>
### D-234 A process that serves deployments deletes its ready file first of all, through one shared start

Date: 2026-12-14 · Step: F7c (audit of the code) · Status: Active (amends [D-222](#d-222))

- **Context**: [E-130](errors.md#e-130). In compose a restarted container kept the ready file of its earlier start while it waited for the Prefect server.
- **Decision**: (A) `flows.start_serving` deletes the file, waits for the server, builds and registers the deployments; the worker and the clock both start through it.
- **Alternatives considered**: (B) leave it, documented as local only.
- **Why**: A health check that says healthy before the process serves is the kind of state this audit looks for, and the two starts no longer repeat the same steps.
- **Consequences**: none in ECS; in compose a restarted worker or clock is unhealthy until its deployments are registered again.

<a id="d-235"></a>
### D-235 The project is frozen: no Dependabot, and the weekly scans only report

Date: 2026-12-20 · Step: F7c (after the photo of 2018-10 built on main 124aad5) · Status: Active (amends [D-029](#d-029), [D-213](#d-213))

- **Context**: the photo is built from one commit, rehearsed in full first. Every update merged afterwards (Dependabot proposed one PR per week) would mean another rehearsal and maybe another photo to be sure nothing changed, and the exceptions of Trivy expire every few weeks by design, failing the weekly scan until they are reviewed.
- **Decision**: (A) Dependabot is removed (`.github/dependabot.yml` deleted, its open PRs #81 to #86 closed). The weekly scans of `security.yml` (pip-audit and Trivy) still run and show their findings, but only report: their jobs may be marked, the run never fails. The gate of `publish` ([D-135](#d-135)) is unchanged, so a change merged later still faces the scan before any image is published.
- **Alternatives considered**: (B) remove Dependabot but keep the weekly Trivy strict, renewing its exceptions every few weeks; (C) keep maintaining the versions.
- **Why**: This is an on-demand demonstration, never running unattended and holding no real personal data: knowingly letting its images age is acceptable when written down, and it leaves the project with no upkeep.
- **Consequences**: the images keep the versions of 124aad5. Known vulnerabilities accumulate and are visible in the weekly runs. Unfreezing means restoring Dependabot and reviewing the scans, then a new rehearsal and photo.

<a id="d-236"></a>
### D-236 The panels of the API, in real time, have a dashboard of their own; the other four keep the simulated months

Date: 2026-12-20 · Step: F7c (found in the demo session in AWS, T47.3) · Status: Active (amends [D-152](#d-152), [D-153](#d-153))

- **Context**: the dashboards have a fixed time, June 2013 to January 2019, because their axis is the simulated month ([D-152](#d-152)). The two panels of the API read `serving.requests`, whose rows carry the real time, so they had a time of their own, the last 7 days. Grafana 13 ignores the time of a panel in a dashboard of fixed time: in the browser they asked for 2013 to 2019 and showed "No data" ([E-131](errors.md#e-131)).
- **Decision**: (A) a fifth dashboard, "Credit risk: API" (`credit-risk-api`), with a relative time, the last 7 days, holds the two panels; every dashboard links to the five. No panel has a time of its own.
- **Alternatives considered**: (B) keep them in "System" as numbers computed over `now() - 7 days`, with no time axis: one screen less, but a peak of latency disappears in one number; (C) leave it written down: a demo shows "No data".
- **Why**: Each dashboard has one kind of time, simulated or real, so the two cannot mix again, and the hourly curve stays.
- **Consequences**: T32.9 checks that every dashboard is of one kind and that `serving.requests` is read only in the real time one; T32.8 opens the five in a real browser.

<a id="d-237"></a>
### D-237 A drawn alert threshold always lies inside the axis of its panel

Date: 2026-12-20 · Step: F7c (found in the demo session in AWS) · Status: Active (amends [D-156](#d-156))

- **Context**: four panels of "Model" draw their alert threshold as a dashed line (PSI 0.25 and 0.15, observed over expected 1). Grafana fits the axis to the data, so a line above the data is out of the picture: the PSI lines were never seen, though the title of their row promises them ([E-132](errors.md#e-132)).
- **Decision**: (A) each such panel has a soft axis range (`axisSoftMin`, `axisSoftMax`) that includes its thresholds; the axis still grows when the data go beyond.
- **Alternatives considered**: (B) take the promise out of the title and keep the thresholds in the description only: no visual change, but the reader compares numbers by eye.
- **Why**: How far a metric is from its alert is what the panel is for.
- **Consequences**: a low PSI looks flatter. T32.10 checks every drawn threshold is inside its axis and equals the alert threshold of `thresholds.toml`, which nothing checked before.

<a id="d-238"></a>
### D-238 MLflow in AWS takes changes from the browser only through its own CloudFront address

Date: 2026-12-20 · Step: F7c (found in the demo session in AWS) · Status: Active (extends [D-188](#d-188))

- **Context**: MLflow 3.18 refuses with 403 a request that changes or searches (a POST) when the browser says it comes from another origin than localhost, unless the origin is in `MLFLOW_SERVER_CORS_ALLOWED_ORIGINS`: a protection against another site acting with the user's session. In AWS the browser comes from the address of CloudFront, so the pages of runs and models failed ([E-133](errors.md#e-133)). Locally the browser comes from localhost, allowed by default.
- **Decision**: (A) the task of MLflow in ECS allows exactly `https://` and the domain of its CloudFront distribution, which Terraform knows, as it already does for the allowed hosts.
- **Alternatives considered**: (B) allow any origin (`*`): one line, but it turns the protection off.
- **Why**: Only what is needed is opened; the protection stays for any other site.
- **Consequences**: a custom domain later (F8) must be added to the list. T42.15 checks the value in Terraform and T42.16 that our version of MLflow reads it.

<a id="d-239"></a>
### D-239 During the freeze, the base image still takes the official patches of Debian, checked against the photo

Date: 2026-12-20 · Step: F8 ([E-134](errors.md#e-134)) · Status: Active (amends [D-235](#d-235), applies [D-038](#d-038))

- **Context**: the gate of `publish` ([D-135](#d-135)) blocked the images of main after #90 and #91 on new findings of Trivy ([E-134](errors.md#e-134)). The project is frozen ([D-235](#d-235)), but the gate still has to let a merged change through, and the official `python:3.12.16-slim-trixie` had been rebuilt with three of the fixes.
- **Decision**: (A) the base image moves to its newest digest, the same tag: the same Python and, through `uv.lock`, the same libraries; only the packages of Debian change. Every finding with no fix available goes to `.trivyignore.yaml` with its reason and a new expiry (2027-01-31). The move is accepted only if, locally, the old and new images give the same scores bit for bit with every model of the photo, and train to the same predictions bit for bit.
- **Alternatives considered**: (B) list all the findings as exceptions and keep the old digest: the freeze untouched, but images published knowing that three findings had a fix; (C) make the gate report only, like the weekly scan: it never blocks again, but nothing would be checked before publishing.
- **Why**: Patch what has a patch and justify the rest; the check bit for bit shows the photo built with 124aad5 is still served and retrained exactly as before.
- **Consequences**: the freeze of [D-235](#d-235) now means frozen libraries, not a frozen operating system. The exceptions expire on 2027-01-31, when they are reviewed again.

<a id="d-240"></a>
### D-240 The gate of Trivy also runs on every pull request, and scans every image before it fails

Date: 2026-12-20 · Step: F8 ([E-134](errors.md#e-134)) · Status: Active (extends [D-135](#d-135); amended by [D-265](#d-265))

- **Context**: Trivy ran only in the job `publish`, after the merge. Pull requests were green while the same images failed the gate on main, twice, and nobody looked ([E-134](errors.md#e-134)). Its loop also stopped at the first image that failed, so the findings of the other two were never shown.
- **Decision**: (A) the gate lives in one script, `ci/scan.sh` (also `make scan`), run by the integration job of every pull request once the three images are built, and again by `publish` before pushing. It scans the three images and only then fails, naming each image that blocks.
- **Alternatives considered**: (B) only scan every image before failing, still after the merge: better diagnosis, but the failure is still found on main; (C) no change, check the runs of main by hand after each merge.
- **Why**: The failure moves to the pull request, where it is seen and fixed before the merge, with every finding in one run.
- **Consequences**: about one or two minutes more of CI per pull request, free on a public repository. A pull request can turn red for a vulnerability published that day that has nothing to do with its change; it is the same finding that would block the publication anyway, and it is dealt with in that pull request (a patch, or an exception with its reason). T22.2 covers it.

<a id="d-241"></a>
### D-241 The demo answers through read-only endpoints of the same API, which save nothing

Date: 2026-12-20 · Step: F8 (8.2) · Status: Active (extends [D-113](#d-113) to [D-115](#d-115))

- **Context**: the public demo must answer real loans and "what if" changes with the real code of the system. `/predict` saves every answer in `serving.predictions`, which the monitoring and the business value read, and it needs the investor's key.
- **Decision**: (A) two endpoints in the same API, `GET /demo/loans/{loan_id}` and `POST /demo/what-if`, with no key. They read the stored prediction of the loan and score changed copies of its listing with the same functions as `/predict` (cleaning, features, models, explanations), but write nothing except the row of `serving.requests` every request leaves (endpoints `/demo/loans` and `/demo/what-if`). They never read a threshold, since a missing one would raise the alert of [D-225](#d-225).
- **Alternatives considered**: (B) `/predict` as it is: the demo would fill the tables the monitoring reads with made-up loans, and the key would sit in a public page; (C) a separate demo service: the same code in a second deployment to keep in step.
- **Why**: One code path for real and demo answers, and nothing of the system can be changed from the demo. The "what if" answers cannot pollute anything: T69.3 makes sure.
- **Consequences**: T69.1 to T69.3 and T69.6 to T69.8. A guard (T69.8) lists every route without a key: only the two health checks and the two demo endpoints. In AWS the demo endpoints sit behind the password of the session ([D-188](#d-188)), like the rest.

<a id="d-242"></a>
### D-242 The demo answers each loan with the models of its month, beside the champion of now

Date: 2026-12-20 · Step: F8 (8.2) · Status: Active

- **Context**: a loan of 2015 was scored in 2015 by the champions of then. The champion of 2018 was trained on loans up to about mid 2015 (the labels arrive 41 months late), so it may have learnt from the very loan it is asked about.
- **Decision**: (A) the answer of the time is the first prediction stored for the loan, with its versions; a "what if" is scored with those versions, loaded from the registry by number into a cache of their own (at most 16 models, the oldest unused goes first; a version that cannot be loaded answers 503 and never touches the champions in use). Beside it, the current champion scores the same listing, and the file of the demo says whether the champion's training set holds that loan (`seen_in_training`).
- **Alternatives considered**: (B) only the models of the time: honest, but loses the story of how the models changed; (C) only the current champion: simpler, but it would answer loans it learnt from as if they were new.
- **Why**: It shows what the system knew when it decided, and makes the leakage of the champion visible instead of hiding it.
- **Consequences**: T69.4 (the models of the time, trained before the loan's month) and T69.5 (the flag read from the real training set). On the photo the two answers already differ (a 2015 loan: PD 11.3% then, 17.1% now), which opens the story of concept drift.

<a id="d-243"></a>
### D-243 A visitor may change five values of a loan, inside the limits a person could have

Date: 2026-12-20 · Step: F8 (8.2) · Status: Active

- **Context**: the "what if" must be understood by a general audience, not only by people in credit risk, and must not overwhelm. The PD has a guaranteed direction for its constrained inputs ([D-080](#d-080)); the LGD has none.
- **Decision**: (A) five values, the most important of the PD that anyone understands (mean contribution on 3,000 loans of 2015-06: income 0.18, FICO 0.12, inquiries 0.11, DTI 0.09, amount 0.09): yearly income, credit score, credit applications in the last 6 months, debt payments as % of income (each with a guaranteed direction), and the loan amount (no guarantee, said so). Limits: income 1,000 to 1,000,000 $, FICO 300 to 850, inquiries 0 to 20 (whole numbers), DTI 0 to 100%, amount 1,000 to 40,000 $. A credit score `v` is delivered as the range `v - 2` to `v + 2` of Lending Club, so the model's midpoint is `v`. Every other field, an unknown one or a value outside the limits gets a 422, and the changed listing goes through the rules of the delivery contract like any other.
- **Alternatives considered**: (B) the same with revolving utilisation instead of the amount; (C) only three values. The term and the interest rate, though important, are set by Lending Club, not by the borrower, and are left out.
- **Why**: At most five, the most important and plainest, each explained on the page.
- **Consequences**: T69.6. The export checks the direction of the four guaranteed values on every loan of the sample (T69.12).

<a id="d-244"></a>
### D-244 The demo's sample and labels come from the official measurement, with a fixed rule

Date: 2026-12-20 · Step: F8 (8.2) · Status: Active

- **Context**: the demo must be honest: failures shown and labelled, never hand-picked, and every number must agree with the measured result. The photo stored its thresholds at the aim of its build, while the official measurement decided at 1.4 x K ([D-317](#d-317), [D-318](#d-318)): the stored "passes" of a loan is not the official decision.
- **Decision**: the labels are the decisions of the official measurement: the export runs the same code (`business_value.checks` and `business_value.ladder`) and stops unless the model and grade investors give back `result.json` exactly, to the last digit. Each loan of the holdout with a known outcome gets one of four labels: good buy (bought, paid), bad buy (bought, defaulted: a miss of the model), good skip (not bought, defaulted), missed opportunity (not bought, paid), with the gain of its 25 $ note, its realised annual return and what the grade investor did. The sample: stratified by grade, outcome and the two decisions; at least 3 loans of every stratum, the rest of 300 in proportion to size by largest remainders, chosen at random inside each stratum with seed 8. The page shows the real proportions of the whole holdout beside those of the sample.
- **Alternatives considered**: (B) loans picked by hand: telling, but chosen; (C) 500 at pure random: honest but rare cases (a G grade bought by the model) may not appear.
- **Why**: honest results, always with their explanation, are what the page has to show.
- **Consequences**: T69.9 and T69.10. The labels judge decisions, not single predictions: a PD of 8% that defaults is one of the 8 in 100.

<a id="d-245"></a>
### D-245 The file of the demo is made by the real system, on the photo, in a workflow of GitHub

Date: 2026-12-20 · Step: F8 (8.2) · Status: Active

- **Context**: the static page reads one precomputed file. It must come from the official photo of 2018-10 (the one measured), cost nothing, and be the same as what the live API answers in a session in AWS.
- **Decision**: (A) a workflow by hand, `demo-file`, like `business-value` ([D-315](#d-315)): with the read-only role it downloads, with their hashes, the dumps of the system's database and of MLflow's and the models of the current photo (never Prefect's database, the listings delivered, nor the source), restores them into a Postgres of the runner and serves the system's own MLflow and API there. The export (`credit_risk.simulator.demo_file`, with the simulator since it reads the final outcomes, T1.11) asks the API's demo endpoints over HTTP, downloads only the training sets of the champions, writes the file, and then asks every answer of the file again of the live API: they must be equal bit for bit. Only the file and its log leave the runner.
- **Alternatives considered**: (B) a full local rehearsal (6.5 h) to rebuild the photo on the cloud machine; (C) a session in AWS (about 0.6 to 1 $).
- **Why**: About 2.5 GB of reading from S3, inside the free 100 GB of transfer a month of the account: 0 $. The real system answers, so the file cannot drift from the code.
- **Consequences**: T69.11 and T69.15. The file goes into the repository in a pull request. The download needs the photo of 2018-10 promoted; no AWS resource is created.

<a id="d-246"></a>
### D-246 The public demo: a layered story, a static page at no cost, the full system on request

Date: 2026-12-20 · Step: F8 (8.1) · Status: Active

- **Context**: F8 builds a real interface for a public demo (LinkedIn, recruiters, interviews), with no monthly fee and under the owner's control. Free hosts that run Python now need paid plans or sleep (late 2026).
- **Decision**: the story goes in layers: first "the loan and the money" (the question, the measured result, a good loan, a bad buy, a slider of income), then, in an interview, the live system. The public demo is a static page on GitHub Pages (0 $), precomputed by the real system ([D-245](#d-245)); one interface reads either that file or the live API of a session in AWS, with a test that both give the same. By default a recruiter gets the page, a video and the repository; the full system in AWS opens on request, in a session the owner starts, and the page says so in a visible call to action ("Contact me and I will open a private session"). All text of the page is in English; no free text field of a loan is ever published (job title, description, title). The fall of the investor's return across cohorts (same grade, lower rates and more defaults in 2015: concept drift) is told in the interview layer.
- **Alternatives considered**: a live demo on a free Python host (sleeps, or needs a paid plan for new accounts); an always-on mini API (a cost that abuse could raise); the model in the browser (a second implementation to keep in step).
- **Why**: The page costs nothing and cannot be abused; the real system is shown when it matters, under the owner's control.
- **Consequences**: steps 8.3 (interface), 8.4 (the page), 8.5 (the full session with Telegram alerts), 8.6 (video, README, LinkedIn).

<a id="d-247"></a>
### D-247 Each loan of the demo shows the system against the grade, with the bar of the month and a reason

Date: 2026-12-21 · Step: F8 (8.3) · Status: Active (extends [D-244](#d-244))

- **Context**: the page of one loan has to answer "why did the grade not buy it?": a bare "skipped" reads as a claim that suits the system. Comparing the models of then with today's champion does not say which one is right either: one loan cannot tell, and the champion learnt from the loans of 2015.
- **Decision**: the page of a loan compares the two fair rivals, the system and the grade, both with only what was known in the loan's month. The file gives, for each of them, the expected return it decided on (rounded as the measurement rounds it, [E-206](errors.md#e-206)), the bar of its month and one of three reasons: bought; below the bar; at the bar or above, but the month's K notes were already bought (the bar aims at 1.4 x K and the notes are bought in id order, [D-317](#d-317)). For the grade it also gives the chance of default and the loss of the grade baseline of the month's rule. The reasons come from the very purchases of the measurement (`value.buy_by_threshold`), and the export stops if the rule is not the month's, if the system's stored score is not the expected return the API answers, or if the grade baseline does not give the grade's stored score. Today's champion stays as a short note. A section of "How it works" explains the two investors: the same money, the same loans, the same formula, each with its own bar; only the risk that goes into the formula differs.
- **Alternatives considered**: a general section only (the reason of each loan stays unexplained); the numbers only (without the common rules they do not show that the comparison is fair); three columns with the champion (its bar in 2015 would need whole months scored again, and it learnt from the loans).
- **Why**: A reader sees who got each loan right, and every number is tied to the official measurement, so it cannot be tuned in favour of the system.
- **Consequences**: three new tests (T69.16 to T69.18) and T69.13's fixture holds the new fields; the file is exported again by the workflow `demo-file` (0 $).

<a id="d-248"></a>
### D-248 The demo site is plain HTML, CSS and JavaScript, with no build step and nothing asked of other sites

Date: 2026-12-21 · Step: F8 (8.3) · Status: Active

- **Context**: the public demo is a static page on GitHub Pages ([D-246](#d-246)). It must last years without upkeep, and the story should unfold as the reader scrolls.
- **Decision**: five pages in `web/` (the first page, the loans, one loan, "Try it yourself", "How it works"), written in plain HTML, CSS and JavaScript, with no framework and no build step. Charts are SVG drawn by the pages' own code. Motion is sober and only decorates: figures appear and hand arrows draw themselves as they enter the screen (IntersectionObserver); with "reduced motion" nothing moves and everything is drawn at once. The fonts (Fraunces, Inter, Caveat, under the SIL Open Font License, licences beside them) are served by the site itself. A page asks nothing of any other site: no CDN, no analytics, no cookies.
- **Alternatives considered**: React or Svelte with Vite (a build and dependencies to keep up to date); pages generated with Jinja and JavaScript for the sliders (two ways of writing the same page).
- **Why**: Nothing to build or update; no third party learns who visits.
- **Consequences**: T70.1 fails if a page asks anything of another site; T70.8 checks the pages without motion.

<a id="d-249"></a>
### D-249 The look and the voice of the demo site: a notebook with hand notes, told in the third person

Date: 2026-12-21 · Step: F8 (8.3) · Status: Active

- **Context**: the look was chosen among examples of the same first page in five looks. The first ones "looked made by AI"; the first person ("I built...") read the same way.
- **Decision**: dark green bands (#0b2b26) alternate with light bands of graph paper (#f4faf7); green and mint for the system, sage for the grade, coral and red for errors and hand notes. Titles and figures in Fraunces, text in Inter, and Caveat only for short hand notes on the figures, as in a notebook (Fig. 1, Fig. 2). The system is the protagonist and the text is narrated: no first person except the call "Contact me", no ids of the repository, no long dashes. The author is named once, with a line on the role: "Juan Garrido García, data scientist, PhD. Designed the system, made every decision and orchestrated the AI agents that wrote the code." The grade is always on show as the rival to beat. Colours pass the contrast of WCAG AA.
- **Alternatives considered**: editorial white, all dark, a Swiss "instrument"; mixes of them; the first person.
- **Why**: compared look by look on a design canvas.
- **Consequences**: T70.7 guards the words and T70.8 the contrast; the red became #bf4526 ([E-139](errors.md#e-139)).

<a id="d-250"></a>
### D-250 What each page of the demo site shows

Date: 2026-12-21 · Step: F8 (8.3) · Status: Active

- **Context**: each page was chosen among two or three drawn options, with the real data.
- **Decision**:
  - **First page**: the question, a time line (seven years learnt, then month by month, the clean test inside), the loop of five steps, Fig. 1 (the system against the grade on the clean test, from `result.json`), Fig. 2 (what happened to all the loans of the test), the counts of decisions, errors and tests, and the call to ask for a live session.
  - **The loans**: a map of the 300 loans (expected return at the time against real return, coloured by verdict, bigger when the system bought) above cards with filters by verdict.
  - **One loan**: its journey (listed, judged, decided, outcome), the system against the grade with the bar of the month and why each bought or skipped it ([D-247](#d-247)), and today's champion as a note that warns when it trained on the loan.
  - **Try it yourself**: the five values of [D-243](#d-243) on sliders. Each step shows the answers the system gave (chance of default, loss if it defaults, expected loss, expected return, each with its value on the real loan) and the decision against the month's bar. One change at a time: moving a slider puts the others back, because the file holds the answers to single changes. No curve beside a slider: it would repeat what the slider shows. The four values with a promised direction ([D-080](#d-080)) say "guaranteed for the chance of default", because the loss has no such promise.
  - **How it works**: the monthly loop as a ring; the bar in three pictures (the budget is 10% of last month's loans, the loans of last month ranked by expected return, buying as loans arrive until the money runs out); the table of the fair comparison, where only the estimate of risk differs; why the number can be trusted; what the page is.
- **Alternatives considered**: a table or cards alone for the loans; a report or a "then and now" for one loan; curves beside the sliders.
- **Why**: compared page by page on the same canvas.

<a id="d-251"></a>
### D-251 The site publishes copies of the official files, checked by their hash, and a closed list of files

Date: 2026-12-21 · Step: F8 (8.3) · Status: Active

- **Context**: every number on the site must be the one the system produced, and the site must not publish anything else by mistake.
- **Decision**: `web/data/` holds three files: `loans.json`, the file of the workflow `demo-file` (run 50773989896, sha256 1801b9dad777d8d81566dcba34b6284b73d2ab6ebae99593d9c29a850ceaab47); `result.json`, a copy of `reports/business_value/result.json`; and `site.json`, the facts that are not results: the contact link (written only there), the loan of the examples, the counts of decisions, errors and tests, and the hash and run of `loans.json`. No result is written in the code of the pages. The site publishes a closed list of files.
- **Alternatives considered**: fetching the file from the workflow when publishing (a build step, [D-248](#d-248)); the numbers written in the pages.
- **Why**: what a visitor sees can be traced to the system, and an edited file fails a test.
- **Consequences**: tests T70.2, T70.6, T70.7 and T70.11. A new export changes the file, its hash and run here and in `site.json`. The hooks of pre-commit let `loans.json` pass their limit of 1 MB and never rewrite the data files.

<a id="d-252"></a>
### D-252 The tests of the site in a browser run in a workflow of their own

Date: 2026-12-21 · Step: F8 (8.3) · Status: Active

- **Context**: the tests T70 open the pages in Chromium, as T32.8 does, but need no Docker.
- **Decision**: the browser tests live in `tests/web/` (marker `web`, `make test-web`) and run in a workflow of their own, `site.yml`, on every pull request and push to main that changes the site, its tests or the dependencies: the site served by a static server of Python, the official data, Chromium, and axe-core (MPL 2.0, through the development dependency `axe-playwright-python`) for accessibility. The guards that need no browser (T70.6, T70.7, T70.11) are unit tests, run in CI with the others.
- **Alternatives considered**: a new job of `ci.yml` (it would join the seven checks every pull request waits for, and the images would wait for the site to be published); inside the job `integration` (it waits for Docker and the images).
- **Why**: a fault of the site is reported on its own and fast, and the images of the system do not depend on it. Step 8.4 publishes the page from the same workflow.
- **Consequences**: the check is not required by the ruleset of main (a check that runs only when its files change cannot be); T70.6 and T70.11 still stop a change of the data in CI.

<a id="d-253"></a>
### D-253 The demo site is published on GitHub Pages by its own workflow, only after its browser tests

Date: 2026-12-21 · Step: F8 (8.4) · Status: Active

- **Context**: the public demo is a static page at no cost ([D-246](#d-246)). On a free account GitHub Pages serves only public repositories; The repository was made public. Pages serves a branch only from its root or from `docs/`, not from `web/`.
- **Decision**: the workflow `site` gains a job `deploy`. On main, once the browser tests of the same run pass, it publishes exactly `web/` with the official actions of Pages (`configure-pages`, `upload-pages-artifact`, `deploy-pages`, pinned by commit), and then downloads `data/loans.json` from the live site and fails unless its hash is the one in `site.json`. The job asks for the token GitHub Pages needs (`pages: write`, `id-token: write`); no role of AWS trusts it. The source of Pages is set once by the owner in the settings of the repository: "GitHub Actions".
- **Alternatives considered**: a job that pushes the site to a branch `gh-pages` (it needs write access to the repository, and a branch of copies); moving the site to `docs/` (mixed with the documents, and published with no test).
- **Why**: Only a tested site goes live, with the least access, and the live data is checked against the official file.
- **Consequences**: T39.3 allows this one token outside AWS; T70.12 guards the job. The address is https://juangarridogarcia.github.io/credit-risk-mlops/.

<a id="d-254"></a>
### D-254 The real path up to T0 runs on every pull request too, with the real file from the cache of Actions

Date: 2026-12-21 · Step: F8 (after [E-143](errors.md#e-143)) · Status: Active (amends [D-176](#d-176))

- **Context**: [D-176](#d-176) ran the README's real path up to T0 (T38.5) only weekly, to spare pull requests the 1.6 GB download. [E-143](errors.md#e-143) showed the cost: a pull request changed what the buy rule logs, and the stale reference was found by the weekly run five days later, then missed for another week.
- **Decision**: (A) `ci.yml` gains a job `reproducibility` that runs T38.5 on every pull request of the repository and on main, and `publish` waits for it. The real file is restored from the cache of Actions, keyed by `credit_risk.simulator.io.SOURCE_SHA256`; `make data` downloads it from Kaggle only when it is missing, and the file is checked against that hash when it is read, so a wrong cache fails the test. Pull requests from forks have no Kaggle secret, and the job does not run for them. The weekly workflow stays as it was, with a fresh download and no cache, so a change of the source on Kaggle is seen too. T38.6 guards the wiring.
- **Alternatives considered**: (A') compare only the names of the metrics on the made-up world of the job `e2e`: cheap, but the names of the runs and some metrics depend on which model wins on those data, so it would fail for no reason; (B) only update the reference: main green again, and the same blind spot left.
- **Why**: It is the only exact guard: the pull request that changes the result is the one that fails.
- **Consequences**: about 6 more minutes of runner time per pull request, in parallel with `integration` (about 27 minutes), so the wait is the same; the repository is public, so the minutes are free. The file takes 1.6 GB of the 10 GB of cache; a cache unused for 7 days is evicted, and the next run downloads it again. A Kaggle outage on a cache miss turns a pull request red until it is run again.

<a id="d-255"></a>
### D-255 The site leads the visitor through four numbered steps, each page ending with a band to the next

Date: 2026-12-21 · Step: F8 (review of the live site) · Status: Active

- **Context**: the review of the live site showed that each page ended with nothing pointing on: a visitor reached the end of the first page and stayed there. The visitor should be led, in order, through the first page, How it works, The loans and Try it yourself.
- **Decision**: (A) the menu numbers the four steps in that order and marks the current one; pages 1 to 3 end with a band "Next, step N of 4" that leads to the next page. The page of a loan belongs to step 3 and its band leads to trying that same loan. The last step has no band.
- **Alternatives considered**: (B) one long page with the four parts: scrolling is all it takes, but the map and the sliders get cramped and a part cannot be linked; (C) a first page with a preview of each part: more to maintain and no clear order.
- **Why**: A clear path with little change, light pages and direct links that keep working.
- **Consequences**: T70.13 checks the menu, the bands and their order in a browser.

<a id="d-256"></a>
### D-256 One band of the first page is in the author's voice and signed; the counts of decisions, errors and tests leave the site

Date: 2026-12-21 · Step: F8 (review of the live site) · Status: Active (amends [D-249](#d-249); amended by [D-258](#d-258))

- **Context**: the first page had a band with the counts of decisions, errors and tests, and one example of each. The counts change with time and the example of an error (a field missing from the list of the demo file) adds nothing; the band should show the method and the control over the project. A first draft in the narrated voice read as impersonal ("by a person").
- **Decision**: the band is rewritten in the first person and signed "Juan Garrido García": "I made the decisions. AI agents wrote the code. Nothing taken on trust.", a paragraph on how the work was done, and three short pillars (I decide, AI agents build, Tests guard). It is the only place of the site in the first person; everywhere else the system tells its story. `site.json` no longer holds counts.
- **Alternatives considered**: keeping the counts with an automatic check (they still change, and numbers are not the point); the narrated voice in this band (impersonal and ambiguous).
- **Why**: a first person who signs says without doubt who made the decisions.
- **Consequences**: T70.7 drops the check of the counts and allows the first person only in the exact sentences of the band, listed in the test; T70.13 checks, on what a visitor reads, that the first person appears only inside the signed band; T70.6 has one key fewer in `site.json`.

<a id="d-257"></a>
### D-257 The loans where the system and the grade disagreed carry a gold ring, on the map and on the cards

Date: 2026-12-21 · Step: F8 (review of the live site) · Status: Superseded in part by [D-258](#d-258) (blue, not gold)

- **Context**: the loans where the system and the grade made different calls are the ones that show the difference between them, but a visitor had to open loan after loan to find them. In the sample of 300 there are 82: the system was right in 42 and the grade in 40, close by chance and by the stratified sample (31% of defaults against 15% in reality).
- **Decision**: the page keeps its layout; those 82 loans get a gold ring on their dot of the map, drawn on top, and a gold border on their card, and the legend says what the ring means, how many there are, and that each side wins some of them while the clean test on every loan of the period says who wins overall.
- **Alternatives considered**: a section of its own with both sides (more to read, the page changes); a filter on at the start (the grade's wins hidden behind a click); a few chosen stories (looks selective).
- **Why**: the important loans stand out without hiding any of them.
- **Consequences**: T70.3 checks that exactly those loans have the ring, on the dot and on the card, and that the legend gives their number.

<a id="d-258"></a>
### D-258 Second review of the live site: a blue ring named "Disagreed" with its own filter, the band without signature, fewer small titles, no buttons in the hero

Date: 2026-12-21 · Step: F8 (second review of the live site) · Status: Active (amends [D-256](#d-256), [D-257](#d-257); amended by [D-259](#d-259))

- **Context**: a second review of the published site, after [D-255](#d-255) to [D-257](#d-257).
- **Decision**:
  - The ring of the loans where the system and the grade disagreed is blue, not gold, with a white line between it and the dot: gold looked bad on the red dots of the defaults. It has a name in the legend like the four verdicts, "Disagreed", with its text to the right, and its own button among the filters, which shows those loans whatever their verdict. Wherever one loan is shown alone (its page, its Try it yourself), the box of its grade has the same blue frame when it is one of them.
  - The band of the author keeps its text but loses the handwritten signature, and one sentence of its paragraph, which repeated the third pillar, now says that every error was written down with its cause and its fix.
  - The small line above a title stays only where it leads back (the page of a loan to all loans, Try it yourself to its loan); on How it works and The loans it repeated the title.
  - The hero of the first page loses its two buttons, which the numbered steps and the band "Next" made redundant; the byline stays.
  - The note "74% missed is not a failure" is in the red of the other hand notes, and the arrow of the loop is drawn whole also when the page animates it.
  - Versioned addresses for the files of the site, against browsers that keep an old script for up to ten minutes after a publication, were considered and left out: the site changes rarely and has few visitors at once.
- **Why**: each change answers one point of that review.
- **Consequences**: T70.3 checks the blue ring, the legend and the filter; T70.4 and T70.5 the frame of the grade on the 300 pages of each kind; T70.7 holds the new sentence; T70.13 no longer looks for the signature and allows a small line above a title only with a link back.

<a id="d-259"></a>
### D-259 Review by first readers: the band of the author right after the opening, "the bar" becomes "the minimum return", Lending Club is explained where it first appears

Date: 2026-12-21 · Step: F8 (review by first readers) · Status: Active (amends [D-256](#d-256), [D-258](#d-258))

- **Context**: the live site was tested with readers outside the field, as a first test with a general audience. They understood the project and liked it, and made three points: who is behind the system should be clear from the start, "the bar" was confusing until they reached its explanation, and Lending Club was never explained.
- **Decision**:
  - The band of the author moves from the end of the first page to right after the opening and its timeline, before the loop of the system: it is the first thing read after the headline, the result and the byline. Its title says the verb of the role: "I made the decisions. I orchestrated the AI agents that wrote the code. Nothing taken on trust."; the rest of the band is unchanged. The byline keeps its text, with "Data Scientist, PhD" capitalised as a title next to a name; it already says that the author orchestrated the AI agents that wrote the code. Putting the band above the headline was rejected (the reader would meet "I made the decisions" before knowing about what), and merging it into the opening was tried and turned down.
  - "The bar" is called "the minimum return" everywhere a visitor reads it: it is exactly what it is (the lowest expected return the system buys that month) and the name of the field inside the system. "Threshold" was rejected as technical and silent on what it bounds. In "Why grade?", "the honest bar" becomes "the honest test". The key `bar` of the data file is not a word a visitor reads and stays.
  - The sentence under the headline says what Lending Club is, at its first mention: "a US website where anyone could lend money to other people, loan by loan".
- **Why**: each change answers something the first readers said.
- **Consequences**: T70.4 and T70.5 expect the new words; T70.7 holds the new title of the band; T70.13 checks that the band is the first section after the opening and its timeline and starts within the first screen of a laptop, that the byline begins "Juan Garrido García, Data Scientist, PhD.", and that no page shows the word "bar".

<a id="d-260"></a>
### D-260 In a live session the API serves the demo site itself, and Try it yourself asks the running models

Date: 2026-12-22 · Step: F8, step 8.5 · Status: Active (extends [D-241](#d-241), [D-248](#d-248))

- **Context**: the published site is precomputed: it holds one change at a time, at fixed values. In an interview the visitor should see the real system answer.
- **Decision**: the API serves `web/`, copied into its image, at its own address. The files are the published ones, byte for byte, but for `live` in `data/site.json`, which the API sets to true. With it, Try it yourself sends every move to `POST /demo/what-if`: several changes at once, any value between the ends of each slider. The result is on top, across the page, and stays in sight. One question is asked at a time and the last position of the sliders wins; when no answer comes the numbers go away and the page says so. The same 300 loans are shown.
- **Alternatives considered**: the site of GitHub Pages calling the API (the browser would need permission between two sites, and an address that changes with every session); no live interface, only the tools (nothing a visitor can touch). For the loans: any loan of the system, but the API gives no decision, rival nor outcome for a loan outside the file, and the photo keeps thresholds at 1.0 x K while the measurement uses 1.4 x K ([D-317](#d-317)), so a page of another loan could contradict the published one. For the result: at the right of the sliders, which left the page lopsided.
- **Why**: One site to maintain, no new service, no cost, and it goes on and off with the session.
- **Consequences**: each page is a route from a list closed at start, not one mount at `/`, so what the API answers to an unknown path does not change. The workflow `site` also runs when `api/site.py` changes. T71.1 to T71.4; T69.8 and T70.6 changed.

<a id="d-261"></a>
### D-261 The live demo site has a password of its own, apart from the one of MLflow, Prefect and Grafana

Date: 2026-12-22 · Step: F8, step 8.5 · Status: Active (amends [D-188](#d-188))

- **Context**: since [D-188](#d-188) the API had no password in front, because its endpoints have keys. The two endpoints of the demo have none ([D-241](#d-241)), and the summaries of the workflows, with the addresses, are public because the repository is. MLflow and Prefect have no login of their own, so whoever has their password controls the system.
- **Decision**: a second password, new in every session (`/credit-risk/demo-password`, user `guest`), in front of the address of the API, checked by a CloudFront function like the first one. The keys of the API stay behind it; the services of the system call the API by its private name and never meet it.
- **Alternatives considered**: the same password for everything (giving it to a visitor would open Prefect and MLflow); none (anyone who reads the summary of a run could use the live site).
- **Why**: It can be given to an interviewer without giving the system.
- **Consequences**: from outside, the API now answers 401 as the others; that it is healthy is still read from ECS and from the load balancer. T42.2 and T43.3 changed.

<a id="d-262"></a>
### D-262 The bot of Telegram is kept only in Parameter Store, written by hand once, and a session without it goes on

Date: 2026-12-22 · Step: F8, step 8.5 · Status: Active (completes [D-148](#d-148) in AWS)

- **Context**: Grafana could already send to Telegram ([D-148](#d-148)), but no session in AWS had the token.
- **Decision**: the owner writes two SecureString parameters once by hand, `/credit-risk-telegram/bot-token` and `/credit-risk-telegram/chat-id`. Terraform names them and never reads them, so no value reaches its state. They carry no tag of the project, so no destroy, sweep or kill switch takes them. Before anything is created, the session asks whether both exist (their description, never their value): with both, Grafana gets them; with one missing, the session goes on without Telegram and its summary says so. A session that builds the photo never gets them.
- **Alternatives considered**: a secret of GitHub (one more copy of the token, in a public repository's settings); no Telegram in AWS; stopping the session when the bot is missing (a demo does not need it).
- **Why**: An ECS task that names a parameter that does not exist never starts: the session would fail after being paid for.
- **Limits**: the read-only role of GitHub ([D-181](#d-181)) can read Parameter Store, so a workflow of this repository could read the token; only who can write to the repository can add one. The token gives nothing but the bot, and is revoked from Telegram at once.
- **Consequences**: standard parameters are free, and the messages leave through the NAT the session already has. T42.17, T43.18 and T32.11 new; T42.13 and T43.4 changed.

<a id="d-263"></a>
### D-263 The phone gets every warning and error of the session, and nothing older than its database

Date: 2026-12-22 · Step: F8, step 8.5 · Status: Active (amends [D-148](#d-148))

- **Context**: the rule of Grafana sent the alerts of the last 7 days. A session from a photo younger than that would send its whole history to the phone at once (the photo of October 2018 holds 109 warnings and errors).
- **Decision**: only alerts raised since the database server started, and still of the last 7 days: `greatest(now() - interval '7 days', pg_postmaster_start_time())`. In AWS the database is made with the session, and the alerts a photo brings keep their old times.
- **Alternatives considered**: only errors; everything of the 7 days as before; the start of the session as a variable of Grafana (one more value to carry through the workflow, Terraform and the container).
- **Why**: the phone should get every warning and error of the session and nothing older; the start of the server says when the session began with nothing to pass.
- **Consequences**: on a local machine, an alert raised just before Postgres restarts and not yet sent is only shown in Grafana. T32.4 changed.

<a id="d-264"></a>
### D-264 The documents state facts and reasons, in an impersonal voice

Date: 2026-12-22 · Step: F8, step 8.5 · Status: Active (amends [D-033](#d-033))

- **Context**: many entries told who chose, asked or approved something. Read as a whole, the logs sounded like minutes of a conversation, not like the documents of a repository.
- **Decision**: every `.md` says what was decided, when, and why, and what was rejected and why, without naming who said it, and so do the comments and headers of the code. Authorship is stated once, in the README. The wording of the entries already written is changed; their content, dates, alternatives and results are not.
- **Alternatives considered**: only for new entries, leaving the old ones (two voices in the same file).
- **Why**: a reader looks for the reason of a decision; who spoke adds nothing.
- **Consequences**: the rule that a decision is never rewritten holds for its content.

<a id="d-265"></a>
### D-265 The gate of Trivy blocks only on findings that have a fixed version

Date: 2026-12-22 · Step: F8, step 8.5 ([E-145](errors.md#e-145), [E-146](errors.md#e-146)) · Status: Active (amends [D-135](#d-135), [D-240](#d-240))

- **Context**: main failed twice in one day on vulnerabilities published hours before, none with a fixed version. The only possible answer was one more exception, a pull request and another hour of CI, with the next finding free to stop it again. Of the 30 exceptions, 18 said only that there was no fix.
- **Decision**: (A) `ci/scan.sh` passes `--ignore-unfixed` to Trivy: a HIGH or CRITICAL finding blocks when a fixed version exists and it is not listed in `.trivyignore.yaml`. The weekly scan of the published images does not pass it, so it shows every finding, with or without a fix.
- **Alternatives considered**: (B) keep the rule and write five more exceptions: every finding is read by hand, but the same stop can come back the next day; (C) report and never block: nothing stops main, but an image with a serious flaw that already has a fix could be published unseen.
- **Why**: a gate is useful when there is something to do about it. With this rule a block always means there is a version to update to, or a reason to write why it cannot be taken yet.
- **Consequences**: 12 exceptions are left, all fixed at the source and waiting for an official image or binary. A serious finding with no fix no longer stops a publication: it is seen only in the weekly scan, which reports without failing ([D-235](#d-235)). When Debian or a library publishes a fix, the gate blocks until it is taken, so main can still stop on a finding newer than its pull request. T22.2 covers it.

<a id="d-266"></a>
### D-266 The README is a visual showcase; the commands and the summary of the project have their own documents

Date: 2026-12-22 · Step: F8, step 8.6 · Status: Active (amends [D-035](#d-035))

- **Context**: the README had grown with every phase until it held the pitch, the manual of every command, the guide of AWS and the summary of the decisions at once, with no picture and no way into the live demo.
- **Decision**: (A) the README shows the project in one visit: a cover that opens the live demo, who led it and how, the architecture and the deployment first, the demo, the result, how it is watched and the block to run it. The commands and the guide of AWS move to [`docs/running.md`](running.md); the problem, the parts, the first results, the decisions by theme, the limits in full and the map of the repository, to [`docs/overview.md`](overview.md). GitHub does not let a README choose its letters, so its titles, texts and buttons are pictures in the style of the site, each with its words in `alt` and a second version for phones; the commands stay as text, to be copied. `make readme-images` draws them all from the pages in `docs/images/source/` and from `web/`. The README gives no count of tests, decisions or errors.
- **Alternatives considered**: (B) keep the README as it was and add pictures at the top: less work, but the pictures lead into a manual; (C) the pictures with plain text between them: easier to edit and to search, but the text looks foreign to everything around it; (D) a short README that only links to the site: nothing to keep in step, but whoever reads only the repository sees nothing.
- **Why**: a first visit lasts a minute or two and decides whether there is a second one. Counts change with every pull request and say little without their context.
- **Consequences**: the three blocks the tests read (`e2e`, `repro` and `business-value`) stay in the README, so its commands are still the ones run on every pull request. The table of the state by phase is gone: the [tracking sheet](technical.md#1-tracking-sheet) has it. The text of the README cannot be searched or copied on the page, and changing a word means editing it in `docs/images/source/`, drawing again and copying it to its `alt`; no test checks that both agree. The badges under the cover are live: they turn red when their workflow fails on main.

<a id="d-267"></a>
### D-267 The publisher repeats a call to the registry that fails for a reason that passes

Date: 2026-12-22 · Step: F8, step 8.6 ([E-108](errors.md#e-108), [E-147](errors.md#e-147)) · Status: Active

- **Context**: twice in ten days the registry of GitHub answered "unknown blob" to a push, with every test passed. Main stayed red and without the images of its commit until somebody ran the job again.
- **Decision**: (A) `ci/publish.py` tries every call to the registry (push, pull, tag and digest) up to three times, waiting 5 and 20 seconds, when the answer is one of a short list of failures that pass: an unknown blob, a server error, a timeout or a cut connection. Each failure is written in the log. Any other answer, a permission for example, stops at once.
- **Alternatives considered**: (B) leave it and run the job again by hand: no code, but the badge of the README stays red for a failure that is not of the project; (C) run the whole job again from the workflow: it would also hide a failure of the smoke test, which must never be tried until it passes.
- **Why**: repeating these calls is safe, because a push sends the same image and the others only read or move a tag to where it was going. The checks of the publisher do not change: the image pulled back must still be the one tested.
- **Consequences**: a real outage of the registry still stops the publication, after 25 seconds more. T22.8 covers it.

<a id="d-268"></a>
### D-268 The message of the phone is a headline and one plain sentence, written by the code beside each alert

Date: 2026-12-29 · Step: F8, step 8.6 ([E-148](errors.md#e-148)) · Status: Active (amends [D-148](#d-148))

- **Context**: Telegram had only been tried with a webhook in its place. The first real messages, in the session of 2026-12-29, were the default text of Grafana: labels, technical names and links of several lines, with its marks of bold shown as asterisks.
- **Decision**: (A) a headline, the month and one sentence that anyone understands, with its number and its limit, and a short link to the dashboard that explains it. `credit_risk/phone.py` holds the words of every kind that is delivered; `alerts.record` writes them in two new columns of `ops.alerts` (`headline`, `sentence`), and Grafana only puts them together (`grafana/provisioning/alerting/templates.yaml`), the same text for Telegram and for the webhook of the tests.
- **Alternatives considered**: (B) a headline and a card of values (cohort, term, value, limit): more exact, but it has to be decoded; (C) the technical message without the labels: the least work, and still written for who knows the code. For where the words live: in the template of Grafana, where they could only be tested by reading the template and would need every value as a label.
- **Why**: an alert is read in two seconds, on a phone, to decide whether to open the dashboard. The exact message, with versions and intervals, stays in the dashboard and in the logs.
- **Consequences**: a new kind of alert needs its words, or T30.5 fails. An alert is never lost for its words: if they cannot be made, its technical message is sent and the log says so. If Grafana itself cannot read the database, the phone says that. The photos made before the change have the two columns empty, and their alerts are never sent ([D-263](#d-263)).

<a id="d-269"></a>
### D-269 The README shows real captures of a session in AWS, drawn from files of the repository

Date: 2026-12-29 · Step: F8, step 8.6 · Status: Active (extends [D-266](#d-266))

- **Context**: the README said that the system runs in AWS, watches itself and keeps every model on record, and showed it only with drawings. The cloud is on demand ([D-178](#d-178)), so a visitor cannot open it to check.
- **Decision**: (A) three captures of the session of 2026-12-29, framed like the rest of the README: the services in Amazon ECS under "Deployed, not just trained"; two panels of Grafana and the model registry under "It watches itself". There, an animation goes through one month in Prefect, one step at a time, each with its plain words. The captures are kept cropped in `docs/images/source/captures/`, and `make readme-images` draws the pictures and the animation from them.
- **Alternatives considered**: (B) the captures as they come, whole: no work, but at the width of a README nobody can read them; (C) the animation cut from the recording of the screen: smoother, but several times heavier, with waits in between and no way to draw it again.
- **Why**: a capture of the real system proves in seconds what a drawing only claims.
- **Consequences**: the captures belong to one day and do not follow later changes of the dashboards. The crops leave out the number of the AWS account and the addresses of the session. The panel of the four investors is not shown, as in [D-320](#d-320).

<a id="d-300"></a>
### D-300 The business value is measured on a ladder of four investors: random, grade, model, oracle

Date: 2026-12-10 · Step: F7b (design, [business_value.md](business_value.md)) · Status: Active (extends [D-007](#d-007))

- **Context**: the project shows the engineering well but not "how much the model earns against not using it", which is what a business reader asks first. F3 compared our investor with the grade baseline only, and lost ([D-097](#d-097)).
- **Decision**: (C) four investors with the same money and rules: random (a seeded random score, no model), grade (the baseline PD and LGD with the same formula as ours), our model, and an oracle that knows the realised return (a ceiling, never a rival). The headline is model against grade; model against random is context; the share of the ceiling captured is reported.
- **Alternatives considered**: (A) grade only, as now: the most demanding claim, but no context number; (B) random only: answers "with or without a model" literally, with large numbers, but the grade is free and public, so the comparison is weak.
- **Why**: It is honest and readable at once: what a model adds over nothing, over a simple public rule, and how far it is from the best possible.
- **Consequences**: two new investors to implement and test (random, oracle). If the model does not beat the grade, the ladder still shows a measured result.

<a id="d-301"></a>
### D-301 The business value is given in dollars on 100,000 $ and as an annual return

Date: 2026-12-10 · Step: F7b · Status: Active (changes how [D-007](#d-007) is reported)

- **Context**: the F3 figure is the total return over the life of the loans, about three years, and a reader takes it as yearly. The data is from the United States.
- **Decision**: (C) the headline in dollars on a reference portfolio of 100,000 $ ("the model earns X $ a year more than the grade rule"), plus the annual return of each portfolio: the IRR of its monthly cash flows, annualised. The cash flows of each note are reconstructed from `int_rate`, `term`, `last_pymnt_d` and the totals received, since the data has no payment history; recoveries go to the estimated charge-off month.
- **Alternatives considered**: (A) total return in %, as now: implemented and tested, but read as annual and not comparable across terms; (B) dollars on 100,000 $ only: the same computation as A, presented in money, but still without time.
- **Why**: Money reads at once; the annual figure avoids taking three years for one, and rewards money returned earlier.
- **Consequences**: an approximation of the payment calendar, documented and tested by hand on known cases (paid on schedule, prepaid, defaulted with recoveries). Amended on 2026-12-12, before the single measurement ran: a loan paid off in its month of issue is paid in the next month ([E-109](errors.md#e-109)); every resolved loan of the real file is checked by T60.9.

<a id="d-302"></a>
### D-302 Every investor buys exactly K notes a month

Date: 2026-12-10 · Step: F7b · Status: Active (supersedes the idle money part of [D-085](#d-085))

- **Context**: under [D-085](#d-085) a selective investor left money idle, counted at zero. In F3 this mixed two things in one number: choosing loans well, and how much money the investor decided to put to work.
- **Decision**: (C) every investor of the ladder buys K notes of 25 $ a month (K = 10% of the loans listed the month before, as in [D-085](#d-085)), the ones it scores best. A month with fewer eligible loans than K leaves the rest idle, at zero, for all alike. Only covered loans ([D-070](#d-070)) are eligible, the same for all.
- **Alternatives considered**: (A) keep [D-085](#d-085): punishes idle money, but does not separate selection from deployment and rewards being unselective; (B) idle money earns the 3-month US Treasury rate (FRED): realistic, but the result still mixes the investor's appetite for risk with the model, and adds an external data source.
- **Why**: With the same money working, the difference between the four investors is only which loans they choose.
- **Consequences**: the buy rule becomes "rank and fill the cap" ([D-303](#d-303), [D-304](#d-304)). How much to invest is a portfolio question, outside the metric.

<a id="d-303"></a>
### D-303 Loans are ranked by an expected return corrected for payments before default and prepayments

Date: 2026-12-10 · Step: F7b · Status: Active (supersedes the formula of [D-084](#d-084))

- **Context**: the expected return of [D-084](#d-084) assumes a defaulted loan paid nothing before default and a paying loan runs to the end. Both overstate the return of risky loans and push the rule towards the loans that default most; in F3 our investor's notes defaulted more (18.6% against 17.7% at a cap of 10%).
- **Decision**: (C) the same idea as [D-084](#d-084) (PD, LGD and the interest rate), with two corrections estimated only on the training data of each champion: interest paid before default, and interest lost to prepayment. The grade investor uses the same formula and corrections with its own PD and LGD. Ranking by the PD alone is reported as a diagnostic.
- **Alternatives considered**: (A) the [D-084](#d-084) formula: implemented, but with the bias above; (B) the PD alone: measures cleanly whether risk is ranked better, but ignores the price and would buy mostly low-interest grade A loans.
- **Why**: It addresses the likely cause of the F3 result and still weighs risk against price.
- **Consequences**: more parameters, estimated without leakage at each training and versioned with the rule. Their exact form is a detail decided before the implementation.

<a id="d-304"></a>
### D-304 The cap is filled with a threshold taken from the month before, loan by loan

Date: 2026-12-10 · Step: F7b · Status: Active (supersedes the minimum chosen on validation of [D-084](#d-084) and [D-120](#d-120))

- **Context**: "the K best of the month" needs the whole month, but each loan is decided when listed ([D-008](#d-008)), as the API and the simulated investor do. The data has only the month of issue.
- **Decision**: (B) the threshold of a month is the score that would have let exactly K loans through in the month before; in the month, loans at or above it are bought in listing order (ids) until K. The same for random, grade and model; the oracle, a ceiling, takes the K best of the month. The deviation from K is measured for every investor every month, with a limit (5% proposed) that sends the mechanism to review before any result is read.
- **Alternatives considered**: (A) the K best at the end of the month: exact K, but unrealistic (loans were funded within days), breaks [D-008](#d-008), and would not measure the deployed system; (C) A for the metric and B for the system: the published number would not be the system's.
- **Why**: Realistic, keeps [D-008](#d-008), and the number measures the system that runs.
- **Consequences**: the buy rule registered in MLflow ([D-120](#d-120)) no longer holds a minimum chosen on validation; it holds the corrections of [D-303](#d-303) and the threshold comes from the month before. Some months an investor buys a little under K or fills K early.

<a id="d-305"></a>
### D-305 The result is measured once on the loans listed from 2015-02 to 2015-10

Date: 2026-12-10 · Step: F7b · Status: Active (follows [D-096](#d-096), [D-097](#d-097))

- **Context**: this design comes from looking at the F3 failure on 2014-02 to 2015-01, so measuring there again would be optimistic. At the snapshot of March 2019, 36-month loans listed up to 2015-10 are matured by the rule of the project (term + 5 months, [D-040](#d-040)).
- **Decision**: (C) the headline is measured on the 36-month loans listed from 2015-02 to 2015-10, final outcomes, each month decided by the champion the system had then; the rule, its parameters, the tests and the criterion ([D-306](#d-306)) are frozen and merged before, and the measurement runs once. Loans from 2015-11 to 2018 form a secondary curve, "observed so far". The F3 year is shown only as context, marked as seen.
- **Alternatives considered**: (A) repeat 2014-02 to 2015-01: comparable with F3, but contaminated; (B) the clean window alone, without the secondary curve.
- **Why**: A clean, defensible headline, and a view over time for Grafana and the demo.
- **Consequences**: about 200,000 loans in nine months (to confirm). Known limit: in F6 Grafana already showed the realised return of the old rule's cohorts up to 2015-06. The golden photo built with the new rule replays 2015, so it is part of this single measurement ([D-308](#d-308)). The data audit shows 99.9% of all 2015 36-month loans resolved; the window still ends at 2015-10 to keep the rule of [D-040](#d-040).

<a id="d-306"></a>
### D-306 Bootstrap within months, months won, and one criterion to win fixed in advance

Date: 2026-12-10 · Step: F7b · Status: Active

- **Context**: loans of the same month share its economy, so treating them as independent narrows the interval; many comparisons make one look good by chance.
- **Decision**: (C) a paired bootstrap of 1,000 seeded resamples of the listed loans within each month, making the purchases of every investor again in each (thresholds and K fixed), for the 95% interval of the annual return of the model minus the grade; and the number of the 9 months in which the model earns more than the grade. The model wins only if the interval is above zero and it wins at least 5 of the 9 months; otherwise "no evidence of improvement". Everything else is descriptive.
- **Alternatives considered**: (A) a bootstrap of loans without months: ignores the correlation within a month, so the interval is optimistic; (B) a bootstrap of whole months: respects it, but with 9 months the interval is huge and unreliable.
- **Why**: One headline decided in advance, looked at from two angles.
- **Consequences**: the purchases are made again 1,000 times per investor, which is fast on the loans of nine months.

<a id="d-307"></a>
### D-307 The business value is shown in the README, in Grafana and in the F8 demo, from one source

Date: 2026-12-10 · Step: F7b · Status: Active

- **Context**: the recruiter reads the README, the technical reader opens Grafana, the interviewer sees the demo. Numbers copied by hand in three places drift apart.
- **Decision**: (C) the result is computed once by the pipeline and stored in an MLflow run and a table of the database; the README (headline in dollars, ladder table), a Grafana "Business" panel (ladder by month, money accumulated, secondary curve marked "observed so far") and the F8 demo read it from there. A test checks the README against the stored result.
- **Alternatives considered**: (A) the README only; (B) the README and Grafana.
- **Why**: Each reader sees it where they look, and it is the same number everywhere.
- **Consequences**: one more Grafana panel with its query test (as in F6). The look of the F8 page is decided in F8.

<a id="d-308"></a>
### D-308 Phase F7b Business value: pre-registered design, then three pull requests before the golden photo

Date: 2026-12-10 · Step: F7b · Status: Active

- **Context**: the golden photo of 2014 to 2018-10 ([D-199](#d-199) to [D-206](#d-206)), built in AWS by F7, holds the purchases of the rule in force; built with the old rule, it would have to be built again.
- **Decision**: (A) this design is merged first, documentation only, as a pre-registration: its merge date shows that the rule, the window and the criterion were fixed before the result. Then three pull requests, in parallel with F7: (1) metric and ladder, (2) the new rule in the system, (3) the single measurement, README and Grafana. F7 builds the golden photo only after (2) is merged, once, with the new rule. This phase numbers decisions from [D-300](#d-300), errors from [E-200](errors.md#e-200) and tests from T60.
- **Alternatives considered**: (B) keep the design in the project files and put it in the repository with the first code pull request: less movement while F7 is open, but no proof that the criterion came first.
- **Why**: The photo is built once and right; the pre-registration is evidence of an honest measurement.
- **Consequences**: F7 keeps working on what does not depend on the rule. The detail decisions of the implementation (the form of the corrections of [D-303](#d-303), the limit of [D-304](#d-304), where the result is stored) come one by one before the pull request that needs them, and every test is approved before it is written.

<a id="d-309"></a>
### D-309 The corrections of the score are two shares of the scheduled interest, by grade and term

Date: 2026-12-10 · Step: F7b (detail of [D-303](#d-303)) · Status: Active

- **Context**: [D-303](#d-303) corrects the expected return for interest paid before default and interest lost to prepayment, without fixing how. With the LGD of the project (principal lost net of recoveries, over the funded amount, [D-088](#d-088)), a paid loan earns the interest it really collected, and a defaulted one the interest it collected before default minus the LGD.
- **Decision**: (B) `expected return = I x [(1 - PD) x a + PD x c] - PD x LGD`, with `I` the scheduled interest, `a` the share of it collected on average by loans that paid, and `c` the share collected by loans that defaulted, before defaulting. `a` and `c` are estimated by grade and term, with F and G together (few loans, as the segments of [D-081](#d-081)), on the closed loans of each champion's training set, and stored with the buy rule. The grade investor uses the same table. [D-084](#d-084) is the case `a = 1`, `c = 0`.
- **Alternatives considered**: (A) one `a` and one `c` per term: very stable, but a grade A loan and a grade G loan prepay and default at different times; (C) small models for `a` and `c` from the loan's features: most precise, but two more models with their validation and tests, outside the scope of F0 ([D-084](#d-084) had left a prepayment model out).
- **Why**: It is the correction that changes the order between safe and risky loans, which is what failed in F3, without a new modelling front.
- **Consequences**: a small table per training, read and tested by hand; `c` of a grade with few defaults is noisy, so its interval is reported.

<a id="d-310"></a>
### D-310 Shortfall of K: at most 5% for each investor, model and grade within 2%, a fallback fixed in advance

Date: 2026-12-10 · Step: F7b (detail of [D-304](#d-304)) · Status: Partly superseded by [D-317](#d-317): the limits and the check stay; the aim of 1.1 x K is replaced

- **Context**: with the threshold of the month before ([D-304](#d-304)) an investor never buys more than K, but may buy fewer. The shortfall `(K - bought) / K` is idle money and breaks "the same money for all" ([D-302](#d-302)). It is computed from scores and counts only, without any outcome, so it can be checked before any return is read.
- **Decision**: (B) on the window of [D-305](#d-305), the mean monthly shortfall of each investor is at most 5%, and the money invested by the model and by the grade differ by at most 2%. If either fails, the fallback is: the threshold aims at 1.1 x K instead of K (buying still stops at K), and the check is made again, still without reading any return.
- **Alternatives considered**: (A) the 5% per investor only: two investors short by 4% and 0% would still bias the comparison; (C) report only: a failure would be found after reading the result.
- **Why**: It protects the comparison of the headline and fixes what to do on failure before knowing anything.
- **Consequences**: the check runs first in the single measurement and in the monthly table ([D-311](#d-311)).

<a id="d-311"></a>
### D-311 A monthly table for the live view, and a single command for the final result, kept in the repository

Date: 2026-12-10 · Step: F7b (detail of [D-307](#d-307)) · Status: Active (its MLflow run is not kept, [D-315](#d-315))

- **Context**: in the system only one investor exists, the simulated one, buying with the model; random, grade and oracle are counterfactual. Within the simulated world outcomes arrive month by month, while the headline needs the final outcomes of the file (March 2019), which the simulated world does not have in 2018, as T15.7 did in F3.
- **Decision**: (A) two pieces. A table `monitoring.business`, filled by the monthly flow as `monitoring.performance` is: by cohort and investor, purchases, money, return observed so far and shortfall of K; Grafana reads it. A single command, `make business-value`, makes the final measurement with the final outcomes and the decisions the system took each month, and writes an MLflow run and `reports/business_value/result.json`, versioned in the repository; the README and the F8 demo read that file, and a test checks they match.
- **Alternatives considered**: (B) the command only: fewer pieces, but Grafana could not show the ladder over time ([D-307](#d-307)); (C) everything in the table: the table lives in each session's database and in the golden photo, the README cannot read it, and the headline would stay outside the repository.
- **Why**: Each number lives where its reader can read it, and the headline is frozen in git next to its pre-registration.
- **Consequences**: a migration, a monthly task and its Grafana query test; the command is a local data test, as T15.7.

<a id="d-312"></a>
### D-312 The threshold of each month is computed by the monthly flow and stored

Date: 2026-12-10 · Step: F7b (detail of [D-304](#d-304)) · Status: Active

- **Context**: under [D-304](#d-304) the threshold of a month is the score that would have let K loans through in the month before. The simulated investor acts on month `m` before the flow of `m` runs ([D-123](#d-123)), so the threshold of `m` must exist at the end of the flow of `m - 1`. When a champion changes, the threshold must come from the new pair, since the API scores with it.
- **Decision**: (A) a task `thresholds` at the end of every monthly flow, with or without retraining, scores the listings of the month with the champion pair and its rule, and writes the threshold of the next month for the model, the grade and the random investor to `serving.thresholds`, keyed by month, pair and rule, never changed once written. The API reads the row of the model for the listing month and the pair it serves; without one, the threshold is "not available". The investor buys what passes, in id order up to K, with the same function as the measurement.
- **Alternatives considered**: (B) the API computes it on the fly: every answer would depend on a whole month of listings, and a batch would be judged differently from a single loan; (C) the simulated investor computes it: the system would no longer hold the decision, and the measurement could not read it.
- **Why**: The decision lives in the system, is stored once and can be read again by the measurement exactly as it was taken.
- **Consequences**: a migration, a new task and an API that reads one row per month (kept in memory). JSON has no infinity: when every loan passes (fewer eligible than K) or none (K of 0), the answer says so in `passes` and leaves `minimum` empty.

<a id="d-313"></a>
### D-313 The grade baseline of the investor by grade is fitted inside each buy rule

Date: 2026-12-10 · Step: F7b (detail of [D-300](#d-300)) · Status: Active

- **Context**: the investor by grade needs a PD and an LGD that depend only on the grade, fitted on the same data as the model it is compared with. The baseline of [D-090](#d-090) is only registered while there is no champion.
- **Decision**: (A) each buy rule fits its own grade baseline (PD by grade, calibrated; LGD mean by grade, levelled) on the same training set as its `a` and `c`, and stores it with them. The same table and the same function score the model and the grade.
- **Alternatives considered**: (B) register the baseline at every retraining, which changes [D-090](#d-090); (C) fit it only offline in the measurement, so the system would not know the grade investor's threshold each month.
- **Why**: The comparison is fair by construction and nothing of [D-090](#d-090) changes.
- **Consequences**: fitting a rule takes a little longer (two small models); the rule object is larger.

<a id="d-314"></a>
### D-314 Grafana shows only what the system knows at its date

Date: 2026-12-10 · Step: F7b (adjusts [D-307](#d-307)) · Status: Active

- **Context**: within the simulated world a cohort of 36 month loans is known only 41 months after it is listed ([D-040](#d-040)): at 2018-12 the last matured cohort is 2015-07. The headline needs the final file, which the system never sees.
- **Decision**: (A) a dashboard "Business" shows, from `monitoring.business`, the annual return of the four investors only for the cohorts matured at the date of the system, their difference, the notes and the shortfall of K each month. The headline and the curve of 2015-11 to 2018 are only in the README and the F8 demo, read from `result.json`.
- **Alternatives considered**: (B) load `result.json` into the table, so Grafana would show what the system cannot know; (C) a partial curve with returns of running cohorts, biased towards early defaults ([D-040](#d-040)).
- **Why**: The demo tells two stories without mixing them: Grafana is the system in 2018, what it knows; the README is the analyst in 2019.
- **Consequences**: in the measurement, a loan whose outcome has not arrived when its cohort matures is left out of every investor, its note counted as idle money; the audit found 0.1% of the 36 month loans of 2015 in that state. The single measurement lives with the simulator, since only it may read the final file (T1.11).

<a id="d-315"></a>
### D-315 The single measurement runs in a GitHub workflow that reads the photo with the read-only role

Date: 2026-12-10 · Step: F7b (adjusts [D-311](#d-311)) · Status: Active

- **Context**: the measurement needs what the system decided each month (its database) and the final file. Both are in the data bucket only once the golden photo of 2018-10 is built with the new rule; the machine where the code is written has no access to AWS, and only GitHub enters it, through OIDC ([D-181](#d-181)).
- **Decision**: (B) a workflow `business-value`, by hand, from main only, with the word `measure`. With the read-only role it downloads only the dump of the system's own database of the current photo, checks its hash against the manifest, checks that the photo was built by the merge of the new rule or a later commit, restores it into a Postgres of the same version on the runner and runs `make business-value` there, reading the prepared copy of the source from the bucket. Only `result.json` and the log leave the runner, as the artifact of the run; the result then goes into the repository in a pull request of its own. It refuses once a result is in the repository or a run of the workflow ended well; a failed shortfall check fails the run and shows its numbers. The MLflow run of [D-311](#d-311) is made in an MLflow thrown away with the runner: `result.json` in the repository is the single source of the numbers.
- **Alternatives considered**: (A) one more step in the last chunk of `aws-golden`, before the photo is saved: the data never leaves AWS and the MLflow run stays in the photo, but it changes a workflow where money is at stake, delays the photo and mixes building with measuring; (C) a one-off task in a demo session started from the photo: about 0.50 dollars, and the MLflow run is lost at the destroy.
- **Why**: It cannot create anything in AWS, so nothing is left on and nothing is paid but the download, a few GB within the 100 GB a month AWS does not charge; it changes no workflow that costs money and does not delay the photo.
- **Consequences**: `ci/aws-token.sh` takes the role named in `AWS_ROLE_NAME`, the apply role when none is; only this workflow names one. The photo reaches 2018-10, so the curve "observed so far" of [D-305](#d-305) ends at 2018-10, not 2018-12; the headline (2015-02 to 2015-10) does not change. The job may last 90 minutes (100 since [D-316](#d-316)): GitHub does not charge them for a public repository.

<a id="d-316"></a>
### D-316 The photo is checked against the fingerprint of the rehearsal's decisions before the single measurement

Date: 2026-12-12 · Step: F7b (adds to [D-305](#d-305) and [D-315](#d-315)) · Status: Active

- **Context**: a full local rehearsal of the system, 2014-01 to 2018-10 on the real data with the sizes of AWS, ran on the cloud machine before the golden photo is built in AWS. Measuring the business value on it would spend the clean test, which runs once ([D-305](#d-305)), and a photo that took other decisions than the rehearsal would point to a bug or to something that is not reproducible.
- **Decision**: the rehearsal is not measured. Its decisions are kept as a fingerprint with no outcome and no return: for each month 2014-02 to 2018-10, a hash of the thresholds of each investor, the scores of the business value, the predictions, the purchases of the simulated investor and K and the notes of each investor (`reports/business_value/rehearsal/`, the query in `credit_risk/sql/fingerprint.sql`). The workflow `business-value`, launched once the photo is promoted, takes the same fingerprint on the restored database after the restore and before measuring. When every month is equal it measures in the same run; when any month differs it does not measure, the run fails, an issue tells the owner and the first month that differs, with its parts, is analysed before anything else. A run that fails is not a measurement (T67.1), so the single measurement stays unspent.
- **Alternatives considered**: measuring the rehearsal as a baseline (spends the clean test before the photo exists); a separate workflow for the fingerprint, launched by hand before the measurement (it should be part of the same analysis, not a step by hand); a step that only reports, or one with tolerances (the measurement would run before the difference is understood, or a tolerance would have to be chosen in advance for a run made once); computing it in a session in AWS (about 0.50 dollars).
- **Why**: The comparison reads no outcome, so it is free to make, and it is made before the clean test is spent.
- **Consequences**: the job may open issues and lasts up to 100 minutes (free for a public repository). Models trained on other CPUs could differ in their last digits: then the run stops at the fingerprint and the difference is studied before deciding to measure.

<a id="d-317"></a>
### D-317 The threshold aims at 1.4 x K, and buying still stops at K

Date: 2026-12-13 · Step: F7b (replaces the fallback of [D-310](#d-310)) · Status: Active

- **Context**: the first run of `business-value` on the golden photo (v49078162656) passed the fingerprint and failed the check of the shortfall of K ([D-310](#d-310)): mean shortfall 12.17% for the model, 8.09% for the grade and 10.38% for random, and a gap of 5.26% of money invested between model and grade (limits 5% and 2%). Nothing was measured. The cause is the volume of each month, not a bug ([E-203](errors.md#e-203)): the threshold is the K-th score of the month before, so in a month with fewer listings than the one before fewer than K loans reach it. Counting, with no outcome, what each aim would have given on the 9 months of the window (`reports/business_value/shortfall-diagnosis/`) showed that the fallback fixed in advance, 1.1 x K, would fail too (7.97%, 4.19%, 6.50%, gap 4.55%). Aims of 1.3, 1.4 and 1.5 pass.
- **Decision**: the threshold of every investor is the score of the `ceil(1.4 x K)`-th eligible loan of the month before, instead of the K-th; each investor still buys in id order and stops at K ([D-304](#d-304)). The aim is the smallest on a grid of 0.1 that passes at half of both limits: 2.24%, 1.52% and 0.53% of shortfall and a gap of 0.83%. One value, `value.AIM`, used by the measurement ([D-318](#d-318)) and by the system from now on (`thresholds.AIM`, [D-319](#d-319)). The check of [D-310](#d-310) still comes first.
- **Alternatives considered**: (A) apply the fallback of 1.1 x K as fixed in advance: the counts show it fails, so it would cost a rebuild of the photo for a second failure; 1.3 x K: passes, but with a gap of 1.92% against a limit of 2%, too close for a run that happens once; 1.5 x K: the most room, but more loans of the month enter by id order instead of by score, which brings each investor closer to buying in id order; (C) measure on the money actually invested: no rebuild, but it changes the unit of [D-301](#d-301) and [D-302](#d-302) after the failure was seen.
- **Why**: The rule that picks the aim (smallest on the grid that passes at half of both limits) is fixed, and the counts read no return, so the clean test is still unseen. The check of [D-310](#d-310) did its job: it stopped an unfair comparison before any return was read.
- **Consequences**: the golden photo is not built again ([D-318](#d-318)). T61.6 and T64.1 check the aim. With the threshold aimed higher, each investor's purchases depend a little more on the order of ids within its passing loans; that is the same for the four investors.

<a id="d-318"></a>
### D-318 The measurement recomputes the thresholds of the three investors from the scores the photo keeps, without building it again

Date: 2026-12-13 · Step: F7b (changes [D-300](#d-300) and [D-302](#d-302) in how the model investor is taken; with [D-317](#d-317)) · Status: Active

- **Context**: the golden photo (v49078162656) was built with the threshold at K, and building it again costs about 15 hours in AWS and 10 to 11 dollars. The failure is one of measurement, so it is fixed in the measurement. The photo keeps, for every month, the scores of the three investors of every eligible loan (`monitoring.business_scores`) and the threshold, K and eligible loans the system stored (`serving.thresholds`). The threshold of a month comes from the scores of the month before as the pair that served the month gives them ([D-304](#d-304)); when the pair changed between both months, the system rescored the month before and kept only the threshold.
- **Decision**: the measurement no longer takes the model investor as what the system bought: like the grade and the random investor, it buys with a threshold at 1.4 x K ([D-317](#d-317)) that the measurement computes from the scores of the month before. Those scores come from `monitoring.business_scores` when the same pair served both months, and otherwise from a file taken on the local rehearsal (`reports/business_value/pair-change/`, 19 months from 2015-02 to 2018-10; id and the three scores, no outcome), whose decisions are identical to the photo's ([D-316](#d-316)). Before using them, the measurement checks on the photo that, at the aim the photo was built with (K, read from its commit), they give back the threshold the system stored (to 5 decimals, [E-205](errors.md#e-205), [E-206](errors.md#e-206)) and exactly its eligible loans; anything else stops it before reading an outcome. The measurement decides on scores and thresholds rounded to 5 decimals, the same for the three investors ([E-206](errors.md#e-206)). What the system bought is still checked: its stored thresholds must give back exactly its purchases. The months after the holdout use the same thresholds.
- **Alternatives considered**: (B) the workflow rescores those months itself with the models of the photo, downloading also its MLflow: self-contained, but much new code that would run for real only in the single measurement; (C) in those months, the scores of the month before with the old pair: nothing new, but not what the system would have done, in 2 of the 9 months of the holdout.
- **Why**: It is exact, costs nothing, and each file is checked against the photo itself before it is used.
- **Consequences**: the headline compares the model and the grade as investors that both aim at 1.4 x K, which is what [D-302](#d-302) asked (the same money for all). The fingerprint of the rehearsal stays the reference ([D-316](#d-316)). `simulator/pair_change.py` writes the files (from a system whose MLflow still holds the models) and reads them; the script that took them on the rehearsal is kept with them.

<a id="d-319"></a>
### D-319 The system aims at 1.4 x K from 2018-12; the photo keeps its history at K

Date: 2026-12-13 · Step: F7b (with [D-317](#d-317)) · Status: Active

- **Context**: after [D-317](#d-317) and [D-318](#d-318), the system could keep aiming at K, so that its months in the demo match the photo, or adopt the new aim.
- **Decision**: (B) the system aims at 1.4 x K from now on (`thresholds.AIM = value.AIM`). The photo ends at 2018-10 and already stores the threshold of 2018-11 at K, so the first month the system lives at 1.4 x K is 2018-12. The history of the photo stays at K, documented here.
- **Alternatives considered**: (A) the system stays at K and only the measurement aims at 1.4 x K: the photo and the demo match, but the system keeps a known defect (idle money in small months) and the threshold has two definitions; (C) 1.4 x K also for 2018-11, recomputing its threshold when the photo is restored: one month earlier, with new code in the restore only for that.
- **Why**: It works like a change of policy in a real company: the analysis finds the problem and the system adopts the fix from a date on, with the code already written.
- **Consequences**: a photo built by a commit with [D-317](#d-317) stores thresholds at 1.4 x K, and the measurement checks it at that aim (T66.10). Grafana shows months at K up to 2018-11 and at 1.4 x K after.

<a id="d-320"></a>
### D-320 The README shows the model against the grade only; the random investor and the oracle stay as reference in the documents

Date: 2026-12-14 · Step: F7b (after the single measurement) · Status: Active

- **Context**: the single measurement gave the pre-registered headline, model against grade: wins, +0.88 points a year. The random investor, there as context ([D-300](#d-300)), earned more than both (5.16% against 4.82% and 3.93%): it buys the average loan, with more risk of default per note, and the returns are not adjusted for risk.
- **Decision**: (A) the README and the demo show only the model against the grade, with a note that returns are not adjusted for risk and that the measurement shows only what the model adds over buying by grade. The random investor and the oracle stay in `result.json` (frozen, single use) and in [business value](business_value.md#12-result), explained.
- **Alternatives considered**: (B) mention them in no document: the file still holds them, unexplained, and a number found there without a word looks hidden.
- **Why**: The project measures what the model adds over the usual rule, not the best buying strategy; buying at random is a different risk appetite, and comparing with it needs a risk adjustment the project does not make. Explained in one place, the number shows rigour instead of looking hidden.
- **Consequences**: the README block (T66.5) shows model and grade only. The pre-registered verdict and criterion are unchanged. The Grafana panel still shows the four investors of [D-311](#d-311).
