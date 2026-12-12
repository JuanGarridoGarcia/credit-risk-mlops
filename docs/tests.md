# Test catalogue

Every test of the project, what it checks, where it lives and where it runs. Juan approves each test before it is written ([README](../README.md)); this file is the record of what he approved and of every later change. Test B6 keeps it in step with the code.

## Contents

- [How tests are organised](#how-tests-are-organised)
- [How a test is added or changed](#how-a-test-is-added-or-changed)
- [Summary](#summary)
- [B Foundations](#b-foundations)
- [T1 Simulator](#t1-simulator)
- [T2 Cleaning](#t2-cleaning)
- [T3 Loading](#t3-loading)
- [T4 Validation](#t4-validation)
- [T5 Training set versions](#t5-training-set-versions)
- [T6 Features](#t6-features)
- [T7 Training](#t7-training)
- [T8 Tracking](#t8-tracking)
- [T9 Model comparison](#t9-model-comparison)
- [T10 Behaviour](#t10-behaviour)
- [T11 Registry](#t11-registry)
- [T12 LGD](#t12-lgd)
- [T13 Explanations](#t13-explanations)
- [T14 Model card](#t14-model-card)
- [T15 Buy rule and business metric](#t15-buy-rule-and-business-metric)
- [T16 Orchestration](#t16-orchestration)
- [T17 Clock and alerts](#t17-clock-and-alerts)
- [T18 API](#t18-api)
- [T19 Buy rule in the flow](#t19-buy-rule-in-the-flow)
- [T20 Purchases](#t20-purchases)
- [T21 Simulated investor](#t21-simulated-investor)
- [T22 Delivery](#t22-delivery)
- [T23 Drift](#t23-drift)
- [T24 Monitoring reference](#t24-monitoring-reference)
- [T25 Early warning](#t25-early-warning)
- [T26 Real performance](#t26-real-performance)
- [T27 Monitoring in the flow](#t27-monitoring-in-the-flow)
- [T28 Monitoring on the real data](#t28-monitoring-on-the-real-data)
- [T29 Alert rules](#t29-alert-rules)
- [T30 Alerts in the flow](#t30-alerts-in-the-flow)
- [T31 Task runs](#t31-task-runs)
- [T32 Grafana](#t32-grafana)
- [T33 Calibration and exam](#t33-calibration-and-exam)
- [T34 Fresh start without champions](#t34-fresh-start-without-champions)
- [T35 Engineered features](#t35-engineered-features)
- [T36 Retraining on alerts and the level of the PD](#t36-retraining-on-alerts-and-the-level-of-the-pd)
- [T37 Continuous integration](#t37-continuous-integration)
- [T38 End to end and reproducibility](#t38-end-to-end-and-reproducibility)
- [T39 Base of the AWS account](#t39-base-of-the-aws-account)
- [T40 Files in S3](#t40-files-in-s3)
- [T41 Grafana image](#t41-grafana-image)
- [T42 The system in AWS, with a simulated provider](#t42-the-system-in-aws-with-a-simulated-provider)
- [T43 Turning the system on and off](#t43-turning-the-system-on-and-off)
- [T46 The photo of the system](#t46-the-photo-of-the-system)
- [T45 The kill switch](#t45-the-kill-switch)
- [T48 Tables built from rows](#t48-tables-built-from-rows)
- [T60 Cash flows and annual return](#t60-cash-flows-and-annual-return)
- [T61 The four investors and the cap](#t61-the-four-investors-and-the-cap)
- [T62 Uncertainty and the criterion to win](#t62-uncertainty-and-the-criterion-to-win)
- [T63 The new buy rule](#t63-the-new-buy-rule)
- [T64 The threshold of each month](#t64-the-threshold-of-each-month)
- [T65 The business value inside the system](#t65-the-business-value-inside-the-system)
- [T66 The single measurement](#t66-the-single-measurement)
- [T67 The workflow of the single measurement](#t67-the-workflow-of-the-single-measurement)
- [T68 The fingerprint of the decisions](#t68-the-fingerprint-of-the-decisions)
- [Change history](#change-history)

## How tests are organised

Tests are grouped by the piece they check. Group B holds the foundations (package, settings, Postgres, images); groups T1 to T6 belong to the steps of F2 and T7 to T15 to the model of F3. Every test has an ID; a test can be one or more pytest functions.

| Kind | Folder | pytest marker | Needs | Command | Runs in |
|---|---|---|---|---|---|
| Unit | `tests/unit/` | none | Nothing | `make test`, `make test-image` | CI (job `tests`), and inside the image (job `image`) |
| End to end | `tests/e2e/` | `e2e` | An empty system: Docker, and the README's commands, run by the test (T38.3) | `make test-e2e` (wipes the compose volumes first) | CI (job `e2e`) |
| Reproducibility | `tests/e2e/` | `reproducibility` | An empty system, the real file and the Kaggle token; the README's commands, run by the test (T38.5) | `make test-reproducibility` (wipes the compose volumes first) | Every Monday and by hand (workflow `reproducibility`) |
| Infrastructure | `infra/bootstrap/tests/` (`terraform test`) and `tests/unit/` | none | Docker, for the pinned images of Terraform, tflint and Trivy; no AWS (T39.1, T39.2) | `make infra-check` | CI (workflow `infrastructure`, job `infra`) |
| Drift | none: a `terraform plan` | none | The base in AWS and a token of GitHub (OIDC) for the read-only role (T39.4) | `make infra-drift` | Weekly, by hand and on pull requests touching `infra/` (workflow `infrastructure drift`) |
| Integration | `tests/integration/` | `integration` (`destructive` for B4 and T8.2) | Docker: compose Postgres and MLflow, or the built images | `make test-integration` | CI (job `integration`) |
| Data | `tests/data/` | `data` | The real Lending Club file and its deliveries in `data/` (and Postgres for T3.13, T3.15, T4.15, T5.13, T5.14, T6.8, T10.6, T12.6, T14.6, T15.7, T17.9, T18.15, T28.1, T28.2, T33.1, T33.2, T33.4; MLflow for T14.6, T17.9, T28.2, T33.1, T33.2; the Prefect server for T17.9 and T28.2; T33 reads the database `make exam` leaves) | `make test-data` | Local only: the file is 1.6 GB and Kaggle needs a token |

Integration and data tests never skip: if what they need is missing, they fail.

## How a test is added or changed

1. Propose the test (what it checks and why) and wait for Juan's approval.
2. Write it with a comment `# <ID>` on the line just before its first function (for example `# T3.4`). The functions that follow belong to that ID until the next marker.
3. Add its row to this catalogue with every function as `file::function`.
4. Add a line to the [change history](#change-history): date, ID, change and why.

Changing what an approved test checks needs Juan's approval again. B6 fails if a marker has no row here, a row has no marker, a marker sits in a file its row does not name, a row names a function that does not exist, or a test function in `tests/` is in no row.

## Summary

| Group | Phase and step | Tests | Approved by Juan | Where they are described |
|---|---|---|---|---|
| B Foundations | F1, steps 1.1 and 1.2; F3 (B5 changed, B7, B8); F4 (B7 changed) | 8 | 2026-11-22 (B1 to B5), 2026-11-23 (B6), 2026-11-24 (B5 changed, B7, B8; B7 changed in F4) | [technical.md, F1](technical.md#3-f1-foundations) |
| T1 Simulator | F2, step 2.1 | 12 | 2026-11-23 | [technical.md, step 2.1](technical.md#step-21-idempotent-ingestion) |
| T2 Cleaning | F2, step 2.1 | 11 | 2026-11-23 | [technical.md, step 2.1](technical.md#step-21-idempotent-ingestion) |
| T3 Loading | F2, step 2.1 | 15 | 2026-11-23 (T3.14 and T3.15 on approval in step 2.2) | [technical.md, step 2.1](technical.md#step-21-idempotent-ingestion) |
| T4 Validation | F2, step 2.2 | 16 | 2026-11-23 | [validation_rules.md](validation_rules.md), [technical.md, step 2.2](technical.md#step-22-data-validation) |
| T5 Training set versions | F2, step 2.3; F3 (D-069, D-088) | 15 | 2026-11-23; 2026-11-24 (T5.4, T5.5, T5.12, T5.13 changed, T5.15 added) | [technical.md, step 2.3](technical.md#step-23-data-versioning) |
| T6 Features | F2, step 2.4 | 8 | 2026-11-23 | [technical.md, step 2.4](technical.md#step-24-features) |
| T7 Training | F3, second pull request | 5 | 2026-11-24 | [technical.md, F3](technical.md#second-pull-request-training) |
| T8 Tracking | F3, second pull request (T8.5 from the first runs in AWS) | 5 | 2026-11-24 | [technical.md, F3](technical.md#second-pull-request-training) |
| T9 Model comparison | F3, second pull request | 4 | 2026-11-24 (T9.3 margin case added the same day) | [technical.md, F3](technical.md#second-pull-request-training) |
| T10 Behaviour | F3, second pull request | 6 | 2026-11-24 (T10.4 changed in the third pull request) | [technical.md, F3](technical.md#second-pull-request-training) |
| T11 Registry | F3, second pull request | 5 | 2026-11-24 | [technical.md, F3](technical.md#second-pull-request-training) |
| T12 LGD | F3, second pull request | 8 | 2026-11-24 (T12.6 changed and T12.7 added the same day, D-094; T12.8 added 2026-11-26 after E-065) | [technical.md, F3](technical.md#second-pull-request-training) |
| T13 Explanations | F3, third pull request | 5 | 2026-11-24 | [technical.md, F3](technical.md#third-pull-request-explanations-and-business) |
| T14 Model card | F3, third pull request (T14.7 from the sixth run in AWS) | 7 | 2026-11-24 | [technical.md, F3](technical.md#third-pull-request-explanations-and-business) |
| T15 Buy rule and business metric | F3, third pull request | 7 | 2026-11-24 | [technical.md, F3](technical.md#third-pull-request-explanations-and-business) |
| T16 Orchestration | F4, step 4.1, first pull request (T16.11 from the first runs in AWS) | 11 | 2026-11-24 | [technical.md, F4](technical.md#6-f4-automation) |
| T17 Clock and alerts | F4, step 4.1, second pull request | 9 | 2026-11-24 | [technical.md, F4](technical.md#second-pull-request-the-simulated-clock-cadence-and-alerts) |
| T18 API | F5, step 5.1, first pull request | 15 | 2026-11-24 (T18.13 changed the same day, D-122) | [technical.md, F5](technical.md#first-pull-request-the-api-and-the-predictions-table) |
| T19 Buy rule in the flow | F5, step 5.1, first pull request | 2 | 2026-11-24 | [technical.md, F5](technical.md#first-pull-request-the-api-and-the-predictions-table) |
| T20 Purchases | F5, old step 4.2, second pull request | 5 | 2026-11-25 | [technical.md, F5](technical.md#second-pull-request-the-simulated-investor-and-its-purchases) |
| T21 Simulated investor | F5, old step 4.2, second pull request | 5 | 2026-11-25 | [technical.md, F5](technical.md#second-pull-request-the-simulated-investor-and-its-purchases) |
| T22 Delivery | F5, step 5.2, third pull request | 7 | 2026-11-25 (T22.1 and T22.4 extended, T22.5 added, the same day; T22.6 added after E-056; T22.7 added 2026-11-26 after E-064; T22.2 changed 2026-11-29 for D-174 and again for D-176) | [technical.md, F5](technical.md#third-pull-request-versioned-images-in-a-registry) |
| T23 Drift | F6, step 6.1, first pull request | 6 | 2026-11-26 | [technical.md, F6](technical.md#first-pull-request-drift-and-metrics) |
| T24 Monitoring reference | F6, step 6.1, first pull request | 3 | 2026-11-26 | [technical.md, F6](technical.md#first-pull-request-drift-and-metrics) |
| T25 Early warning | F6, step 6.1, first pull request | 4 | 2026-11-26 | [technical.md, F6](technical.md#first-pull-request-drift-and-metrics) |
| T26 Real performance | F6, step 6.1, first pull request | 2 | 2026-11-26 | [technical.md, F6](technical.md#first-pull-request-drift-and-metrics) |
| T27 Monitoring in the flow | F6, step 6.1, first pull request | 5 | 2026-11-26 | [technical.md, F6](technical.md#first-pull-request-drift-and-metrics) |
| T28 Monitoring on the real data | F6, step 6.1, first pull request | 2 | 2026-11-26 | [technical.md, F6](technical.md#first-pull-request-drift-and-metrics) |
| T29 Alert rules | F6, step 6.2, second pull request | 5 | 2026-11-26 | [technical.md, F6](technical.md#second-pull-request-dashboards-and-alerts) |
| T30 Alerts in the flow | F6, step 6.2, second pull request | 3 | 2026-11-26 | [technical.md, F6](technical.md#second-pull-request-dashboards-and-alerts) |
| T31 Task runs | F6, step 6.2, second pull request | 2 | 2026-11-26 | [technical.md, F6](technical.md#second-pull-request-dashboards-and-alerts) |
| T32 Grafana | F6, step 6.2, second pull request | 6 | 2026-11-26 | [technical.md, F6](technical.md#second-pull-request-dashboards-and-alerts) |
| T33 Calibration and exam | F6, step 6.2, second pull request; T33.5 and T33.6 after PR #22 | 6 | 2026-11-26 | [thresholds.md](thresholds.md), [technical.md, F6](technical.md#second-pull-request-dashboards-and-alerts) |
| T34 Fresh start without champions | F6, step 6.2, after PR #23 | 3 | 2026-11-28 | [decisions.md, D-158](decisions.md#d-158) |
| T35 Engineered features | F6, before step 6.3, after PR #24 | 8 | 2026-11-28 (T35.8 the same day, D-064) | [features.md](features.md) |
| T36 Retraining on alerts and the level of the PD | F6, step 6.3 | 8 | 2026-11-28 | [technical.md, F6](technical.md#step-63-retraining-on-alerts-and-the-level-of-the-pd) |
| T37 Continuous integration | F7, before step 7.1 | 1 | 2026-11-29 | [technical.md, F7](technical.md#9-f7-closing) |
| T38 End to end and reproducibility | F7, step 7.1 | 5 | 2026-11-29 | [technical.md, step 7.1](technical.md#step-71-end-to-end-and-reproducibility) |
| T39 Base of the AWS account | F7, step 7.2 (T39.5 in PR 2a) | 5 | 2026-12-01 | [technical.md, step 7.2](technical.md#step-72-cloud-and-infrastructure-as-code-the-base-of-the-account) |
| T40 Files in S3 | F7, step 7.2, PR 2a | 4 | 2026-12-01 | [decisions.md, D-194](decisions.md#d-194) |
| T41 Grafana image | F7, step 7.2, PR 2a (T41.3 with D-208) | 3 | 2026-12-01 | [decisions.md, D-195](decisions.md#d-195) |
| T42 The system in AWS, with a simulated provider | F7, step 7.2, PR 2a (T42.10 and T42.11 from the first runs in AWS) | 11 | 2026-12-01 | [technical.md, step 7.2](technical.md#step-72-cloud-and-infrastructure-as-code-the-system) |
| T43 Turning the system on and off | F7, step 7.2, PR 2a (T43.8 in PR 2b, T43.9 to T43.15 from the first runs in AWS) | 15 | 2026-12-01 | [technical.md, step 7.2](technical.md#step-72-cloud-and-infrastructure-as-code-the-system) |
| T45 The kill switch | F7, step 7.2, PR 2a (T45.4 from the first run in AWS) | 3 | 2026-12-01 (T44.1 to T44.5 and T45.3 too, to run in AWS) | [technical.md, step 7.2](technical.md#step-72-cloud-and-infrastructure-as-code-the-system) |
| T46 The photo of the system | F7, step 7.2, PR 2b | 11 | 2026-12-01 (T47.1 to T47.3 too, to run in AWS) | [technical.md, step 7.2](technical.md#step-72-the-photo-of-the-system) |
| T48 Tables built from rows | F7, step 7.2, from the second build of the photo | 1 | 2026-12-12 | [errors.md, E-107](errors.md#e-107) |
| T60 Cash flows and annual return | F7b, pull request 1 (T60.8 and T60.9 from the local rehearsal) | 9 | 2026-12-10 | [business_value.md](business_value.md) |
| T61 The four investors and the cap | F7b, pull request 1 | 7 | 2026-12-10 | [business_value.md](business_value.md) |
| T62 Uncertainty and the criterion to win | F7b, pull request 1 | 6 | 2026-12-10 | [business_value.md](business_value.md) |
| T63 The new buy rule | F7b, pull request 2 | 6 | 2026-12-10 | [business_value.md](business_value.md) |
| T64 The threshold of each month | F7b, pull request 2 | 4 | 2026-12-10 | [business_value.md](business_value.md) |
| T65 The business value inside the system | F7b, pull request 2 (T65.6 from the second build of the photo) | 6 | 2026-12-10 | [business_value.md](business_value.md) |
| T66 The single measurement | F7b, pull request 2 (T66.7 from the second build of the photo) | 6 | 2026-12-10 | [business_value.md](business_value.md) |
| T67 The workflow of the single measurement | F7b, pull request 3 | 4 | 2026-12-10 | [decisions.md, D-315](decisions.md#d-315) |
| T68 The fingerprint of the decisions | F7b, pull request 4 | 4 | 2026-12-12 | [decisions.md, D-316](decisions.md#d-316) |
| **Total** | | **321** | | |

## B Foundations

F1, steps 1.1 and 1.2; B7 and B8 come with the two images of F3 (D-078).

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| B1 | The package imports and its version is read from `pyproject.toml`, its only source | `tests/unit/test_version.py::test_package_version_matches_pyproject` | Unit | CI, image |
| B2 | Settings come from the environment; a missing variable fails with its name; the password never appears in `str()`, `repr()` or JSON | `tests/unit/test_settings.py::test_settings_read_from_env`<br>`tests/unit/test_settings.py::test_settings_missing_variable_fails_clearly`<br>`tests/unit/test_settings.py::test_settings_never_expose_password` | Unit | CI, image |
| B3 | Our settings connect to the compose Postgres and `SELECT 1` returns 1; the server's major version is 18 | `tests/integration/test_postgres.py::test_postgres_accepts_connection`<br>`tests/integration/test_postgres.py::test_postgres_major_version_is_18` | Integration | CI |
| B4 | A random value in a table with a random name survives `docker compose down` + `up` (a new container); the table is dropped afterwards. Marked `destructive`: runs last and alone | `tests/integration/test_persistence.py::test_postgres_data_survives_container_recreation` | Integration | CI |
| B5 | Each image (`serve`, `train`) runs as non-root, has no `.env*` file, no secret in its configuration or build history, prints the right version, and stays within its budget: `serve` 800 MB, `train` 1.5 GB, measured as the sum of its layers (D-078, E-028) | `tests/integration/test_image.py::test_image_runs_as_non_root`<br>`tests/integration/test_image.py::test_image_has_no_env_file`<br>`tests/integration/test_image.py::test_image_has_no_secrets_in_config`<br>`tests/integration/test_image.py::test_image_default_command_works`<br>`tests/integration/test_image.py::test_image_size_within_budget` | Integration | CI |
| B6 | Every test marker in `tests/` is in this catalogue and the other way round, in the same file; every function named here exists; every test function in `tests/` is named here | `tests/unit/test_catalogue.py::test_markers_and_catalogue_agree` | Unit | CI, image |
| B7 | `serve` carries nothing of training: importing Optuna, SHAP, the full MLflow server or Prefect fails inside it | `tests/integration/test_image.py::test_serve_carries_nothing_of_training` | Integration | CI |
| B8 | A small model trained in `train`, saved and loaded in `serve` gives identical predictions | `tests/integration/test_image.py::test_a_model_trained_in_train_predicts_the_same_in_serve` | Integration | CI |

## T1 Simulator

F2, step 2.1.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T1.1 | A source file with the wrong hash is rejected | `tests/unit/simulator/test_simulator.py::test_source_with_wrong_hash_is_rejected` | Unit | CI, image |
| T1.2 | Each loan is listed once, in its issue month | `tests/unit/simulator/test_simulator.py::test_each_loan_is_listed_once_in_its_issue_month` | Unit | CI, image |
| T1.3 | Listing deliveries hold exactly the dictionary's listing columns, none of the outcome | `tests/unit/simulator/test_simulator.py::test_listings_hold_exactly_the_listing_columns`<br>`tests/unit/simulator/test_simulator.py::test_listing_delivery_has_the_contract_columns` | Unit | CI, image |
| T1.4 | Outcome deliveries hold `id` and only outcome columns | `tests/unit/simulator/test_simulator.py::test_outcome_delivery_has_id_and_only_outcome_columns` | Unit | CI, image |
| T1.5 | Resolution month by hand: paid, bad, never paid, capped at the snapshot, Default, old policy | `tests/unit/simulator/test_simulator.py::test_resolution_month` | Unit | CI, image |
| T1.6 | Running loans produce no outcome; an unknown status stops the simulator | `tests/unit/simulator/test_simulator.py::test_running_loans_produce_no_outcome`<br>`tests/unit/simulator/test_simulator.py::test_unknown_status_stops_the_simulator` | Unit | CI, image |
| T1.7 | Text arrives unchanged | `tests/unit/simulator/test_simulator.py::test_text_arrives_unchanged` | Unit | CI, image |
| T1.8 | Publishing twice gives identical bytes; the gzip header has no timestamp | `tests/unit/simulator/test_simulator.py::test_publishing_twice_gives_identical_bytes`<br>`tests/unit/simulator/test_simulator.py::test_gzip_header_has_no_timestamp` | Unit | CI, image |
| T1.9 | Summary rows are dropped wherever they are, no loan is lost, the count is reported; any other odd row stops it | `tests/unit/simulator/test_simulator.py::test_summary_rows_are_dropped_wherever_they_are`<br>`tests/unit/simulator/test_simulator.py::test_a_row_that_is_not_a_loan_nor_a_summary_stops_the_simulator` | Unit | CI, image |
| T1.10 | No outcome arrives before its listing; nothing after the simulated date is published | `tests/unit/simulator/test_simulator.py::test_no_outcome_arrives_before_its_listing`<br>`tests/unit/simulator/test_simulator.py::test_nothing_after_the_simulated_date_is_published` | Unit | CI, image |
| T1.11 | System code never imports the simulator or names the source file | `tests/unit/simulator/test_simulator.py::test_system_code_never_touches_the_simulator` | Unit | CI, image |
| T1.12 | Real file: 2,260,668 listings, 1,348,099 outcomes, 33 summary rows, snapshot 2019-03; no outcome before its listing | `tests/data/test_simulator_data.py::test_counts_match_the_audit`<br>`tests/data/test_simulator_data.py::test_no_outcome_before_its_listing_on_the_real_file` | Data | Local |

## T2 Cleaning

F2, step 2.1.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T2.1 | Numbers: values that fit and values that must fail | `tests/unit/test_cleaning.py::test_number` | Unit | CI, image |
| T2.2 | Months (`Mar-2015`): values that fit and values that must fail | `tests/unit/test_cleaning.py::test_month` | Unit | CI, image |
| T2.3 | `term`: values that fit and values that must fail | `tests/unit/test_cleaning.py::test_term` | Unit | CI, image |
| T2.4 | `emp_length`: values that fit and values that must fail | `tests/unit/test_cleaning.py::test_emp_length` | Unit | CI, image |
| T2.5 | Flags: values that fit and values that must fail | `tests/unit/test_cleaning.py::test_flag` | Unit | CI, image |
| T2.6 | Text is unchanged | `tests/unit/test_cleaning.py::test_text_is_unchanged` | Unit | CI, image |
| T2.7 | Every contract column has exactly one rule; a frame with other columns is refused | `tests/unit/test_cleaning.py::test_every_contract_column_has_exactly_one_rule`<br>`tests/unit/test_cleaning.py::test_a_frame_with_other_columns_is_refused` | Unit | CI, image |
| T2.8 | The error names the column, the loan and the value | `tests/unit/test_cleaning.py::test_error_names_column_loan_and_value` | Unit | CI, image |
| T2.9 | Rows and their order are kept | `tests/unit/test_cleaning.py::test_rows_and_order_are_kept` | Unit | CI, image |
| T2.10 | One row at a time gives the same result as a whole month (D-045) | `tests/unit/test_cleaning.py::test_one_row_or_a_month_give_the_same_result` | Unit | CI, image |
| T2.11 | The 284 real deliveries clean with no error and the same missing values per column | `tests/data/test_cleaning_data.py::test_real_deliveries_clean_with_the_same_missing_values` | Data | Local |

## T3 Loading

F2, step 2.1.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T3.1 | Migrations go up, down and up again on an empty database | `tests/integration/test_ingest.py::test_migrations_apply_roll_back_and_apply_again` | Integration | CI |
| T3.2 | A load writes every row and logs it | `tests/integration/test_ingest.py::test_a_load_writes_every_row_and_logs_it` | Integration | CI |
| T3.3 | The same file twice changes nothing | `tests/integration/test_ingest.py::test_the_same_file_twice_changes_nothing` | Integration | CI |
| T3.4 | A corrected delivery replaces the month with no ghost row | `tests/integration/test_ingest.py::test_a_corrected_delivery_replaces_the_month_with_no_ghost` | Integration | CI |
| T3.5 | A failure (truncated record; primary key violation during `COPY`) leaves the month as it was and is logged | `tests/integration/test_ingest.py::test_a_failed_load_leaves_the_month_as_it_was`<br>`tests/integration/test_ingest.py::test_a_failure_inside_postgres_rolls_back_the_delete` | Integration | CI |
| T3.6 | Deleting a month leaves the others | `tests/integration/test_ingest.py::test_deleting_a_month_leaves_the_others` | Integration | CI |
| T3.7 | Text survives Postgres | `tests/integration/test_ingest.py::test_text_survives_postgres` | Integration | CI |
| T3.8 | SQL injection is stored as text | `tests/integration/test_ingest.py::test_sql_injection_is_stored_as_text` | Integration | CI |
| T3.9 | Clean holds exactly the cleaned delivery, with Postgres types | `tests/integration/test_ingest.py::test_clean_holds_exactly_the_cleaned_delivery_with_postgres_types` | Integration | CI |
| T3.10 | Clean is rebuilt from raw without the delivery file | `tests/integration/test_ingest.py::test_clean_is_rebuilt_from_raw_without_the_delivery` | Integration | CI |
| T3.11 | A missing delivery names the expected file | `tests/integration/test_ingest.py::test_a_missing_delivery_names_the_expected_file` | Integration | CI |
| T3.12 | A loan in two months is rejected by the primary key | `tests/integration/test_ingest.py::test_a_loan_in_two_months_is_rejected_by_the_primary_key` | Integration | CI |
| T3.13 | Real data: all 142 months load with the audit counts | `tests/data/test_ingest_data.py::test_every_delivery_loads_with_the_audit_counts` | Data | Local |
| T3.14 | Ingestion refuses a connection without autocommit, so that a failure record is never rolled back with the failed load | `tests/integration/test_ingest.py::test_ingestion_refuses_a_connection_without_autocommit` | Integration | CI |
| T3.15 | Real data: `COPY` is faster than row-by-row `INSERT` on 10,000 rows of the largest month, as D-047 promised (times recorded in technical.md, step 2.1) | `tests/data/test_ingest_data.py::test_copy_is_faster_than_row_by_row_insert` | Data | Local |

## T4 Validation

F2, step 2.2.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T4.1 | A valid month passes every rule | `tests/unit/test_validation.py::test_a_valid_month_passes_every_rule` | Unit | CI, image |
| T4.2 | Each critical pandera rule fails on a valid row with one change and names itself, the loan and the value (36 cases); every rule has a case | `tests/unit/test_validation.py::test_each_critical_rule_names_itself_the_loan_and_the_value`<br>`tests/unit/test_validation.py::test_every_critical_pandera_rule_has_a_case` | Unit | CI, image |
| T4.3 | Each warning lets the month pass and is counted (7 cases); every warning has a case | `tests/unit/test_validation.py::test_each_warning_rule_reports_and_lets_the_month_pass`<br>`tests/unit/test_validation.py::test_every_warning_pandera_rule_has_a_case` | Unit | CI, image |
| T4.4 | Three broken rules are reported at once | `tests/unit/test_validation.py::test_all_failures_of_a_month_are_reported_at_once` | Unit | CI, image |
| T4.5 | Limits are inclusive: amount, rate, money tolerance, FICO, `dti`, volume ratios and the 1,000 minimum, 12 months of history, missing share 10 points | `tests/unit/test_validation.py::test_critical_limits_are_inclusive`<br>`tests/unit/test_validation.py::test_warning_limits_are_inclusive`<br>`tests/unit/test_validation.py::test_volume_limits`<br>`tests/unit/test_validation.py::test_volume_needs_twelve_months_of_history`<br>`tests/unit/test_validation.py::test_missing_share_limit_is_ten_points` | Unit | CI, image |
| T4.6 | Each dated change fails the month before and passes from its month (C1 to C9); listings must be empty once the source ends (C8) | `tests/unit/test_validation.py::test_a_value_fails_the_month_before_its_change_and_passes_from_it`<br>`tests/unit/test_validation.py::test_listings_must_be_empty_once_the_source_ends` | Unit | CI, image |
| T4.7 | A reviewed exception passes only its rule, loan and month | `tests/unit/test_validation.py::test_a_reviewed_exception_passes_only_its_rule_loan_and_month` | Unit | CI, image |
| T4.8 | Cleaning reports every failing column at once | `tests/unit/test_validation.py::test_cleaning_reports_every_failing_column_at_once` | Unit | CI, image |
| T4.9 | Every rule in the code is in `docs/validation_rules.md` and the other way round | `tests/unit/test_validation.py::test_every_rule_in_the_code_is_in_the_catalogue_and_the_other_way_round` | Unit | CI, image |
| T4.10 | Each SQL and history rule has a failing case in Postgres (R1.3, R1.5, R1.6, R3.11, R3.12, R2.13, R3.15, R4.6, R5.1 to R5.3) | `tests/integration/test_validation.py::test_r1_3_a_loan_already_in_another_month`<br>`tests/integration/test_validation.py::test_r1_5_an_outcome_in_the_wrong_month`<br>`tests/integration/test_validation.py::test_r1_6_an_outcome_without_its_listing`<br>`tests/integration/test_validation.py::test_r3_11_funded_above_the_request`<br>`tests/integration/test_validation.py::test_r3_12_a_payment_before_the_loan`<br>`tests/integration/test_validation.py::test_r2_13_a_rate_above_every_rate_seen`<br>`tests/integration/test_validation.py::test_r3_15_an_instalment_off_the_formula`<br>`tests/integration/test_validation.py::test_r4_6_a_jump_in_missing_values`<br>`tests/integration/test_validation.py::test_r5_1_a_month_far_below_its_median`<br>`tests/integration/test_validation.py::test_r5_2_a_month_well_below_its_median`<br>`tests/integration/test_validation.py::test_r5_3_no_volume_rule_below_a_median_of_1000` | Integration | CI |
| T4.11 | A critical failure stops the whole month: clean keeps the previous load, a new month leaves nothing, a failing SQL rule rolls back | `tests/integration/test_validation.py::test_a_critical_failure_stops_the_whole_month`<br>`tests/integration/test_validation.py::test_a_new_month_that_fails_leaves_nothing_in_clean`<br>`tests/integration/test_validation.py::test_a_failing_sql_rule_rolls_back_the_month` | Integration | CI |
| T4.12 | Warnings are stored once per month | `tests/integration/test_validation.py::test_warnings_are_stored_once_per_month` | Integration | CI |
| T4.13 | A month that failed enters once fixed | `tests/integration/test_validation.py::test_a_month_that_failed_enters_once_fixed` | Integration | CI |
| T4.14 | Every run writes its JSON report and its summary | `tests/integration/test_validation.py::test_every_run_writes_its_report` | Integration | CI |
| T4.15 | Real data: no critical failure, the 5 reviewed exceptions, and every warning count and month of the catalogue | `tests/data/test_ingest_data.py::test_the_real_file_passes_and_warns_where_the_catalogue_says` | Data | Local |
| T4.16 | Real data: the base contract alone stops exactly at the months of C1 to C9 | `tests/data/test_validation_data.py::test_the_base_contract_alone_stops_exactly_at_the_recorded_changes` | Data | Local |

## T5 Training set versions

F2, step 2.3.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T5.1 | A loan enters once term + 5 months have passed: 36 months at 41 yes and 40 no; 60 months at 65 yes and 64 no (D-040). Since D-069 a training loan is added so the set has both splits | `tests/integration/test_snapshot.py::test_a_loan_enters_once_term_plus_five_months_have_passed` | Integration | CI |
| T5.2 | Label: Fully Paid 0; Charged Off and Default 1; both old-policy statuses left out and counted (D-013) | `tests/integration/test_snapshot.py::test_the_label_follows_d013_and_leaves_the_old_policy_out` | Integration | CI |
| T5.3 | A matured loan whose outcome is not known at T (delivered later, or not yet) is left out and counted; no outcome after T is ever used | `tests/integration/test_snapshot.py::test_an_outcome_unknown_at_t_leaves_the_loan_out` | Integration | CI |
| T5.4 | Validation is taken per term (D-069): 36-month loans listed T-46 to T-41 and 60-month loans listed T-70 to T-65; earlier matured loans are train. Edges: 36 months at T-46 validation and T-47 train; 60 months at T-70 validation and T-71 train. No loan in both | `tests/integration/test_snapshot.py::test_validation_is_the_last_six_matured_months_of_each_term` | Integration | CI |
| T5.5 | `features.parquet` holds exactly the listing columns, the label, the LGD label `lgd` (D-088) and the split, and no outcome column; `evaluation.parquet` holds the outcome columns of the same loans (D-060) | `tests/integration/test_snapshot.py::test_training_sees_no_outcome_column` | Integration | CI |
| T5.6 | The build refuses when a month up to T is missing from clean or its last load failed, and names the month | `tests/integration/test_snapshot.py::test_a_month_missing_from_clean_stops_the_build` | Integration | CI |
| T5.7 | The manifest records T, commit, counts, content hash, file checksums and the live clean load of every month and stream used (D-058) | `tests/integration/test_snapshot.py::test_the_manifest_records_where_the_version_came_from` | Integration | CI |
| T5.8 | The same data in another row order or compression give the same content hash and other bytes; one changed value, type or name changes it (D-061) | `tests/unit/test_snapshot.py::test_content_hash_follows_the_data_not_the_file`<br>`tests/unit/test_snapshot.py::test_one_changed_value_changes_the_content_hash` | Unit | CI, image |
| T5.9 | A rebuild with no change in clean gives the same version and writes nothing | `tests/integration/test_snapshot.py::test_a_rebuild_with_no_change_writes_nothing` | Integration | CI |
| T5.10 | After a corrected month: a new version, the old one untouched, and the query of stale versions finds the old one | `tests/integration/test_snapshot.py::test_a_corrected_month_gives_a_new_version_and_flags_the_old` | Integration | CI |
| T5.11 | A stored file that changed is refused by its checksum, on read and on rebuild | `tests/integration/test_snapshot.py::test_a_stored_file_that_changed_is_refused` | Integration | CI |
| T5.12 | The SQL build equals the rule written again in polars, on 2,000 random loans with every case, including the window per term (D-069, both terms in validation) and `lgd` (D-088, with amounts that give an LGD with no EAD) | `tests/integration/test_snapshot.py::test_the_sql_build_matches_an_independent_polars_version` | Integration | CI |
| T5.13 | Real data at T0 = 2014-01: the counts known at T0 (train 7,733 with 1,019 defaults, validation 4,324 with 429), reconciled with the audit: the 21 and 4 loans resolved after T0, found in the later deliveries, give back 12,078 and 2,230 (E-022). Since F3: unchanged under the split per term (no 60-month loan matured at T0, D-069); 1,336 loans with `lgd` (992 train, 344 validation, D-088) | `tests/data/test_snapshot_data.py::test_the_first_training_set_has_the_audit_counts` | Data | Local |
| T5.14 | Real data at T0: matured loans with no outcome known at T are measured and recorded in the manifest | `tests/data/test_snapshot_data.py::test_loans_without_a_known_outcome_are_measured` | Data | Local |
| T5.15 | The LGD label (D-088): `(funded - principal repaid - (recoveries - collection fee)) / funded` on a hand-made case; filled only for bad loans resolved at least 12 months before T (12 yes, 11 empty, D-017); empty for good loans; a value outside [0, 1] kept as computed | `tests/integration/test_snapshot.py::test_the_lgd_label_follows_d017_and_d088` | Integration | CI |

## T6 Features

F2, step 2.4.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T6.1 | Credit history in months by hand: same month, one month, years apart, across a year end, missing date | `tests/unit/test_features.py::test_credit_history_in_months` | Unit | CI, image |
| T6.2 | FICO midpoint by hand: 4-point and 5-point ranges, missing bound | `tests/unit/test_features.py::test_fico_midpoint` | Unit | CI, image |
| T6.3 | The output is `id` and the 30 features (D-063), in a fixed order, with their types | `tests/unit/test_features.py::test_the_output_is_id_and_the_30_features_with_their_types` | Unit | CI, image |
| T6.4 | No forbidden column reaches the output even when present in the input: outcomes, label, split, `installment`, free text, state, zip code, identifiers, `pub_rec_bankruptcies` | `tests/unit/test_features.py::test_no_forbidden_column_reaches_the_output` | Unit | CI, image |
| T6.5 | Every source column is visible at listing (D-014) and reported since 2007 (D-016), according to the audit's data dictionary | `tests/unit/test_features.py::test_every_source_is_visible_at_listing_and_filled_since_2007` | Unit | CI, image |
| T6.6 | One listing alone gives the same features as inside a whole month, in any order (training equals serving, D-045) | `tests/unit/test_features.py::test_one_row_gives_the_same_as_a_whole_month_in_any_order` | Unit | CI, image |
| T6.7 | The fixed layer fills no gap: each feature is missing exactly where one of its sources is (D-062) | `tests/unit/test_features.py::test_missing_values_stay_missing` | Unit | CI, image |
| T6.8 | Real data: the features of the version at 2018-12 (522,904 loans) compute with no error and every value is within its range | `tests/data/test_features_data.py::test_the_features_of_the_largest_version_are_in_range` | Data | Local |

## T7 Training

F3, second pull request (D-062, D-070, D-073, D-074).

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T7.1 | Learned preparation sees training only (D-062): the fill value of `dti` and the known categories of `purpose` equal what is computed by hand on training; extreme values in validation change nothing | `tests/unit/test_model.py::test_learned_preparation_sees_training_only` | Unit | CI, image |
| T7.2 | An odd row does not break prediction: an unseen category, every field empty and extreme values give a finite probability between 0 and 1, for both candidates | `tests/unit/test_model.py::test_an_odd_row_still_gets_a_probability` | Unit | CI, image |
| T7.3 | The inner split for tuning (D-073) is the last 6 matured months of each term inside training, edges tested as in T5.4; the search never receives a validation id (every id used to fit or score a trial is recorded and checked) | `tests/unit/test_train.py::test_the_inner_split_is_the_last_six_training_months_of_each_term`<br>`tests/unit/test_train.py::test_the_search_never_sees_a_validation_loan` | Unit | CI, image |
| T7.4 | Same seed, same result (D-074): two trainings give the same hyperparameters and predictions; the budget is counted, 50 trials for LightGBM and 20 values of `C` for the logistic regression | `tests/unit/test_train.py::test_the_same_seed_gives_the_same_model` | Unit | CI, image |
| T7.5 | Coverage rule (D-070): 200 defaults in training and 200 in validation is covered; 199 in either is not; a loan of an uncovered term gets "not covered", never a PD | `tests/unit/test_model.py::test_a_term_needs_200_defaults_in_training_and_in_validation`<br>`tests/unit/test_model.py::test_an_uncovered_term_gets_no_pd` | Unit | CI, image |

## T8 Tracking

F3, second pull request (D-079). T8.2 recreates the MLflow container and is marked `destructive`, like B4.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T8.1 | The MLflow server starts in compose and answers; its metadata are in the `mlflow` database of our Postgres, not in a file inside the container | `tests/integration/test_tracking.py::test_the_server_answers_and_keeps_its_metadata_in_postgres` | Integration | CI |
| T8.2 | A run with a small artefact survives recreating the MLflow container. Marked `destructive`, like B4 | `tests/integration/test_persistence.py::test_mlflow_runs_and_artefacts_survive_container_recreation` | Integration | CI |
| T8.3 | No run without its required fields: one function logs every run and refuses, naming the field, if the commit, snapshot hash, seed, library versions or metrics with intervals are missing (one case per field); a small real training read back from the server carries all of them | `tests/integration/test_tracking.py::test_every_run_of_a_real_training_carries_the_required_fields`<br>`tests/unit/test_tracking.py::test_a_complete_record_passes`<br>`tests/unit/test_tracking.py::test_a_missing_field_is_refused_by_name`<br>`tests/unit/test_tracking.py::test_log_run_checks_before_writing_anything` | Unit and integration | CI, image |
| T8.4 | The model is rebuilt from what a run records (snapshot version, seed, hyperparameters) and gives the same predictions as the stored model | `tests/integration/test_tracking.py::test_the_model_is_rebuilt_from_what_its_run_recorded` | Integration | CI |
| T8.5 | The MLflow server runs one process and no job runner (MLflow 3 starts four processes and about ten more for jobs this project does not use, which together passed the 1 GB of its task in AWS); the password of the database only in its environment, never in its command line; its artefacts where `MLFLOW_ARTIFACTS_DESTINATION` says, or the volume of compose (E-103) | `tests/unit/test_tracking.py::test_the_server_runs_one_process_without_the_job_runner` | Unit | CI, image |

## T9 Model comparison

F3, second pull request (D-068, D-075, D-080, D-081, D-093).

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T9.1 | The paired bootstrap (D-075) on cases with a known answer: a clearly better model wins, an identical one does not (difference zero in every resample), a clearly worse one loses; every resample keeps the number of defaults; same seed, same interval; the sign is reversed for a metric where lower is better (Brier) | `tests/unit/test_compare.py::test_a_clearly_better_model_wins_and_a_worse_one_loses`<br>`tests/unit/test_compare.py::test_identical_models_never_win`<br>`tests/unit/test_compare.py::test_every_resample_keeps_the_number_of_defaults`<br>`tests/unit/test_compare.py::test_the_same_seed_gives_the_same_interval`<br>`tests/unit/test_compare.py::test_lower_is_better_for_the_brier_score` | Unit | CI, image |
| T9.2 | The choice rule (D-068): LightGBM is chosen only if its interval against the logistic regression lies entirely above zero; if it touches zero the logistic regression wins, even with a higher mean AUC | `tests/unit/test_compare.py::test_lightgbm_needs_its_interval_above_zero_to_be_chosen` | Unit | CI, image |
| T9.3 | The segments (D-081): F and G merged, covered terms only, quarters of validation; a segment with 49 defaults is merged with its neighbour and one with 50 is not; a model better overall but clearly worse in grade A fails; a tie in a segment passes; clearly worse but within the margin of D-093 passes (case added 2026-11-24, approved by Juan) | `tests/unit/test_compare.py::test_segments_merge_f_and_g_and_small_groups`<br>`tests/unit/test_compare.py::test_a_model_clearly_worse_in_one_segment_fails`<br>`tests/unit/test_compare.py::test_clearly_worse_within_the_margin_passes` | Unit | CI, image |
| T9.4 | The signs (D-080): the nine coefficients of the logistic regression have the expected sign, and made-up data where a higher `int_rate` lowers risk make the check fail; LightGBM is trained with exactly the fixed list of constraints, logged in the run | `tests/unit/test_model.py::test_the_logistic_regression_keeps_the_signs_of_d080`<br>`tests/unit/test_model.py::test_lightgbm_is_trained_with_exactly_the_fixed_constraints` | Unit | CI, image |

## T10 Behaviour

F3, second pull request. The battery (D-086) is a function run on every model before promotion (D-082); these tests check that it does its job.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T10.1 | Invariance: changing fields the model does not use (`id`, `emp_title`, `addr_state`) leaves the PD unchanged; a loan scored alone or in a batch gets exactly the same PD | `tests/unit/test_battery.py::test_unused_fields_and_batch_size_do_not_move_the_pd` | Unit | CI, image |
| T10.2 | Direction: on real validation loans, raising each of the nine features of D-080 in its risk direction never lowers the PD, and the reverse for the protective ones | `tests/unit/test_battery.py::test_raising_a_risk_feature_never_lowers_the_pd` | Unit | CI, image |
| T10.3 | Minimum cases: a clearly good profile (grade A, FICO 800, `dti` 5, no delinquencies) gets a lower PD than a clearly bad one; every PD is between 0 and 1; empty optional fields are scored without error; an uncovered term gets no PD | `tests/unit/test_battery.py::test_the_minimum_cases` | Unit | CI, image |
| T10.4 | Time: one prediction with its explanation (D-083) takes under 50 ms (p95) in process | `tests/unit/test_battery.py::test_one_prediction_takes_under_50_ms` | Unit | CI, image |
| T10.5 | Bad models fail: a constant model and a random model fail the battery | `tests/unit/test_battery.py::test_a_constant_and_a_random_model_fail` | Unit | CI, image |
| T10.6 | Data test: the model trained at T0 on the real data passes the whole battery | `tests/data/test_training_data.py::test_the_model_trained_at_t0_passes_the_battery` | Data | Local |

## T11 Registry

F3, second pull request (D-082, D-090). Integration tests against the MLflow of compose.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T11.1 | Only a challenger that passes every rule is promoted: the alias `champion` moves to it; one case per rule where only that rule fails (noise, a segment, a sign, the battery) leaves the alias where it was; the promotion function has no option to skip a rule | `tests/integration/test_registry.py::test_a_challenger_failing_one_rule_is_not_promoted`<br>`tests/integration/test_registry.py::test_a_challenger_passing_every_rule_is_promoted`<br>`tests/integration/test_registry.py::test_promotion_cannot_skip_a_rule` | Integration | CI |
| T11.2 | Every decision leaves evidence in the challenger's run, promoted or not: intervals, segments, battery results and, if rejected, the reason. Small values as tags and metrics (Postgres), the 1,000 differences, segment table and battery report as artefacts | `tests/integration/test_registry.py::test_every_decision_leaves_evidence` | Integration | CI |
| T11.3 | Every promotion alerts: until Grafana (F6), a WARNING log message with the previous and new champion, plus a tag in MLflow | `tests/integration/test_registry.py::test_every_promotion_alerts` | Integration | CI |
| T11.4 | Rollback in one command (`make rollback MODEL=pd`): the alias returns to the previous champion, read from the tag written on each promoted version; predictions are again exactly those of that model; the rollback leaves evidence and alerts; with no previous champion it fails clearly and changes nothing | `tests/integration/test_registry.py::test_rollback_returns_to_the_previous_champion` | Integration | CI |
| T11.5 | The first champion (D-090): with no champion, the chosen model is compared with the grade-only baseline under the same rules; if it does not beat it, the baseline is the champion | `tests/integration/test_registry.py::test_the_first_champion_must_beat_the_baseline`<br>`tests/integration/test_registry.py::test_a_first_model_that_beats_the_baseline_is_champion` | Integration | CI |

## T12 LGD

F3, second pull request (D-087, D-088, D-094).

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T12.1 | Only defaults with a known LGD enter: training and validation use only the rows with `lgd` of their split; good loans, unresolved loans and charge-offs younger than 12 months never enter (ids recorded, as in T7.3) | `tests/unit/test_lgd.py::test_only_defaults_with_a_known_lgd_enter` | Unit | CI, image |
| T12.2 | The baseline: the mean by grade equals the one computed by hand on training and is applied as it is to validation | `tests/unit/test_lgd.py::test_the_baseline_is_the_mean_lgd_by_grade` | Unit | CI, image |
| T12.3 | The baseline can win: with made-up data where LGD is pure noise no candidate beats the mean by grade on RMSE with the paired bootstrap, and the baseline is the champion; with data where LGD clearly depends on a feature, the candidate wins | `tests/unit/test_lgd.py::test_the_baseline_wins_on_noise_and_loses_to_a_real_signal` | Unit | CI, image |
| T12.4 | The level by segment rules: a candidate with a good RMSE but a clearly wrong mean LGD in one grade fails the segment rule of D-081 | `tests/unit/test_lgd.py::test_a_wrong_level_in_one_grade_fails_the_segment_rule` | Unit | CI, image |
| T12.5 | Always between 0 and 1: extreme inputs give a prediction in [0, 1] (the label can fall outside, as the -0.6 of T5.15, and the linear regression extrapolates) | `tests/unit/test_lgd.py::test_lgd_predictions_stay_between_0_and_1` | Unit | CI, image |
| T12.6 | Data test at T0: trained on the 992 training rows, level corrected (D-094) and validated on the 344; logs the RMSE with intervals, the interval against the baseline, the champion, the level shift of each model and the gap before the correction; fixes no winner; the champion's mean predicted LGD in validation is within 0.005 of the observed mean, and no shift exceeds 0.10 | `tests/data/test_training_data.py::test_the_lgd_at_t0_is_on_the_level_of_the_observed_lgd` | Data | Local |
| T12.7 | The level correction of D-094 on made-up data whose validation LGD is 0.10 above training: the shift equals the observed mean minus the mean predicted, by hand; only validation sets it; the order of predictions is unchanged; every prediction stays in [0, 1]; every model, the baseline included, gets its own shift | `tests/unit/test_lgd.py::test_the_level_is_corrected_on_validation_only` | Unit | CI, image |
| T12.8 | The inner search scores only the terms the PD covers (E-065): on made-up data where the PD covers 36 months and the inner validation of the LGD also holds 60-month loans with a known LGD (whose prediction is null), the training finishes, no trial of ridge or LightGBM scores NaN, and the score of each alpha equals, by hand, the RMSE on the 36-month loans of the inner validation | `tests/unit/test_lgd.py::test_the_search_scores_only_the_terms_the_pd_covers` | Unit | CI, image |

## T13 Explanations

F3, third pull request (D-083).

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T13.1 | Additivity for the logistic regression, LightGBM and the baseline: base value plus contributions equals the log-odds of the calibrated PD (relative and absolute tolerance 1e-9), on validation loans and odd rows (every optional field empty, an unseen category, extreme values) | `tests/unit/test_explain.py::test_base_plus_contributions_is_the_prediction` | Unit | CI, image |
| T13.2 | They are real SHAP values: our contributions equal those of the `shap` library (`LinearExplainer` with the training rows as background, `TreeExplainer`) within 1e-6. Runs where `shap` is installed (CI, the test and train images), never in `serve` | `tests/unit/test_explain.py::test_the_contributions_are_shap_values` | Unit | CI, image |
| T13.3 | One contribution per original feature: one-hot columns and "was missing" columns are summed into their feature; the vector has exactly the 30 features; a feature the model does not use contributes 0 (the baseline: everything but the grade) | `tests/unit/test_explain.py::test_one_contribution_per_original_feature` | Unit | CI, image |
| T13.4 | The four main reasons are the four largest contributions in absolute value, with their sign and the feature's value; ties keep the order of the features; a case by hand. A loan with no PD gets no reasons, and a feature with no contribution is no reason | `tests/unit/test_explain.py::test_the_four_main_reasons_by_hand` | Unit | CI, image |
| T13.5 | The reasons make sense: for the clearly bad profile of the battery the main reason raises the PD, for the clearly good one it lowers it, for both candidates | `tests/unit/test_explain.py::test_the_reasons_make_sense` | Unit | CI, image |

## T14 Model card

F3, third pull request (D-095).

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T14.1 | Every registered version has its `model_card.md` in the artefacts of its run, champion or not (the chosen model and the baseline of each target), with every section in order | `tests/integration/test_tracking.py::test_every_registered_version_has_its_model_card` | Integration | CI |
| T14.2 | A card missing any of its sections is refused, naming the section | `tests/unit/test_card.py::test_a_card_without_a_section_is_refused_by_name` | Unit | CI, image |
| T14.3 | The numbers of the card are those of the run: metrics with intervals, training set version, run, and the counts of loans and defaults, which also match a count by hand | `tests/integration/test_tracking.py::test_the_numbers_of_the_card_are_those_of_the_run` | Integration | CI |
| T14.4 | The global importance is the mean absolute contribution on validation, by hand on a small case (covered terms only), largest first | `tests/unit/test_card.py::test_the_importance_is_the_mean_absolute_contribution_by_hand` | Unit | CI, image |
| T14.5 | Each card carries what is particular to its model: the features removed by D-092 for the PD, the level shift of D-094 for the LGD | `tests/integration/test_tracking.py::test_the_card_carries_what_is_particular_to_each_model` | Integration | CI |
| T14.6 | Data test: the cards in `docs/model_cards/` are those of the T0 champions, generated by the same function (title, run and commit aside) | `tests/data/test_training_data.py::test_the_cards_in_docs_are_those_of_the_t0_champions` | Data | Local |
| T14.7 | A version that was never judged (the baseline) gets its card without any request for a file of evidence; a judged one, known by the tag of its decision, gets its evidence; and when that evidence cannot be read the card fails instead of going on without it (E-104) | `tests/unit/test_card.py::test_only_a_judged_version_has_its_evidence_read` | Unit | CI, image |

## T15 Buy rule and business metric

F3, third pull request (D-084, D-085, D-096, D-007).

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T15.1 | Scheduled interest with the amortisation formula, by hand: 36 months at 7% gives 0.111 and at 20% gives 0.338 (the examples of D-084); a rate of 0% gives 0 | `tests/unit/test_business.py::test_scheduled_interest_by_hand` | Unit | CI, image |
| T15.2 | Expected return = (1 - PD) x scheduled interest - PD x LGD, by hand on the two examples of D-084 (0.083 and 0.103); a loan with no PD (term not covered) is never bought | `tests/unit/test_business.py::test_expected_return_by_hand_and_no_pd_is_never_bought` | Unit | CI, image |
| T15.3 | Budget (D-085): K is 10% of the loans listed the month before, rounded down; loans that pass are bought in listing order until K and the rest are skipped; one 25 dollar note per loan | `tests/unit/test_business.py::test_the_monthly_cap_and_the_listing_order` | Unit | CI, image |
| T15.4 | Realised return by hand: a paid loan, a defaulted one with recoveries and collection fee, and idle money counted as zero; return = (received - invested) / budget | `tests/unit/test_business.py::test_realised_return_by_hand` | Unit | CI, image |
| T15.5 | The minimum is chosen on validation only, from a fixed grid, as the one with the highest realised return under the same budget (a tie goes to the smallest); the ids used are recorded | `tests/unit/test_business.py::test_the_minimum_is_chosen_on_validation_only` | Unit | CI, image |
| T15.6 | On made-up data where our PD is informative and the baseline's is not, our investor earns more with exactly the same budget every month | `tests/unit/test_business.py::test_an_informative_pd_earns_more_with_the_same_budget` | Unit | CI, image |
| T15.7 | Data test (D-096): the T0 champions against the baseline on the loans listed from 2014-02 to 2015-01, with their final outcomes; records realised default rate, loss and net return at caps of 5%, 10% and 20%; fixes no winner; checks the same budget, that everything bought is covered and listed in that year, and that nothing of that year chose the minimum | `tests/data/test_business_data.py::test_the_t0_models_against_the_baseline_on_the_next_year` | Data | Local |

## T16 Orchestration

F4, step 4.1, first pull request (D-099 to D-105). Unit tests use a local SQLite MLflow store; integration tests run the flow against the services of docker compose on a small made-up source (`tests/synthetic_source.py`).

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T16.1 | Which failures are retried (D-102): a lost connection to Postgres (`psycopg.OperationalError`) and an MLflow request with no answer, a timeout or a 5xx answer are; `ValidationFailed`, `DeliveryError`, `StoreError`, `SnapshotError`, `RegistryError`, other MLflow errors, a database constraint and an unknown exception are not | `tests/unit/test_flows.py::test_transient_errors_are_retried`<br>`tests/unit/test_flows.py::test_permanent_and_unknown_errors_are_not_retried` | Unit | CI, image |
| T16.2 | Retries are 3, after 10, 30 and 90 seconds; a task that fails twice with a transient error succeeds on the third attempt; a task with a permanent error fails after one attempt (waits set to 0 in the test) | `tests/unit/test_flows.py::test_retries_three_times_on_transient_errors_only` | Unit | CI, image |
| T16.3 | Idempotency key (D-101): training again with the same model, training set and commit reuses the registered version without calling the training; another commit or another training set trains again | `tests/unit/test_flows.py::test_the_same_key_twice_reuses_the_registered_version` | Unit | CI, image |
| T16.4 | A training that logged its runs but never registered its model is not done: the next attempt trains again, and the runs left behind are marked `FAILED` and `orphan` | `tests/unit/test_flows.py::test_a_run_never_registered_is_trained_again_and_marked_failed` | Unit | CI, image |
| T16.5 | Promoting the same version twice returns the stored verdict: no new judgement, no change of champion, tags or metrics, nothing added to the rollback chain; a promotion that stopped after deciding is carried out without judging again | `tests/unit/test_flows.py::test_promoting_the_same_version_twice_changes_nothing` | Unit | CI, image |
| T16.6 | With the PD and the LGD as separate steps (D-100), the LGD receives the covered terms of the PD, and the registered models predict exactly what the training procedure gives on the same data and seed | `tests/unit/test_flows.py::test_the_lgd_gets_the_terms_of_the_pd_and_the_same_models` | Unit | CI, image |
| T16.7 | The whole cycle on small data (the simulator publishes, then the flow loads, versions, trains the PD and the LGD) ends `Completed` with 56 months loaded, the 36-month term covered, one training set and a champion of each model | `tests/integration/test_flows.py::test_the_whole_flow_on_small_data_leaves_two_champions` | Integration | CI |
| T16.8 | A critical validation failure stops the flow: the load task fails in a single attempt with `ValidationFailed`; versioning, PD and LGD never run; the flow is `Failed`; nothing new reaches clean, the training sets or the registry (raw keeps the delivery, by design, D-044) | `tests/integration/test_flows.py::test_a_critical_validation_failure_stops_the_flow` | Integration | CI |
| T16.9 | Running the flow again for the same month ends `Completed` with nothing duplicated: same rows in raw and clean, same training sets, same MLflow runs and registered versions, same champions; PD and LGD report `reused` | `tests/integration/test_flows.py::test_running_the_same_month_again_duplicates_nothing` | Integration | CI |
| T16.10 | The Prefect server of compose answers, keeps its metadata in the database `prefect` of our Postgres, and runs (with its worker) from the `train` image; the deployment `monthly/monthly` is on the server and a run sent through it is executed by the worker (with no deliveries at the given folder, it fails in the load task after one attempt) | `tests/integration/test_flows.py::test_the_prefect_server_runs_the_deployed_flow` | Integration | CI |
| T16.11 | The worker and the clock wait for the Prefect server at their start, asking its health every 5 seconds, and fail with its address if it does not answer within their limit; both processes that serve deployments wait first. In ECS every service starts at once, and three failed starts stop a service for good (E-103) | `tests/unit/test_flows.py::test_a_process_that_serves_waits_for_the_prefect_server_with_a_limit` | Unit | CI, image |

## T17 Clock and alerts

F4, step 4.1, second pull request (D-106 to D-108). Unit tests need no Docker (T17.2 runs on a temporary Prefect server); integration tests run the clock against the services of docker compose on the small made-up source, from 2012-01 to 2012-06, with one broken delivery of 2012-03.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T17.1 | Retraining cadence (D-106): `quarterly`, the default, retrains in January, April, July and October and in no other month; `monthly` every month, `yearly` in January; an unknown cadence is refused with a clear message | `tests/unit/test_clock.py::test_the_cadence_retrains_in_its_months_only` | Unit | CI, image |
| T17.2 | When the monthly flow fails, its `on_failure` hook records one `flow_failed` alert (severity error) with the flow, the month, the failed task, the error and the flow run (the writer is replaced by a list in the test) | `tests/unit/test_clock.py::test_a_failed_flow_records_one_alert_with_its_month_task_and_error` | Unit | CI, image |
| T17.3 | The system never touches the clock (D-043, D-107): no module or query of the package outside `simulator/` mentions the schema `sim` | `tests/unit/test_clock.py::test_system_code_never_touches_the_clock_schema` | Unit | CI, image |
| T17.4 | `advance` from an empty clock publishes the history up to the first month, runs the system's flow and records the month; each later `advance` publishes, loads and records the next month only; nothing is published beyond the clock and no month is skipped | `tests/integration/test_clock.py::test_advance_moves_one_month_at_a_time_from_an_empty_clock` | Integration | CI |
| T17.5 | An `advance` whose month has a critical validation failure fails and leaves the clock on the month before; with the delivery corrected, the next `advance` runs that same month and completes it; the broken rows never reach clean | `tests/integration/test_clock.py::test_a_failed_advance_leaves_the_clock_and_the_next_one_repeats_the_month` | Integration | CI |
| T17.6 | Only the cadence months retrain: February and March run the `load` task only; January and April run `load`, `version`, `train-pd` and `train-lgd`, with a new training set in April | `tests/integration/test_clock.py::test_only_the_cadence_months_retrain` | Integration | CI |
| T17.7 | `ops.alerts` (D-108): the failed month leaves exactly one `flow_failed` alert naming the `load` task and the error; every challenger rejected in MLflow has one `rejected` alert with the same reasons, and no other has one; each model's first champion has a `promoted` alert with no previous champion, and the last `promoted` names the current champion; running April again adds no alert; a rollback through `registry.rollback` records one `rolled_back` alert (on a toy model) | `tests/integration/test_clock.py::test_every_event_is_in_the_alerts_table_once` | Integration | CI |
| T17.8 | The `advance` deployment is on the server with its 10-minute schedule paused, and `replay` is deployed with no schedule; `replay` (the flow `make replay` runs) advances month by month until the month asked and returns the months it ran | `tests/integration/test_clock.py::test_the_clock_is_deployed_paused_and_replay_loops_months` | Integration | CI |
| T17.9 | A real year: from an empty clock, `replay` lives 2014-01 to 2014-12 on the real file with the real number of trials: 12 months, 4 training sets, one challenger of each model per quarter with its verdict carried out in MLflow and, when rejected, its alert in `ops.alerts`; no flow fails. It fixes no winner: it prints the verdicts | `tests/data/test_clock_data.py::test_a_real_year_runs_twelve_months_and_retrains_four_times` | Data | Local |

## T18 API

F5, step 5.1, first pull request (D-109 to D-122). Unit tests run the application in process with `TestClient`, made-up champions (`tests/api_support.py`), a registry in memory and an in-memory store; integration tests use the services of docker compose: champions registered in the MLflow server and a migrated database of their own. T18.13 starts the API in a process of its own.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T18.1 | `/predict` with a valid listing: 200 with PD, LGD, expected loss in dollars and as a rate, the expected return corrected with the table of the rule (D-309, not that of D-084), the threshold of its listing month with that month and whether it passes (D-304), the four main reasons and the versions (PD, LGD, buy rule, API); the values equal scoring in process with the same functions | `tests/unit/test_api.py::test_one_listing_gets_its_full_answer` | Unit | CI, image |
| T18.2 | An uncovered term (D-070): `covered` false, no PD, LGD, loss or threshold, the note "not covered"; it is stored all the same | `tests/unit/test_api.py::test_an_uncovered_term_gets_no_risk_and_is_stored` | Unit | CI, image |
| T18.3 | Invalid input (a required field missing, a broken format, a number that is not text, an unknown field, no id): 422 with the column and the reason; one row in `serving.requests` with the body and the errors; none in `serving.predictions` | `tests/unit/test_api.py::test_invalid_input_is_refused_with_its_column_and_recorded` | Unit | CI, image |
| T18.4 | A batch answers exactly as the loans one by one, in the same order; valid and invalid loans mixed give a result per loan (D-117); more loans than the limit (1,000; lowered in the test), an empty list, loans that are not a list, a wrong key or broken JSON give 422 for the whole batch | `tests/unit/test_api.py::test_a_batch_answers_exactly_as_one_by_one`<br>`tests/unit/test_api.py::test_a_batch_answers_each_loan_on_its_own`<br>`tests/unit/test_api.py::test_a_malformed_batch_is_refused_whole`<br>`tests/unit/test_api.py::test_broken_json_is_refused` | Unit | CI, image |
| T18.5 | Keys (D-118): no key or a wrong key gives 401; the predict key does not open `/admin/reload` (403); two valid keys at once (rotation); `/health` needs no key; the key is never stored nor logged, only the client's name; keys shorter than 32 characters, repeated or malformed stop the start | `tests/unit/test_api.py::test_keys_decide_who_may_call_what`<br>`tests/unit/test_api.py::test_short_or_malformed_keys_stop_the_start` | Unit | CI, image |
| T18.6 | Duplicates (D-114): the same loan with the same versions twice gives one row and the same answer, marked as stored earlier; with a new champion, a new row | `tests/integration/test_api.py::test_the_same_loan_and_pair_is_stored_once` | Integration | CI |
| T18.7 | Synchronous writing (D-121): no prediction leaves without its stored row (in memory); with Postgres down, 503 and no prediction; a batch that fails halfway through its inserts leaves none of its loans stored | `tests/unit/test_api.py::test_no_prediction_leaves_without_being_stored`<br>`tests/integration/test_api.py::test_with_postgres_down_nothing_is_predicted`<br>`tests/integration/test_api.py::test_a_batch_that_fails_halfway_stores_nothing` | Unit, integration | CI, image |
| T18.8 | Start: the API is not ready (503) until it can load the champions, and becomes ready when the registry answers (in memory); it loads the champion trio from the MLflow server and `/health` shows the versions | `tests/unit/test_api.py::test_the_api_is_not_ready_until_it_can_load_the_champions`<br>`tests/integration/test_api.py::test_the_champions_come_from_the_mlflow_registry` | Unit, integration | CI, image |
| T18.9 | Reload (D-111): after a promotion `/admin/reload` serves the new pair at once; polling finds a moved alias without the notice (interval shortened); a champion that fails to load leaves the pair in use and writes one `model_load_failed` alert; with concurrent requests during the swap, none mixes versions | `tests/unit/test_api.py::test_a_new_champion_is_served_at_once_after_the_notice`<br>`tests/unit/test_api.py::test_polling_finds_a_new_champion_without_the_notice`<br>`tests/unit/test_api.py::test_a_champion_that_fails_to_load_leaves_the_pair_in_use`<br>`tests/unit/test_api.py::test_no_request_mixes_two_pairs_during_a_swap` | Unit | CI, image |
| T18.10 | A buy rule of another PD and LGD pair, no rule yet, or a month whose threshold the flow has not computed: the risk and the expected return are served and the threshold is "not available" | `tests/unit/test_api.py::test_a_rule_of_another_pair_gives_no_threshold`<br>`tests/unit/test_api.py::test_no_rule_yet_gives_no_threshold`<br>`tests/unit/test_api.py::test_a_month_with_no_threshold_yet_gives_no_threshold` | Unit | CI, image |
| T18.11 | What is stored: the row of `serving.predictions` has the request, the 30 features the model saw and the SHAP vector, and base value plus contributions gives the PD (additivity); the row of `serving.requests` has endpoint, status, latency, client and number of loans, and no free text of valid requests | `tests/integration/test_api.py::test_what_is_stored_with_each_prediction` | Integration | CI |
| T18.12 | Logs: one JSON line per request with id, path, status, latency and versions, with no key and no body | `tests/unit/test_api.py::test_one_json_line_per_request_without_keys_or_bodies` | Unit | CI, image |
| T18.13 | Load (D-122): the API in its own process takes an open load of 20 single-loan requests a second for 60 s with p95 under 200 ms; the capacity (answers a second with 20 busy clients for 20 s) is measured and printed with no assertion; a batch of 1,000 loans takes under 30 s | `tests/integration/test_api.py::test_latency_under_load` | Integration | CI |
| T18.14 | The API runs in compose from the `serve` image with its healthcheck: healthy, alive, the database reachable, the package version, and 401 with no key. B5 (800 MB) and B7 (no training libraries) keep checking that image | `tests/integration/test_api.py::test_the_api_runs_in_compose_from_the_serve_image` | Integration | CI |
| T18.15 | Data test: the real delivery of 2014-02 (15,269 loans), sent as the provider wrote it in batches of 1,000 to an API serving models trained at T0 with the rule of F7b fitted at T0 and the threshold of 2014-02 computed from the listings of 2014-01, gives exactly what scoring the month in process gives, with no refusal; every covered answer carries that threshold; every answer is stored | `tests/data/test_api_data.py::test_a_real_month_through_the_api_equals_scoring_in_process` | Data | Local |

## T19 Buy rule in the flow

F5, step 5.1, first pull request (D-111, D-120). Integration tests: the monthly flow runs in process against a database of its own and the MLflow server, on the small made-up source; a small HTTP server stands in for the API and records what it receives.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T19.1 | When the PD or LGD champion changes, the flow registers a buy rule with the table of `a` and `c` and the grade baseline fitted on the training set (fitting again gives the same; every share with its 95% interval and its loans) and the versions of the pair, with every required field of its run (D-079), moves its alias and records a `promoted` alert; running the month again creates no version; a new PD champion makes a new rule, and going back reuses the old one | `tests/integration/test_buy_rule.py::test_the_flow_registers_the_rule_of_the_champion_pair` | Integration | CI |
| T19.2 | After a promotion the flow calls `/admin/reload` with the admin key, and a run with no change sends no notice; with an API that does not answer the flow goes on and records one `reload_failed` warning, without the key | `tests/integration/test_buy_rule.py::test_the_flow_tells_the_api_after_a_promotion` | Integration | CI |

## T20 Purchases

F5, old step 4.2, second pull request (D-124, D-126, D-128, D-129). Unit tests run the application in process on made-up champions with the in-memory store, as T18; T20.5 runs the same store against a migrated database of its own.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T20.1 | Every answer of `/predict` carries its `prediction_id`; a valid purchase (order, prediction, 25 dollars) gets 200 with status `created` and is stored with client, loan, prediction, amount and order number | `tests/unit/test_purchases.py::test_a_purchase_of_a_stored_prediction_is_recorded` | Unit | CI, image |
| T20.2 | Idempotency (D-129): the same order twice gives one row and the same purchase, marked `stored_earlier`; the same order number with another content is refused with 409; a new order on the same loan adds to the share (a repurchase); another client can buy the same loan, even with the same order number | `tests/unit/test_purchases.py::test_an_order_number_makes_a_repeat_harmless_and_allows_repurchases` | Unit | CI, image |
| T20.3 | Refusals per purchase (422, with the column), the rest of the request recorded: an unknown prediction id, an amount that is not a multiple of 25, zero, negative, not a whole number or missing, a client's share above the loan's amount, an unknown field, an empty order number; the request row keeps the refused body and errors. A malformed request (more than the limit, empty, not a list, a wrong key) is refused whole; no key or a wrong key gives 401, the admin key 403 | `tests/unit/test_purchases.py::test_a_wrong_purchase_is_refused_on_its_own`<br>`tests/unit/test_purchases.py::test_a_malformed_request_is_refused_whole`<br>`tests/unit/test_purchases.py::test_purchases_need_a_predict_key` | Unit | CI, image |
| T20.4 | Exceptions are recorded, not refused (D-126): a purchase that passes the threshold, one below it, one with no threshold and one of an uncovered term are all accepted, with their `policy` | `tests/unit/test_purchases.py::test_exceptions_to_the_rule_are_recorded_not_refused` | Unit | CI, image |
| T20.5 | With the real Postgres: the unique (client, order number) is in the database; each request leaves its row in `serving.requests` with client and counts; two requests at once with the same order leave one row, and two orders at once that each fill a loan leave one; a request that fails halfway records no purchase and no request | `tests/integration/test_purchases.py::test_the_database_keeps_one_row_per_order_and_whole_requests`<br>`tests/integration/test_purchases.py::test_two_requests_at_once_cannot_duplicate_an_order_or_overfill_a_loan`<br>`tests/integration/test_purchases.py::test_a_request_that_fails_halfway_records_nothing` | Integration | CI |

## T21 Simulated investor

F5, old step 4.2, second pull request (D-123, D-125, D-127). T21.1 is a unit test of the rule; T21.2 to T21.5 check the clock story of `tests/integration/test_clock.py` (T17), where the API now runs in a process of its own, batches are of 4 listings so that each month takes several, and one advance of 2012-04 finds the API out of reach.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T21.1 | The investor's rule by hand (D-085, D-304): K is 10% of the loans listed the month before, rounded down; the loans that pass the threshold of the month are bought in listing order until K, 25 dollars each; an uncovered loan or one below the threshold is never bought; with fewer passing than K all are bought, with K above the whole month only those that pass, and with no threshold nothing; the same as `value.buy_by_threshold` on the same loans | `tests/unit/test_replayer.py::test_the_investor_buys_what_passes_in_listing_order_up_to_k` | Unit | CI, image |
| T21.2 | Months (D-127): nothing up to T0 is sent to the API; from the month after, every listing of each month is sent, in batches never above the limit, and has exactly one prediction | `tests/integration/test_clock.py::test_the_investor_sends_every_listing_after_t0_once` | Integration | CI |
| T21.3 | Order inside `advance` (D-123): the loans of the retraining month 2012-04, and of 2012-05, are scored by the champions promoted before that month | `tests/integration/test_clock.py::test_a_month_is_scored_by_the_champions_of_the_month_before` | Integration | CI |
| T21.4 | Failures (D-125): with the API out of reach, the investor's task runs 1 + 3 times (waits set to 0), the advance fails and the clock stays; the next advance does the month; a month repeated after the system's flow failed is not sent again; an investor that stopped after buying sends the month again with no prediction or purchase stored twice; a listing the API refuses is not bought, is counted in the month's summary and the month completes | `tests/integration/test_clock.py::test_the_investor_retries_a_missing_api_and_never_buys_twice` | Integration | CI |
| T21.5 | The whole story: for every month invested, the purchases in `serving.purchases` are exactly what the rule gives on the predictions in `serving.predictions` (same loans, linked to their predictions, 25 dollars, `passes`), and `sim.invested` has its counts; no loan is bought twice | `tests/integration/test_clock.py::test_what_was_bought_is_what_the_rule_gives_on_the_predictions` | Integration | CI |

## T22 Delivery

F5, step 5.2, third pull request (D-130 to D-136). What runs only on main (the job `publish`) is checked here on every pull request: its rules in the YAML (T22.2), its smoke test on the images just built (T22.3) and its program against a registry of its own (T22.4). The smoke test and the rehearsal start their own services under a compose project of their own, on free ports, and remove them at the end.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T22.1 | Names and tags (D-132): main gives `sha-` and 7 characters of the commit, then `main`; a tag `vX.Y.Z` gives the same commit tag, reused, then `X.Y.Z`; the owner is lowercase for GHCR; a tag that is not the version of `pyproject.toml`, not of the form `vX.Y.Z`, another branch, a pull request or a commit that is not a full hash publish nothing and say why; a release of a commit with no published images fails and changes nothing | `tests/unit/test_release.py::test_main_publishes_the_commit_tag_and_then_moves_main`<br>`tests/unit/test_release.py::test_a_release_tag_reuses_the_commit_and_adds_its_version`<br>`tests/unit/test_release.py::test_anything_else_publishes_nothing_and_says_why`<br>`tests/unit/test_release.py::test_a_release_of_a_commit_never_published_from_main_fails` | Unit | CI, image |
| T22.2 | The rules in the workflows (D-133, D-135): `publish` needs the seven jobs (D-174, D-176) and runs only on a push to main or a tag `v*`; only it can write packages, every other job reads; it builds nothing and takes the images the integration job saved; Trivy (HIGH and CRITICAL, blocking, with the exceptions file) runs before the publication; runs are cancelled only on pull requests; every action is pinned by its commit; the Monday scan reads the published `main` images | `tests/unit/test_workflows.py::test_publish_runs_only_on_main_and_releases_after_the_seven_jobs`<br>`tests/unit/test_workflows.py::test_only_publish_can_write_packages`<br>`tests/unit/test_workflows.py::test_publish_builds_nothing_and_goes_scan_push_smoke_promote`<br>`tests/unit/test_workflows.py::test_every_action_is_pinned_by_its_commit`<br>`tests/unit/test_workflows.py::test_the_weekly_scan_reads_the_published_main_images` | Unit | CI, image |
| T22.3 | The smoke test (D-134) on the images of the pull request: it passes on good images (`/health` 200, a prediction with PD and LGD in range, train carrying its commit); it fails, saying where, when the API never gets ready (no champion: `/health` 503) and when train carries another commit; it leaves no service behind | `tests/integration/test_smoke.py::test_the_smoke_test_passes_on_good_images_and_leaves_nothing`<br>`tests/integration/test_smoke.py::test_the_smoke_test_fails_when_the_api_never_gets_ready`<br>`tests/integration/test_smoke.py::test_the_smoke_test_fails_when_train_carries_another_commit` | Integration | CI |
| T22.4 | Rehearsal of the publication against a throwaway registry (D-132 to D-134): the images pulled back are the tested ones and `main` points to their digest; a failed smoke test leaves `main` where it was and the failed images under their commit; the tag of a commit is never rewritten with other images; a release tags the published images with the version without pushing anything else | `tests/integration/test_release.py::test_the_published_images_are_the_tested_ones_and_main_points_to_them`<br>`tests/integration/test_release.py::test_a_failed_smoke_test_leaves_main_where_it_was`<br>`tests/integration/test_release.py::test_the_tag_of_a_commit_is_never_rewritten`<br>`tests/integration/test_release.py::test_a_release_tags_the_published_images_without_pushing` | Integration | CI |
| T22.5 | The brakes of the publication program, with a registry in memory: an image that was not tested is never pushed; an image pulled back that is not the tested one, a version already on another image, or a moved tag on another digest (E-051) stop the publication without moving `main`; a repeated run of the same commit finishes without pushing again; a fresh pull drops the local copies first; the answers of `docker` become clear errors ("not found" is absence, anything else stops); the command line exits 1 with the reason, and on success writes the summary of what it published | `tests/unit/test_publish.py::test_an_image_that_was_not_tested_is_never_pushed`<br>`tests/unit/test_publish.py::test_an_image_pulled_back_that_is_not_the_tested_one_stops_everything`<br>`tests/unit/test_publish.py::test_a_version_already_on_another_image_is_never_rewritten`<br>`tests/unit/test_publish.py::test_a_moved_tag_that_lands_on_another_digest_is_reported`<br>`tests/unit/test_publish.py::test_a_repeated_run_of_the_same_commit_finishes_without_pushing_again`<br>`tests/unit/test_publish.py::test_a_fresh_pull_drops_the_local_copies_before_pulling`<br>`tests/unit/test_publish.py::test_answers_of_docker_become_clear_errors`<br>`tests/unit/test_publish.py::test_the_command_line_says_why_it_stops_and_summarises_what_it_published` | Unit | CI, image |
| T22.6 | The admin key of the API in compose (D-111, D-118): every service of the `train` image is classified as running the monthly flow (worker, clock) or not (MLflow, Prefect), so a new one forces the choice; the two that run it get `API_URL` and `API_ADMIN_KEY`, so after a promotion they can tell the API to reload; no other service gets the admin key | `tests/unit/test_compose.py::test_every_service_of_the_train_image_is_classified`<br>`tests/unit/test_compose.py::test_the_services_that_run_the_flow_can_tell_the_api_to_reload`<br>`tests/unit/test_compose.py::test_no_other_service_has_the_admin_key` | Unit | CI, image |
| T22.7 | The smoke test sets every variable compose requires (E-064): every `${NAME:?...}` of `docker-compose.yml` is set, not empty, by the environment the smoke test gives compose (the function `environment` of `tests/smoke.py`), so a new required variable fails in the pull request and not on main, where the smoke test runs | `tests/unit/test_compose.py::test_the_smoke_test_sets_every_variable_compose_requires` | Unit | CI, image |

## T23 Drift

F6, step 6.1, first pull request (D-139, D-140). Pure functions of `credit_risk/monitoring/drift.py` on the made-up loans of the training tests, turned into the 30 features by `credit_risk.features`.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T23.1 | The PSI of a distribution against itself is 0, and the two worked examples of `grade` given to Juan give 0.052 and 0.272; shares over different bins are refused | `tests/unit/test_monitoring.py::test_psi_is_zero_for_the_same_shares_and_matches_the_hand_examples` | Unit | CI, image |
| T23.2 | No change, no drift: two samples of 20,000 loans of the same distribution give a PSI under 0.01 in each of the 30 features | `tests/unit/test_monitoring.py::test_two_samples_of_the_same_distribution_show_no_drift` | Unit | CI, image |
| T23.3 | An injected change is seen in that variable only: `int_rate` 2 points higher, or grade D more than doubled (the second example), gives a PSI above 0.25 in it and under 0.01 in every other feature | `tests/unit/test_monitoring.py::test_an_injected_change_is_seen_in_that_variable_only` | Unit | CI, image |
| T23.4 | The bins come from the reference: cut at its deciles, a value out of range falls in the bin at that end, a value equal to a cut point in the bin that ends there, and a variable that is almost always 0 gets its cut points once and no empty twin bins | `tests/unit/test_monitoring.py::test_bins_are_cut_at_the_deciles_of_the_reference` | Unit | CI, image |
| T23.5 | Missing and new values have their own bins: a category never seen is counted as new and moves the PSI; an empty bin counts with the floor of 0.01%, never infinity; numbers outside the range of the reference are new, missing ones (null or NaN) go to their bin | `tests/unit/test_monitoring.py::test_missing_and_new_values_have_their_own_bin` | Unit | CI, image |
| T23.6 | The KS statistic is that of `scipy.stats.ks_2samp` against the reference sample, which is the whole reference up to 5,000 values and a fixed draw above; none for categorical variables | `tests/unit/test_monitoring.py::test_ks_is_the_scipy_statistic_against_the_reference_sample` | Unit | CI, image |

## T24 Monitoring reference

F6, step 6.1, first pull request (D-138, D-142). On the clock story of `tests/integration/test_clock.py` (T17), where the flow builds the references.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T24.1 | Every pair of champions that answered, and the pair in service, has a reference with the cutoff of its later model and the listings of cutoff - 12 to cutoff - 1, one row per watched variable; none is deleted; the first pair, trained at T0 (2012-01), has 2011 | `tests/integration/test_clock.py::test_each_pair_of_champions_has_the_reference_of_the_12_months_before_its_cutoff` | Integration | CI |
| T24.2 | The reference scores a loan exactly as the API did: for the loans of 2012-02, the PD, the LGD and the expected loss rate of the reference are those stored by the API | `tests/integration/test_clock.py::test_the_reference_scores_a_loan_exactly_as_the_api_did` | Integration | CI |
| T24.3 | Building a reference writes nothing to `serving.predictions`, `serving.requests` or `serving.purchases`, and is done once per pair | `tests/integration/test_clock.py::test_building_a_reference_writes_nothing_to_the_predictions` | Integration | CI |

## T25 Early warning

F6, step 6.1, first pull request (D-143). The share of first-year defaults by hand (unit) and from the database (integration); the cohort with loans written straight into Postgres.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T25.1 | The share of the defaults that came in the first year, by term and grade, matches the hand computation; a grade with fewer than 50 defaults takes the share of its term; in the database, only the cohorts matured at the cutoff, their defaults delivered by then and the statuses of the current policy count | `tests/unit/test_monitoring.py::test_first_year_share_by_term_and_grade_with_the_term_for_small_grades`<br>`tests/integration/test_monitoring.py::test_the_first_year_share_is_measured_on_the_cohorts_matured_at_the_cutoff` | Unit, integration | CI |
| T25.2 | Only labels already delivered count: cohort c is measured in month c + 17 with the outcomes delivered by then; an early default delivered later does not count; a last payment at issue + 11 is early, at issue + 12 is not; before c + 17 the cohort has no row | `tests/integration/test_monitoring.py::test_the_early_warning_counts_only_the_outcomes_delivered_by_its_month` | Integration | CI |
| T25.3 | The ratio and its 95% Wilson interval: observed equal to expected gives an interval around 1, twice gives one above 1; the interval against its formula and at both edges (E-057); the AUC on the 12-month default | `tests/unit/test_monitoring.py::test_the_ratio_and_its_wilson_interval` | Unit | CI, image |
| T25.4 | Each cohort is measured with the PD version that predicted it, with the first-year share at that version's cutoff; a loan scored again later counts with its first answer | `tests/integration/test_monitoring.py::test_each_cohort_is_measured_with_the_model_version_that_predicted_it` | Integration | CI |

## T26 Real performance

F6, step 6.1, first pull request (D-144).

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T26.1 | A cohort is measured only when it matures (term + 5) and with the outcomes delivered by then: one arriving later is unresolved; the LGD only on defaults resolved at least 12 months before; a 60-month loan of the same cohort is not measured yet | `tests/integration/test_monitoring.py::test_a_cohort_is_measured_when_it_matures_with_the_outcomes_known_then` | Integration | CI |
| T26.2 | The metrics are those of F3 for the same data: AUC, Brier score and calibration error overall and by grade as `credit_risk.compare`; RMSE and level of the LGD; the realised return of the purchases as `credit_risk.business` | `tests/unit/test_monitoring.py::test_performance_uses_the_metrics_of_promotion_and_the_returns_of_business` | Unit | CI, image |

## T27 Monitoring in the flow

F6, step 6.1, first pull request (D-145, D-146). T27.2, T27.4 and T27.5 on the clock story of `tests/integration/test_clock.py`.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T27.1 | The migration of `monitoring` goes up, down and up again; the tables refuse impossible rows: a negative PSI, a drift of a variable with no reference, an interval whose lower end is above the ratio, an early warning not measured at cohort + 17 | `tests/integration/test_monitoring.py::test_the_monitoring_tables_migrate_and_refuse_impossible_rows` | Integration | CI |
| T27.2 | `monitor` runs every month right after `load`, then `business` (D-311), and before `version`; T0, with no predictions yet, is noted and does not fail | `tests/integration/test_clock.py::test_monitor_runs_every_month_after_load_and_before_training` | Integration | CI |
| T27.3 | Measuring a month again gives the same rows, not more; after an outcome changes, running the month again replaces its rows | `tests/integration/test_monitoring.py::test_measuring_a_month_again_replaces_its_rows` | Integration | CI |
| T27.4 | A failed `monitor` fails the month: a `flow_failed` alert names the task and its error, the clock does not move, and the next advance does the month | `tests/integration/test_clock.py::test_a_failed_monitor_fails_the_month_and_the_clock_stays` | Integration | CI |
| T27.5 | Every month of the story with predictions keeps its drift: 33 rows (30 features, 3 predictions) per pair that answered; T0 has none | `tests/integration/test_clock.py::test_every_month_with_predictions_keeps_its_drift` | Integration | CI |

## T28 Monitoring on the real data

F6, step 6.1, first pull request (D-143, D-145). Local only, like every data test.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T28.1 | The share of first-year defaults on the cohorts matured at T0 agrees with the audit: 41% for 36 months, within 5 points; only 36-month loans have matured | `tests/data/test_monitoring_data.py::test_the_first_year_share_at_t0_agrees_with_the_audit` | Data | Local |
| T28.2 | The real year of T17.9: every month from 2014-02 to 2014-12 has its drift for the 30 features and the 3 predictions of each pair that answered, and T0 none; it prints the largest PSI of each month without fixing any value (thresholds are for 6.2) | `tests/data/test_clock_data.py::test_every_month_of_the_real_year_with_predictions_has_its_drift` | Data | Local |

## T29 Alert rules

F6, step 6.2, second pull request (D-147, D-149, D-151, D-156). Pure functions of `credit_risk/monitoring/alerting.py`; the thresholds are read from the packaged file, so the tests hold whatever its values are.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T29.1 | The thresholds file is validated when loaded: every signal of D-149 is there, each value within its possible range and with a written reason; a missing section or value, a value out of range, a value that is not a number, a missing reason or a file that does not parse is refused with a clear message. Every new kind has the severity of D-149 | `tests/unit/test_alerting.py::test_the_thresholds_file_is_complete_in_range_and_explained` | Unit | CI, image |
| T29.2 | The layers of D-149: an input variable with a huge PSI raises nothing; a prediction above its threshold raises a `prediction_drift` warning naming its signal and pair; at or below its threshold, nothing | `tests/unit/test_alerting.py::test_only_the_predictions_alert_and_only_above_their_threshold` | Unit | CI, image |
| T29.3 | The early warning raises an alert only when the lower end of its interval is above the threshold; a high ratio whose interval crosses it, or a lower end equal to it, raises nothing | `tests/unit/test_alerting.py::test_the_early_warning_alerts_only_with_its_whole_interval_above` | Unit | CI, image |
| T29.4 | A matured cohort whose whole AUC interval is below the validation AUC minus the margin, whose whole calibration interval is above its margin, or whose LGD level error is beyond its threshold, raises a `performance_drop` error each; within, or by grade only, nothing; a PD version with no validation AUC is not judged on its AUC | `tests/unit/test_alerting.py::test_a_matured_cohort_clearly_worse_than_validation_is_an_error` | Unit | CI, image |
| T29.5 | A new LGD with a level correction beyond the threshold (either sign) raises an `lgd_level_shift` warning that states its verdict, promoted or not, which the rule never changes; at or below the threshold, nothing | `tests/unit/test_alerting.py::test_a_large_level_correction_warns_and_leaves_the_verdict_alone` | Unit | CI, image |

## T30 Alerts in the flow

F6, step 6.2, second pull request (D-147, D-149). Postgres only, like T27.3: the reference is a made-up set of 600 PDs and the months are written straight into `serving.predictions`.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T30.1 | An injected change raises the alert (asked by the playbook): a month drawn like the reference records nothing; a month with the PD doubled makes `monitor` record a `prediction_drift` warning for the PD, with its PSI equal to the stored drift, and none for the LGD | `tests/integration/test_alerting.py::test_an_injected_change_of_the_pd_raises_the_alert` | Integration | CI |
| T30.2 | Measuring a month again records each alert once: the second run finds the same alerts and records none | `tests/integration/test_alerting.py::test_measuring_a_month_again_records_each_alert_once` | Integration | CI |
| T30.3 | The migration accepts the four new kinds with their severity, each signal or version once; it refuses an unknown kind and a monitoring alert with no signal | `tests/integration/test_alerting.py::test_the_new_kinds_are_accepted_with_their_severity_and_others_refused` | Integration | CI |

## T31 Task runs

F6, step 6.2, second pull request (D-154), on the clock story of `tests/integration/test_clock.py`.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T31.1 | Every task of every month of the story leaves one row in `ops.task_runs` with its month, name, start, seconds (0 or more) and state `completed`; the tasks of each month are the ones its flow ran | `tests/integration/test_clock.py::test_every_task_of_a_month_leaves_its_run` | Integration | CI |
| T31.2 | The `load` that fails in 2012-03 leaves its row `failed` with its error; the month done again adds a `completed` row in another flow run and leaves the failed one as it was | `tests/integration/test_clock.py::test_a_failed_task_leaves_its_failed_run_and_the_month_again_adds_rows` | Integration | CI |

## T32 Grafana

F6, step 6.2, second pull request (D-147, D-148, D-152 to D-155). Grafana of docker compose; the channel of the tests is a webhook to a receiver inside the test process (Grafana is started again with `GRAFANA_WEBHOOK_URL`, and once more without it at the end).

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T32.1 | Grafana starts healthy with the four dashboards, the data source (as `grafana_reader`) and the delivery rule already provisioned, read through its API (asked by the playbook: "the dashboard is created automatically"); each dashboard links to the four | `tests/integration/test_grafana.py::test_grafana_starts_with_its_dashboards_source_and_rule_provisioned` | Integration | CI |
| T32.2 | Every SQL query of every panel of the four dashboards runs as `grafana_reader` on the migrated test database and returns the columns its panel expects (D-153) | `tests/integration/test_grafana.py::test_every_panel_query_runs_as_the_reader` | Integration | CI |
| T32.3 | `grafana_reader` reads the tables of the dashboards and nothing else (`raw`, `clean`, `serving.predictions`, `serving.purchases`, `ops.ingest_log` refused); it is read-only by default and, even when it asks to write, cannot insert, update, delete or truncate | `tests/integration/test_grafana.py::test_the_reader_reads_the_dashboards_tables_and_nothing_else` | Integration | CI |
| T32.4 | Delivery end to end: a new warning in `ops.alerts` reaches the receiver once within 2 minutes, with its kind, severity and message; 35 seconds later (three more evaluations) it has not been sent again, and an `info` was never sent | `tests/integration/test_grafana.py::test_a_new_warning_reaches_the_channel_once` | Integration | CI |
| T32.5 | Without the Telegram secrets Grafana starts, its contact point has the webhook only, the dashboards are loaded, and delivery works (T32.4, in the same state) | `tests/integration/test_grafana.py::test_without_telegram_grafana_starts_and_the_other_channel_works` | Integration | CI |
| T32.6 | Without logging in, the API of dashboards and data sources answers 401 and a dashboard page sends to the login: no anonymous access (D-155) | `tests/integration/test_grafana.py::test_nothing_is_shown_without_logging_in` | Integration | CI |

## T33 Calibration and exam

F6, step 6.2, second pull request (D-150, D-156), written up in [thresholds.md](thresholds.md). T33.1 has a unit part; T33.3 is a unit test on the committed summary of the study; T33.1, T33.2 and T33.4 read the database that `make exam` leaves (it takes hours, more than a test may; the tests fail with what to run when it is missing). T33.5 and T33.6 run the whole study and its command line in CI, on the small made-up history the clock tests (T17) leave, with dates of their own (D-157).

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T33.1 | The study does not look at the future: every month, cohort and cutoff it asks the database for, and every one in its result, is no later than 2013-12; and `check_known` refuses a month of 2014 with a clear message | `tests/unit/test_alerting.py::test_the_study_refuses_anything_unknown_at_t0`, `tests/data/test_calibration_data.py::test_the_study_reads_nothing_after_what_was_known_at_t0` | Unit, data | CI, image (unit part); local |
| T33.2 | The study is reproducible: two runs give the same result, its summary is the committed `reports/thresholds/summary.json`, and the tables published in `docs/thresholds.md` are the ones it writes (like D-065 for the notebook) | `tests/data/test_calibration_data.py::test_the_study_is_reproducible_and_its_published_tables_are_its_own` | Data | Local |
| T33.3 | The values of the thresholds file follow the written rules of the study (`calibrate.propose` on the committed summary); on made-up studies, an old reference does not count, a correction of either sign counts, and a signal above every value of the grid is refused | `tests/unit/test_alerting.py::test_the_thresholds_follow_the_written_rules_of_the_study` | Unit | CI, image |
| T33.4 | The exam: the simulation 2014-01 to 2018-12 with the thresholds frozen ran every month (no `flow_failed`), every month with predictions has its drift, and the alerts of each kind and month are the committed `reports/thresholds/exam.json` and the table of `docs/thresholds.md` | `tests/data/test_calibration_data.py::test_the_exam_runs_every_month_and_raises_the_documented_alerts` | Data | Local |
| T33.5 | The whole study on the history of the clock tests, with T0 at 2012-01: every month it asks the database for (the same record as T33.1) is no later than 2011-12, and so is every month of its result; each of its four parts (drift, early warning, performance, LGD level) has at least one row; on about 15 loans a month the rules of `propose` refuse to choose a threshold, with their clear message, instead of guessing one (that they choose values of their grids is T33.3, on the real study); two runs give the same summary | `tests/integration/test_clock.py::test_the_study_runs_whole_on_the_story_and_reads_nothing_after_t0` | Integration | CI |
| T33.6 | The command line of `make calibrate` on a folder holding a copy of `docs/thresholds.md`: it writes the summary of the study, the exam file and the tables between their markers, and leaves the rest of the document as it was, then stops with the refusal of the rules (T33.5) instead of hiding it; the exam table lists exactly the alerts of the threshold kinds in the story's `ops.alerts`, by month and kind (the story raises some, so the table is not empty), and its totals are their counts | `tests/integration/test_clock.py::test_the_command_line_writes_the_summary_the_exam_and_only_the_tables` | Integration | CI |

## T34 Fresh start without champions

F6, step 6.2, after PR #23 (D-158). The API on a registry with no champion yet, and the new kind in the database.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T34.1 | An API started with an empty registry answers 503 ("no champion models loaded yet") and records one `no_champion_yet` alert of severity info and no `model_load_failed`; asking the registry again, or with only the PD champion registered, adds no alert; once both are registered it loads and serves them | `tests/unit/test_api.py::test_a_fresh_start_waits_for_its_first_champions_with_one_info` | Unit | CI, image |
| T34.2 | An API that served a pair and then finds no PD champion in the registry keeps serving the pair it had and records a `model_load_failed` error, not a `no_champion_yet` | `tests/unit/test_api.py::test_a_champion_gone_after_serving_is_still_an_error` | Unit | CI, image |
| T34.3 | The migration accepts `no_champion_yet` with severity info and still refuses an unknown kind; that an info is never delivered is T32.4 | `tests/integration/test_alerting.py::test_the_kind_of_a_fresh_start_is_accepted_as_info` | Integration | CI |

## T35 Engineered features

F6, before step 6.3, after PR #24 (D-159 to D-164), written up in [features.md](features.md). T35.1 to T35.6 and T35.8 run in CI; T35.7 reads the database that `make exam` leaves and runs the whole experiment with the real number of trials, so it is local.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T35.1 | Each candidate is computed as written: the instalment of 10,000 at 12% over 36 months is 332.14; payment to income, loan to income, log income, revolving to income and DTI after the loan on that loan; the sub grade number of A1, A5, B1 and G5 is 1, 5, 6 and 35, and of an unknown or missing sub grade is missing; a zero rate gives the amount over the months; with an income missing, zero or negative every ratio over it is missing, never infinite, and the instalment is still computed | `tests/unit/test_selection.py::test_each_candidate_is_computed_as_written` | Unit | CI, image |
| T35.2 | Every source of every candidate is visible at listing in the data dictionary and is one of the 30 features; a whole set gives the same values, bit for bit, as every row computed alone ([E-068](errors.md#e-068)) | `tests/unit/test_selection.py::test_the_candidates_read_only_what_is_visible_at_listing` | Unit | CI, image |
| T35.3 | On made-up data where the label follows `x` and `signal`, forward selection on top of `x` takes `signal`, leaves its noisier copy (which passes alone at the first step) and the noise, and stops; every trial is kept; a step uses the 80% interval, narrower than the 95% one | `tests/unit/test_selection.py::test_forward_selection_takes_the_signal_and_leaves_its_copy_and_the_noise` | Unit | CI, image |
| T35.4 | On the synthetic training set, with a label in which the heaviest payments to income carry more risk: the inner frame holds exactly the training rows and its cutoff is six months earlier; every row the selection fits or scores on is a training row; the PD chooses the payment to income, and the confirmation on validation runs and accepts it; only a target that chose something is confirmed | `tests/unit/test_selection.py::test_the_selection_sees_only_training_rows_and_validation_only_confirms` | Unit | CI, image |
| T35.5 | The confirmation accepts a set only when the 95% interval of the improvement on validation is above zero, and rejects one that does not change the predictions; with nothing chosen, validation is never asked for and nothing is accepted | `tests/unit/test_selection.py::test_the_confirmation_accepts_only_a_clear_improvement_on_validation` | Unit | CI, image |
| T35.6 | The directions of the six candidates of D-163, none for the instalment; a logistic regression with every candidate keeps every sign at three strengths of regularisation, and LightGBM gets exactly the constraints of the directions | `tests/unit/test_selection.py::test_the_new_features_of_the_pd_keep_their_directions` | Unit | CI, image |
| T35.7 | On the real data: the experiment asks only for the training set at T0, which holds no loan listed at T0 or later; run again it gives the committed `reports/features/selection.json`, and the tables of `docs/features.md` are those of that report | `tests/data/test_selection_data.py::test_the_experiment_at_t0_reads_nothing_later_and_its_published_result_is_its_own` | Data | Local |
| T35.8 | On a result made by hand (the PD chooses and confirms a candidate, the LGD chooses nothing): the report and the tables say what the result says, one row per trial; publishing changes only what lies between the markers and twice gives the same document; the command line, with only the reading at T0 replaced, writes the report and the tables into a copy of `docs/features.md` and leaves the rest of it as it was; a trial or a confirmation scored on other rows is refused | `tests/unit/test_selection.py::test_the_result_is_published_as_found_and_only_between_the_markers` | Unit | CI, image |

## T36 Retraining on alerts and the level of the PD

F6, step 6.3 (D-165 to D-172). T36.1 to T36.7 run in CI; T36.8 runs the whole exam 2014 to 2018 again, which takes hours, so it is local.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T36.1 | On made-up cohorts with 1.2 times the first-year defaults a model expects, the factor makes the corrected model expect exactly the defaults observed; every PD stays between 0 and 1, the order of the loans and the AUC do not change, and two factors multiply; when the 95% interval contains 1 the factor is 1; with fewer defaults than expected the factor lowers every PD; a term not covered or a loan with no known share is left out | `tests/unit/test_level.py::test_the_factor_matches_the_first_year_defaults_and_keeps_the_ranking`, `tests/unit/test_level.py::test_a_factor_within_the_noise_is_one_and_fewer_defaults_lower_the_pd` | Unit | CI, image |
| T36.2 | The window of a month is its six newest cohorts with a known first year, `M − 22` to `M − 17`; read from Postgres, only those cohorts count, a default delivered after the month or after the first year is not early, a loan scored twice counts with its first prediction, and the factor scores the loans again with the model it corrects, never with the PD stored by the API | `tests/unit/test_level.py::test_the_window_is_the_six_newest_cohorts_with_a_known_first_year`, `tests/integration/test_level.py::test_the_window_reads_its_six_cohorts_with_only_what_is_known_at_the_month` | Unit and integration | CI |
| T36.3 | The level version predicts the PD of its base version with the factor applied, and the API loads it like any version; its registry tags hold the base version, the month and the role, its run the factor and its interval, its evidence the cohorts, and its card says what it corrects; rollback goes back to the base version | `tests/unit/test_level.py::test_the_level_version_is_its_base_with_the_factor_and_rolls_back` | Unit | CI, image |
| T36.4 | A challenger no better than the champion is not promoted; the champion the usual rules leave gets its factor; out of the noise a new version is registered and promoted with its evidence in MLflow, the same month again registers nothing more; within the noise nothing is registered | `tests/unit/test_level.py::test_the_champion_after_the_usual_rules_gets_its_factor_only_out_of_the_noise` | Unit | CI, image |
| T36.5 | Out of the calendar, an outcome alert with a champion whose factor excludes 1 retrains; with a champion whose factor contains 1 it does not, and the alert stays; the drift of the predictions alone never retrains and does not even measure the champion; the flow then runs every task of a retraining once, and a quarter month retrains once without asking the trigger | `tests/unit/test_level.py::test_an_outcome_alert_retrains_only_if_the_champion_also_misses`, `tests/unit/test_level.py::test_the_flow_retrains_out_of_turn_once_and_a_quarter_month_once` | Unit | CI, image |
| T36.6 | With an early warning written in `ops.alerts` and recent cohorts that default far more than the champion expects, the monthly flow of a month out of the calendar retrains, corrects the level and promotes the level version, with its decision in MLflow and its promotion in `ops.alerts` | `tests/integration/test_level.py::test_an_outcome_alert_retrains_out_of_turn_and_corrects_the_level` | Integration | CI |
| T36.7 | A month whose delivery fails validation does not retrain, even with an early warning and a performance drop open: only `load` runs, and the registry does not change | `tests/integration/test_level.py::test_a_month_that_fails_validation_does_not_retrain_even_with_alerts` | Integration | CI |
| T36.8 | The exam 2014 to 2018 again, with the trigger: at least one whole cycle (alert, trigger, retraining, documented decision), and a published comparison before and after of the calibration of the matured cohorts, the early-warning ratios and the realised return | `tests/data/test_level_data.py::test_the_exam_with_the_trigger_closes_a_cycle_and_its_comparison_is_published` | Data | Local |

## T37 Continuous integration

F7, before step 7.1 (D-174, E-070). The unit tests run once in each place, and the coverage minimums of D-064 move to a job of their own without being lost.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T37.1 | The job `integration` runs only the integration tests (no `tests/unit` in `make test-integration`, no unit tests inside the image) and keeps its coverage as `coverage-integration`; `tests` runs `make test` and keeps its coverage as `coverage-unit`; `image` builds the `test` image and runs the unit tests inside it; `coverage` needs `tests` and `integration`, downloads both files, joins them with `coverage combine`, applies the minimum of 85% of branches from `pyproject.toml` and then `diff-cover` at 90% | `tests/unit/test_workflows.py::test_each_unit_run_has_one_place_and_the_coverage_minimums_stay` | Unit | CI, image |

## T38 End to end and reproducibility

F7, step 7.1 (D-176, D-177). The simulated world becomes configuration, so that the whole system can run on the made-up world by following the README.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T38.1 | Without variables the world is the real one (the Kaggle file, its hash, T0 2014-01), and empty variables count as unset; with `SIM_SOURCE`, `SIM_SOURCE_SHA256` and `SIM_T0` it is the one given, with a cache of its own; a first month that is not `YYYY-MM` and a hash that is not a hash are refused with the name of the variable; a hash that does not match the file publishes nothing | `tests/unit/test_world.py::test_without_variables_the_world_is_the_real_one`<br>`tests/unit/test_world.py::test_with_variables_the_world_is_the_one_given`<br>`tests/unit/test_world.py::test_a_first_month_that_is_not_a_month_is_refused`<br>`tests/unit/test_world.py::test_a_hash_that_does_not_match_publishes_nothing` | Unit | CI, image |
| T38.2 | The made-up world, now in the package (`credit_risk.simulator.synthetic`), is the same file byte for byte with the same seed and another with another seed; `make synthetic` (its `main`) writes the file and sets `SIM_SOURCE`, `SIM_SOURCE_SHA256` and `SIM_T0` in `.env`, keeping the other lines, and twice gives the same `.env`; the tests take the made-up source and the valid rows from the package, not from `tests/` | `tests/unit/test_world.py::test_the_made_up_world_is_the_same_byte_for_byte_with_the_same_seed`<br>`tests/unit/test_world.py::test_make_synthetic_writes_the_file_and_points_env_at_it` | Unit | CI, image |
| T38.3 | A fresh system runs, in order, the commands of the README's block marked `e2e` (read from the README itself): `make install`, `make synthetic`, `make build`, `make up`, `make replay TO=2012-04`, each exiting 0; then the clock is at 2012-04; every month from 2012-01 is in `raw` and `clean` and no load failed; PD and LGD have a champion in MLflow; `/health` answers 200 and a `/predict` gives a PD in (0, 1) and an LGD in [0, 1], stored in `serving.predictions`; the investor bought; every month served has its drift; no task run failed; Grafana answers, shows its three dashboards and its data source (the read-only role) is healthy; no service restarted or ran out of memory, and every one but Postgres ran inside its limit (E-103) | `tests/e2e/test_readme_e2e.py::test_the_clock_is_at_the_last_month_of_the_readme`<br>`tests/e2e/test_readme_e2e.py::test_every_month_passed_validation_and_is_in_raw_and_clean`<br>`tests/e2e/test_readme_e2e.py::test_there_is_a_champion_pd_and_lgd`<br>`tests/e2e/test_readme_e2e.py::test_the_api_answers_and_stores_the_prediction`<br>`tests/e2e/test_readme_e2e.py::test_the_investor_bought`<br>`tests/e2e/test_readme_e2e.py::test_every_month_served_has_its_monitoring`<br>`tests/e2e/test_readme_e2e.py::test_no_task_failed`<br>`tests/e2e/test_readme_e2e.py::test_grafana_answers_through_its_read_only_role`<br>`tests/e2e/test_readme_e2e.py::test_no_service_restarted_or_ran_out_of_memory` | End to end | CI (job `e2e`) |
| T38.4 | The README has exactly one block marked `e2e` and it holds exactly the five commands of T38.3, in order; a README with none or with two is refused | `tests/unit/test_readme.py::test_the_readme_block_holds_exactly_the_commands_of_the_end_to_end_test`<br>`tests/unit/test_readme.py::test_a_readme_without_one_marked_block_is_refused` | Unit | CI, image |
| T38.5 | A fresh system runs, in order, the commands of the README's block marked `repro` (read from the README itself): `make install`, `make data` (the real file, with the Kaggle token), `make build`, `make up`, `make replay TO=2014-01`, each exiting 0; then the training sets in `ops.training_sets` (version, which is the hash of the rows, cutoff and sizes; not the hash of the files, which changes with the version of Polars, E-089), the run behind each champion (PD, LGD and buy rule) and every metric of every MLflow run, rounded to 4 decimals, are those of `reports/reproducibility/t0.json` | `tests/e2e/test_reproducibility_e2e.py::test_the_training_set_of_t0_is_the_published_one`<br>`tests/e2e/test_reproducibility_e2e.py::test_the_champions_are_the_published_ones`<br>`tests/e2e/test_reproducibility_e2e.py::test_every_metric_of_every_run_is_the_published_one` | Reproducibility | Weekly and by hand (workflow `reproducibility`) |

## T39 Base of the AWS account

F7, step 7.2, first pull request (D-178 to D-185). The base of the account, `infra/bootstrap/`: the bucket of the states, the trust in GitHub with its two roles, and the budget.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T39.1 | `make infra-check` checks the Terraform of every stack (`bootstrap`, `data`, `system`) without AWS and blocks on any finding: `terraform fmt -check`, `terraform validate` (init without backend), tflint with the rules for AWS, Trivy on the configuration (HIGH and CRITICAL fail) and `terraform test`; the workflow `infra.yml` runs it on every pull request with no path filter, because the ruleset requires it, and on main | `tests/unit/test_workflows.py::test_the_infra_check_runs_on_every_pull_request_and_blocks_on_every_finding` (the configuration; the check itself is the job `infra`) | Infrastructure | CI (job `infra`), image |
| T39.2 | With a simulated provider, the plan of the base (`infra/bootstrap/tests/bootstrap.tftest.hcl`): the state bucket is named after the account, cannot be emptied, keeps versions, is encrypted, never public and HTTPS only; the budget is 10 USD a month, counted before credits, warning at 25, 50 and 100 % of the actual cost and 100 % of the forecast, all to the address given; the identity provider is GitHub's with the audience of AWS; the plan role trusts only this repository, named with the fixed numbers of its owner and of itself as the tokens of GitHub name it (E-093), and only reads; the apply role trusts only `main`, creates roles only with the boundary and works only in Stockholm; the region is Stockholm; an address that is not an e-mail is refused. And no access key, IAM user or key setting exists in any Terraform file | `tests/unit/test_infra.py::test_no_access_key_or_user_exists_in_the_infrastructure`<br>`infra/bootstrap/tests/bootstrap.tftest.hcl::the_state_bucket_is_private_versioned_encrypted_and_https_only`<br>`infra/bootstrap/tests/bootstrap.tftest.hcl::the_budget_warns_four_times_before_credits`<br>`infra/bootstrap/tests/bootstrap.tftest.hcl::the_plan_role_trusts_only_this_repository_and_only_reads`<br>`infra/bootstrap/tests/bootstrap.tftest.hcl::the_apply_role_trusts_only_main_and_stays_in_its_limits`<br>`infra/bootstrap/tests/bootstrap.tftest.hcl::everything_is_in_ireland`<br>`infra/bootstrap/tests/bootstrap.tftest.hcl::an_address_that_is_not_an_email_is_refused` | Infrastructure | CI (job `infra`), image |
| T39.3 | Only these jobs ask GitHub for a token for AWS, each with exactly its permissions: `drift` of `infra-drift.yml` (`contents: read`, `id-token: write`), and the four of the system in AWS, `aws-up`, `aws-down`, `aws-ttl` and `aws-data` (also `issues: write` to tell the owner, and `actions: read` for `aws-up`), and `measure` of `business-value.yml` (`contents: read`, `id-token: write`, `actions: read`, `issues: write`, D-315, D-316); those of the system never run for a pull request and only from main; no workflow asks for it at its top; no workflow names a key of AWS (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`, `secrets.AWS`) | `tests/unit/test_workflows.py::test_only_the_drift_check_and_the_workflows_of_the_system_ask_for_a_token_for_aws`<br>`tests/unit/test_workflows.py::test_no_workflow_holds_a_key_of_aws` | Unit | CI, image |
| T39.4 | With the read-only role taken through OIDC, `terraform plan` of the base against the real account shows no change (`-detailed-exitcode`), without taking the lock; it runs every Monday, by hand and on pull requests that touch `infra/`, once the base exists | `tests/unit/test_workflows.py::test_the_drift_check_plans_read_only_and_fails_on_any_change` (the configuration; the check itself is the job `drift`) | Drift | Weekly, by hand and on pull requests touching `infra/` (workflow `infra-drift`) |
| T39.5 | Outside Stockholm the apply role reaches only the global services it needs: IAM, STS, the budget and billing, CloudFront and Route 53 (E-075); it passes the roles of the system only to ECS tasks, Lambda and EventBridge Scheduler; the kill switch may delete a database only if it carries the tag of the system | `infra/bootstrap/tests/bootstrap.tftest.hcl::outside_ireland_the_apply_role_reaches_only_the_global_services_it_needs` | Infrastructure | CI (job `infra`) |

## T40 Files in S3

F7, step 7.2, PR 2a (D-194). Every place where the system keeps files can be a local folder or a prefix in S3; S3 is moto's, served from the test process (`tests/s3_support.py`), and the code talks to it with the client it uses in AWS.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T40.1 | Every location (deliveries, training sets, validation reports, cache of the simulator) takes a local folder or an `s3://` address by configuration (`DATA_LOCATION`); unset, they are the folders of today. A file sent to S3 comes back identical in the mirror of another task with an empty disk, and is never fetched twice | `tests/unit/test_files.py::test_every_location_is_a_local_folder_by_default`<br>`tests/unit/test_files.py::test_every_location_moves_to_s3_by_configuration`<br>`tests/unit/test_files.py::test_a_file_sent_to_s3_comes_back_identical_in_another_mirror` | Unit | CI, image |
| T40.2 | A month published to S3 by the clock and ingested from S3 by the worker, each with an empty disk of its own, leaves in `raw` and `clean` exactly the rows a local run leaves; the deliveries and the validation reports are in S3 as they are on the disk | `tests/integration/test_s3.py::test_a_month_published_to_s3_and_ingested_from_s3_loads_the_same_rows` | Integration | CI |
| T40.3 | A training set written to S3 and read back by another task has the same version (the hash of its rows) and the same files as locally, and is marked complete only after its files | `tests/integration/test_s3.py::test_a_training_set_kept_in_s3_has_the_version_it_has_locally` | Integration | CI |
| T40.4 | The world reads its source file from `s3://` and checks its hash before publishing anything, and keeps its prepared snapshot in S3 for the next task; a file with another hash, or a missing one, is refused and nothing is prepared | `tests/unit/test_files.py::test_the_source_is_read_from_s3_after_its_hash_is_checked`<br>`tests/unit/test_files.py::test_a_source_in_s3_with_another_hash_is_refused` | Unit | CI, image |

## T41 Grafana image

F7, step 7.2, PR 2a (D-195). Grafana runs from an image of the project with its provisioning inside, the same image in compose and in AWS.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T41.1 | The image carries the data source, the dashboards, the alert rules and the start script, byte for byte those of `grafana/`, and starts through the script; compose runs that image and mounts nothing of `grafana/`, so the tests of T32 now test the image | `tests/integration/test_image.py::test_the_grafana_image_carries_its_provisioning`<br>`tests/unit/test_compose.py::test_compose_runs_the_grafana_image_of_the_project_and_mounts_nothing_of_grafana` | Integration, unit | CI |
| T41.2 | The Grafana image is built, tested, scanned by Trivy and published by the job `publish` with the other two, with the tag of the commit | `tests/unit/test_workflows.py::test_the_grafana_image_is_built_tested_scanned_and_published_with_the_others` | Unit | CI, image |
| T41.3 | The Grafana image is the official 13.3.2 with only the Postgres data source among its bundled plugins, gone for real: it weighs at most 1,400 MB (D-208); it keeps the configuration of the official image it is built from (its environment, user, folder and port), though built from an empty one; and the image itself says never to install plugins, so started with nothing else set it tries none (in AWS they would come from grafana.com through the NAT) | `tests/integration/test_image.py::test_the_grafana_image_carries_only_the_postgres_plugin_and_stays_small`<br>`tests/integration/test_image.py::test_the_grafana_image_keeps_the_configuration_of_the_official_one`<br>`tests/integration/test_image.py::test_the_grafana_image_never_installs_plugins_when_it_starts` | Integration | CI (job `integration`) |

## T42 The system in AWS, with a simulated provider

F7, step 7.2, PR 2a (D-186 to D-197). What `infra/system` and `infra/data` plan, checked by `terraform test` with a simulated provider in the job `infra` (no AWS, no credential), and what only the files say, checked in Python.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T42.1 | Network (D-187): the tasks in private subnets that give no public address and reach the internet only through the one NAT gateway, which sits in a public subnet with its one address; the database in subnets with no route out; S3 through its free gateway endpoint | `infra/system/tests/system.tftest.hcl::the_tasks_are_private_behind_one_nat_and_the_database_has_no_way_out` | Infrastructure | CI (job `infra`) |
| T42.2 | Access (D-188): the load balancer is internal and accepts only CloudFront's addresses; every distribution sends HTTP to HTTPS and reaches it through the VPC origin; MLflow, Prefect and Grafana ask for the password before any request goes on, the API does not (it has its keys); the function keeps only the hash of the expected header | `infra/system/tests/system.tftest.hcl::only_cloudfront_reaches_the_internal_load_balancer_over_https_and_three_services_ask_a_password` | Infrastructure | CI (job `infra`) |
| T42.3 | Secrets (D-190): RDS makes and keeps the master password; no secret of the session is in the environment of a task, no password or key is a plain variable, every secret is a reference to Parameter Store or Secrets Manager, and those of Parameter Store are SecureString | `infra/system/tests/system.tftest.hcl::the_database_password_is_rds_own_and_no_task_holds_a_secret_in_clear` | Infrastructure | CI (job `infra`) |
| T42.4 | The six services of compose run in ECS on normal Fargate (not Spot), x86, from the images of GHCR tagged with the commit (never `latest`; any other tag is refused), each with its private name `<service>.credit-risk.local`, TTL 10 s (D-192, D-196) | `infra/system/tests/system.tftest.hcl::six_services_on_fargate_x86_from_ghcr_with_the_tag_of_a_commit_and_a_private_name`<br>`infra/system/tests/system.tftest.hcl::an_image_tag_that_is_not_a_commit_is_refused` | Infrastructure | CI (job `infra`) |
| T42.5 | Every role of the system lives under `credit-risk/` with the boundary of the base (D-181); only MLflow, the worker and the clock have a role of their own; the tasks reach only the data bucket: the files of their session, the source and its prepared copy, which none can change; MLflow only the artefacts of its session | `infra/system/tests/system.tftest.hcl::every_role_carries_the_boundary_and_each_task_has_only_its_own_permissions` | Infrastructure | CI (job `infra`) |
| T42.6 | Nothing is public but CloudFront: no task gets a public address and all run in the private subnets, the database is not public and is encrypted, no subnet gives an address by itself, the database answers only the tasks; the data bucket is private, encrypted, HTTPS only and its objects carry no ACL | `infra/system/tests/system.tftest.hcl::nothing_of_the_system_is_public_but_cloudfront`<br>`infra/data/tests/data.tftest.hcl::the_data_bucket_is_private_encrypted_and_https_only` | Infrastructure | CI (job `infra`) |
| T42.7 | The data stack is apart: the system manages no bucket and only reads the data bucket; Terraform refuses to destroy the data bucket and never empties it | `tests/unit/test_infra.py::test_the_system_never_manages_a_bucket_and_the_data_bucket_cannot_be_destroyed`<br>`infra/data/tests/data.tftest.hcl::the_data_bucket_is_never_emptied_by_terraform` | Unit, infrastructure | CI, image, job `infra` |
| T42.8 | The closed list of what costs: only the allowed kinds of resource; exactly one NAT gateway, address, load balancer, database, endpoint, alarm, function and schedule; no autoscaling, no interface endpoint, no Spot; one micro database in one zone with 20 GB that never grow and nothing extra; one copy of each service, at most 4 vCPU and 9 GB in all (outside a build of the photo, whose clock has 4 vCPU and 8 GB by itself, D-205, T46.4); logs kept 7 days; the kill switch the smallest function, with no reserved concurrency (E-097); no Container Insights; the cheapest edges of CloudFront; and the first apply starts no service | `tests/unit/test_infra.py::test_the_system_creates_only_the_allowed_kinds_of_resource_and_one_of_each_costly_one`<br>`infra/system/tests/system.tftest.hcl::what_costs_money_has_a_fixed_size`<br>`infra/system/tests/system.tftest.hcl::while_the_database_is_migrated_no_service_runs` | Unit, infrastructure | CI, image, job `infra` |
| T42.9 | Everything is destroyed without a hand and leaves nothing behind: the database with no deletion protection, no snapshot and no backups kept; the load balancer deletable; Terraform makes the log group of every task (ECS would leave its own) and every task logs there; the private names go even with tasks registered; every resource carries the tags of the system and its session; the files of a session live under `sessions/`, which expire after 2 days while the source and its prepared copy stay | `infra/system/tests/system.tftest.hcl::everything_is_destroyed_without_a_hand_and_leaves_nothing_behind`<br>`tests/unit/test_infra.py::test_every_resource_of_the_system_carries_the_tags_of_its_session`<br>`infra/data/tests/data.tftest.hcl::the_files_of_a_session_expire_by_themselves` | Unit, infrastructure | CI, image, job `infra` |
| T42.10 | The four services behind the load balancer (API, MLflow, Prefect, Grafana) have 300 s from the start of a task before a failed health check counts against it; the others, with no load balancer, have none (E-101) | `infra/system/tests/system.tftest.hcl::the_services_behind_the_load_balancer_have_five_minutes_to_start` | Infrastructure | CI (job `infra`) |
| T42.11 | Compose runs each of the six services in the memory of its task in AWS (the clock in that of a demo): a service that does not fit fails on this machine and in CI first, not in AWS (E-103) | `tests/unit/test_infra.py::test_compose_runs_every_service_in_the_memory_of_its_task_in_aws` | Unit | CI, image |

## T43 Turning the system on and off

F7, step 7.2, PR 2a (D-184, D-197), and PR 2b (E-078, E-081). The workflows `aws-up`, `aws-down`, `aws-ttl` and `aws-data`, read from their YAML, and what they decide, in `ci/aws.py`; the check after a destroy runs against moto's AWS. Since PR 2b the session itself is `aws-session`, which `aws-up` and `aws-golden` call.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T43.1 | `aws-up` is started only by hand and only from main; its hours are 4 by default and a whole number from 1 to 12 (0, 13, `4h`, `1.5` and the like are refused); it refuses to start when `aws-ttl` is not enabled (GitHub disables schedules after 60 days without activity); both checks come before anything is asked of AWS | `tests/unit/test_aws.py::test_aws_up_is_started_by_hand_from_main_for_one_to_twelve_hours`<br>`tests/unit/test_aws.py::test_aws_up_refuses_to_start_when_the_hourly_turn_off_is_disabled` | Unit | CI, image |
| T43.2 | Whether a session has ended, in UTC: before its end no, at and after it yes; without a marker, with one that cannot be read, with an end before its start or more than 12 hours after it: yes, nothing stays on without an owner and an end; the marker written by `aws-up` says when it ends | `tests/unit/test_aws.py::test_a_session_has_ended_at_its_time_or_when_its_end_cannot_be_trusted`<br>`tests/unit/test_aws.py::test_a_session_without_a_readable_end_has_ended`<br>`tests/unit/test_aws.py::test_the_marker_says_when_the_session_ends_in_utc`<br>`tests/unit/test_aws.py::test_the_command_line_answers_ended_or_still_on` | Unit | CI, image |
| T43.3 | `aws-up` writes when the session ends before creating anything; creates everything with no service, migrates, starts the services and waits for them, each with a time limit; the wait passes only when every service runs its task, healthy by its own health check in ECS, and answers through CloudFront as it should (MLflow, Prefect and Grafana closed), three checks in a row 20 s apart, so a task healthy for a moment between two restarts does not pass (E-103), and gives up at its limit; on any failure, and when cancelled or cut by a limit (E-078), it destroys everything, checks that nothing is left and tells the owner | `tests/unit/test_aws.py::test_aws_up_writes_the_end_first_waits_with_a_limit_and_destroys_everything_on_failure`<br>`tests/unit/test_aws.py::test_the_wait_gives_up_at_its_limit_and_passes_only_on_a_healthy_system` | Unit | CI, image |
| T43.4 | `aws-ttl` runs every hour, destroys the stack of the system once the session has ended and never the data; after the destroy it checks that nothing is left, by the tags of the system and by the kinds that cost (NAT, address, database and its backups, load balancer, cluster, logs, secrets, private names, CloudFront), by its tags only in Stockholm and in us-east-1 only CloudFront, through its own API (E-088); what the search by tags still lists after a delete is asked to its own service and dropped only when that service says it is gone, and a kind it cannot ask stays (E-098); a task of ECS that stopped, or that ECS no longer knows, is gone, one that runs stays (E-102); any failure, and a cancel, opens or updates an issue assigned to the owner | `tests/unit/test_aws.py::test_the_hourly_turn_off_destroys_only_the_system_once_ended_checks_and_tells`<br>`tests/unit/test_aws.py::test_after_a_clean_destroy_the_check_finds_nothing`<br>`tests/unit/test_aws.py::test_the_check_finds_what_a_destroy_left_by_its_tags_and_by_its_kind`<br>`tests/unit/test_aws.py::test_what_the_search_by_tags_still_lists_after_a_delete_is_asked_to_its_service`<br>`tests/unit/test_aws.py::test_the_check_asks_us_east_1_only_for_cloudfront` | Unit | CI, image |
| T43.5 | `aws-down` is started by hand from main, destroys only the system, checks that nothing is left and tells the owner if anything failed or it was cancelled | `tests/unit/test_aws.py::test_aws_down_is_by_hand_from_main_destroys_only_the_system_and_checks` | Unit | CI, image |
| T43.6 | The five workflows of the system take turns (one group, none cancelled halfway), each job that runs Terraform has a time limit (those of `aws-session` are T46.7's), and each clears a lock of the state left by a cut job before using Terraform | `tests/unit/test_aws.py::test_the_workflows_of_the_system_take_turns_have_limits_and_clear_a_stale_lock` | Unit | CI, image |
| T43.7 | `aws-data` is started by hand from main; it uploads the source only if it is not in the bucket, after checking its hash, and keeps its prepared copy in the bucket | `tests/unit/test_aws.py::test_aws_data_uploads_the_source_once_after_checking_its_hash` | Unit | CI, image |
| T43.8 | Before every destroy, the one-off tasks still running are stopped and waited for, more than a page of them too, and never the tasks of a service (stopped, it would start them again and pull their image through the NAT); nothing happens without tasks or without a cluster; a task that does not stop is an error, and stopping never blocks the destroy, which runs anyway; every workflow destroys through that recipe; a one-off task past its limit is stopped and fails its step, one that ends well passes and nothing is stopped (E-081) | `tests/unit/test_aws.py::test_before_every_destroy_the_one_off_tasks_are_stopped_and_never_the_services`<br>`tests/unit/test_aws.py::test_a_one_off_task_past_its_limit_is_stopped_and_fails_the_step` | Unit | CI, image |
| T43.9 | Every workflow that runs `make data` installs, in an earlier step of the same job, a dependency group that holds the command line of Kaggle (`uv sync --group <group>` or `--all-groups`, or `make install`); the groups are read from `pyproject.toml`, and `aws-data` is among the workflows checked | `tests/unit/test_aws.py::test_every_workflow_that_runs_make_data_installs_the_command_line_of_kaggle` | Unit | CI, image |
| T43.10 | The destroy of the system finds nothing to do only when Terraform says there is no state file (a system never applied); an empty state does nothing too, a state with resources is destroyed, and any other failure to read the state (access denied, network, lock) stops the recipe with its message, so a system that is on is never taken for off. Runs the text of the recipe with Terraform replaced (E-096) | `tests/unit/test_aws.py::test_the_destroy_finds_nothing_to_do_only_without_a_state_file` | Unit | CI, image |
| T43.11 | The token of GitHub that every step of the system trades for its role is renewed while the step runs: the first one is written before anything talks to AWS and a refused one fails the step; a process in the background replaces it whole, by a rename, every few minutes, and goes on after the command that started it; a new step stops the renewal of the last; Terraform sees the folder of the token, not the file, since a file mounted in Docker keeps its first copy (E-100) | `tests/unit/test_aws.py::test_the_token_of_github_is_renewed_in_place_while_the_step_runs` | Unit | CI, image |
| T43.12 | When a session fails or is cancelled, a step before the destroy writes what ECS and the logs say: each service with its tasks, deployments and newest events; every stopped task (more than a page of them too) with its reason and the exit code of its container; the last lines of the logs of the two newest tasks of the services in trouble, of each one-off task that stopped, and always of the clock and the worker, where the flows run (E-103); a healthy service in no trouble is not read. A call that fails is written down and the rest goes on; the step may fail without stopping the destroy, and it fits in the time of the job (E-101) | `tests/unit/test_aws.py::test_a_failure_writes_what_ecs_and_the_logs_say_before_the_destroy` | Unit | CI, image |
| T43.13 | After the replay, whether it ended, failed or was cut, and before the destroy, a step writes from the logs of the clock when each task and flow finished, oldest first and across pages, with the seconds since the one before; only those lines are asked for. A call that fails is written down; the step never stops the run and takes at most a minute (E-105) | `tests/unit/test_aws.py::test_after_the_replay_the_times_of_its_tasks_are_written_from_the_logs` | Unit | CI, image |
| T43.14 | Every variable of Terraform that a workflow of the system sets is a variable of the system and is passed into the container that runs Terraform; every variable of the system with no default is passed too, and nothing else (E-106) | `tests/unit/test_aws.py::test_every_variable_the_workflows_set_reaches_the_container_of_terraform` | Unit | CI, image |
| T43.15 | Right after each of its two applies, a session compares the variables as Terraform received them (output `asked`, one for each variable the session sets but whether its services run) with what the workflow set, and stops when one differs, saying which and both values; a variable the workflow did not set is not compared (E-106) | `tests/unit/test_aws.py::test_a_session_stops_when_terraform_did_not_build_what_it_asked_for` | Unit | CI, image |

## T46 The photo of the system

F7, step 7.2, PR 2b (D-199 to D-206). The golden state: saved by each yearly chunk of a build, restored by each session that starts from it. S3 is moto's; the databases are a fake in the unit tests and Postgres in the integration tests, where the code runs in the train image as in AWS.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T46.1 | A system that lived two months, photographed and restored into another Postgres server and another session, has every row of every table, every model and every file it had, byte for byte | `tests/integration/test_golden.py::test_restoring_the_photo_gives_back_every_row_every_model_and_every_file` | Integration | CI (job `integration`) |
| T46.2 | The restored system lives the next month exactly as the original lives it (the same rows, its thresholds and its row of the business value included); the original month has its three thresholds and bought exactly what passed the threshold, in id order up to K; Grafana reads it with its new login, with its limit of 30 s, and can neither write nor read outside what it was granted (E-080) | `tests/integration/test_golden.py::test_the_restored_system_lives_the_next_month_exactly_as_the_original`<br>`tests/integration/test_golden.py::test_grafana_reads_the_restored_system_with_its_new_login_and_only_reads` | Integration | CI (job `integration`) |
| T46.3 | A photo is whole only once its manifest, written last, is there and every file and dump it lists is there with its size; a save cut halfway leaves no photo; a manifest that cannot be read or is of another version makes it not whole; a restore refuses a photo that is not whole, a dump whose hash differs, a photo of other databases, a database that is not empty or a session that has files, before writing anything; on a real Postgres, what the photo asks of it answers right (a database missing or without tables is empty, creating one twice is harmless, its size, the reader of Grafana with its limits, the month of the clock, the password given to the tools by the environment) | `tests/unit/test_golden.py::test_a_photo_is_whole_only_once_its_manifest_is_written_last`<br>`tests/unit/test_golden.py::test_a_photo_that_lacks_a_file_of_its_manifest_is_not_whole`<br>`tests/unit/test_golden.py::test_restore_refuses_a_dump_that_is_not_the_one_saved_before_touching_anything`<br>`tests/unit/test_golden.py::test_restore_never_writes_over_a_database_or_a_session_that_holds_something`<br>`tests/integration/test_golden.py::test_what_the_photo_asks_of_postgres_answers_on_a_real_server` | Unit, integration | CI, image, job `integration` |
| T46.4 | A restore copies the files of the photo into the session's own folder, by S3 itself, and only reads the photo; a photo is saved and restored only in the folder of a session; in Terraform, only the task that restores a photo reads it and only the task that saves one writes it, no service reaches `golden/`, the photo a chunk starts from is never written, the save task knows the storage of the database and the commit, the replay waits within its limit (E-079), the clock of a build has 4 vCPU and 8 GB (D-205), and a version or a month that is not one is refused | `tests/unit/test_golden.py::test_restore_copies_the_photo_into_the_sessions_own_folder_and_only_reads_the_photo`<br>`tests/unit/test_golden.py::test_a_photo_is_restored_only_into_the_folder_of_a_session`<br>`infra/system/tests/system.tftest.hcl::a_session_from_a_photo_restores_it_with_a_role_that_only_reads_it`<br>`infra/system/tests/system.tftest.hcl::a_chunk_of_a_build_saves_its_photo_with_a_role_that_writes_only_it`<br>`infra/system/tests/system.tftest.hcl::a_version_that_is_not_v_and_a_run_id_is_refused`<br>`infra/system/tests/system.tftest.hcl::a_replay_without_a_limit_is_refused` | Unit, infrastructure | CI, image, job `infra` |
| T46.5 | The train image carries `pg_dump` and `pg_restore` of the major version of the database, the same in compose, in the image and in RDS; they run with exactly the options the photo needs (`pg_dump --format=custom --no-owner`, `pg_restore --no-owner --exit-on-error` into the database named), a failure of either fails the step, the password goes only through the environment and never in the arguments, and without the tools the error says so | `tests/integration/test_golden.py::test_the_train_image_carries_pg_dump_and_pg_restore_of_the_databases_major_version`<br>`tests/unit/test_golden.py::test_pg_dump_and_pg_restore_run_with_their_exact_options_and_the_password_in_the_env` | Integration, unit | CI (job `integration`), CI, image |
| T46.6 | `aws-up` starts from the current photo by default, or from T0; a missing or incomplete photo is refused before the end of the session is written; the photo is restored after the first apply and before the migrations, which go on top; the summary says which photo, of which month, made when and with which commit; each attempt of a run has its own session | `tests/unit/test_aws_golden.py::test_aws_up_starts_from_the_current_photo_by_default_or_from_t0` | Unit | CI, image |
| T46.7 | `aws-golden` builds in five chained years, each from the photo of the one before (the first from T0), each saving its own version (D-206), and promotes only after the last; the session workflow holds no group of its own; every step has a limit, and all of them, the destroy included, fit in the job for a chunk and for a demo; each command gives up before its step is cut; a chunk asks for as many hours as its job may last and at most one more | `tests/unit/test_aws_golden.py::test_the_photo_is_built_in_five_chained_years_and_promoted_only_after_the_last`<br>`tests/unit/test_aws_golden.py::test_every_chunk_fits_in_its_job_with_its_destroy_and_outlives_it_in_aws` | Unit | CI, image |
| T46.8 | A pointer that cannot be read is an error; the pointer moves only to a whole photo of 2018-10, never to a chunk before the last nor to a name that is not a version; pruning keeps the current photo and the newest other of 2018-10 and deletes everything of the rest (the chunks of a build, the remains of a failed one), never without a current photo, and a second prune changes nothing | `tests/unit/test_golden.py::test_the_pointer_moves_only_to_a_whole_photo_of_the_last_month`<br>`tests/unit/test_golden.py::test_pruning_keeps_the_current_photo_and_the_one_before_and_deletes_all_of_the_rest` | Unit | CI, image |
| T46.9 | A build is asked for with the word `build`, checked before anything is asked of AWS, and is refused for the commit of the current photo (short or long) unless forced; a pointer that cannot be read stops the build; the command line the workflow runs answers the same | `tests/unit/test_aws_golden.py::test_a_build_is_asked_for_with_a_word_and_never_twice_for_the_same_commit` | Unit | CI, image |
| T46.10 | A build stops once the databases fill more than 70 % of their storage; the photo is saved first, so the year is not lost | `tests/unit/test_golden.py::test_a_build_stops_once_the_databases_fill_more_than_70_percent_of_their_storage` | Unit | CI, image |
| T46.11 | Before anything is created, a session reads the quota of vCPU of Fargate on demand of the account (or AWS's default when never changed) and refuses if a build needs more than it allows (8) or a demo (5); in Terraform, what each kind of session runs at once (its services and its biggest one-off task) fits in that | `tests/unit/test_aws_golden.py::test_a_session_the_account_could_not_run_on_fargate_is_refused_before_anything`<br>`infra/system/tests/system.tftest.hcl::a_demo_runs_at_most_5_vcpu_at_once`<br>`infra/system/tests/system.tftest.hcl::a_chunk_of_a_build_runs_at_most_8_vcpu_at_once` | Unit, infrastructure | CI, image, job `infra` |

## T45 The kill switch

F7, step 7.2, PR 2a (D-197). If GitHub does not turn the system off, AWS does.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T45.1 | The schedule calls the function exactly when the session ends (E-099), and the alarm above 10 GB through the NAT in an hour; both call the same function; it may stop or delete only what carries the tag of the system and has no permission on S3, IAM or the budget; the boundary of the base allows every action the roles of the system use (a missing one would fail only in AWS); an end that is not a UTC time is refused | `infra/system/tests/system.tftest.hcl::the_kill_switch_runs_at_the_end_or_on_heavy_traffic_and_stops_only_the_system`<br>`infra/system/tests/system.tftest.hcl::an_end_that_is_not_a_utc_time_is_refused`<br>`tests/unit/test_infra.py::test_the_boundary_of_the_base_allows_every_action_the_roles_of_the_system_use` | Unit, infrastructure | CI, image, job `infra` |
| T45.2 | The function, against moto's AWS: the services of the system go to zero, its database, load balancer and NAT are deleted and its address released once free, and what is not the system's is left alone; a second run finds nothing to do; a resource already gone does not stop the rest, a step that fails is reported while the others still run, and Lambda is told to run it again | `tests/unit/test_killswitch.py::test_the_kill_switch_stops_what_costs_in_the_system_and_nothing_else`<br>`tests/unit/test_killswitch.py::test_the_kill_switch_releases_the_address_once_its_nat_is_gone`<br>`tests/unit/test_killswitch.py::test_a_second_run_finds_nothing_to_do_and_does_not_fail`<br>`tests/unit/test_killswitch.py::test_a_resource_already_gone_does_not_stop_the_rest` | Unit | CI, image |
| T45.4 | The system reads the boundary of the base by its ARN, the path and name the base gives it, never by name: by name the provider lists every policy (`iam:ListPolicies`), which the apply role may not do (E-095) | `tests/unit/test_infra.py::test_the_system_reads_the_boundary_of_the_base_by_its_arn_never_by_name` | Unit, infrastructure | CI, image |

### Approved, run in AWS once the account exists

These are approved (2026-12-01) and run by hand or by workflow against the real account, outside the CI of each pull request. They get their rows, and their code, when they first run.

- **T44.1** From nothing, `aws-up` leaves the system healthy: through CloudFront and HTTPS, `/health` answers 200 and MLflow, Prefect and Grafana ask for the password (401 without it).
- **T44.2** After living up to T0 in AWS there are champions, and a prediction through CloudFront with the key of the API is answered and kept.
- **T44.3** `aws-down` leaves nothing of the session that costs, by its tags and by the kinds that cost, and the data bucket is still there.
- **T44.4** A session turned on for 1 hour is destroyed by `aws-ttl` by itself after that hour.
- **T44.5** A start that fails on purpose (an image that does not exist) destroys itself and leaves nothing.
- **T45.3** With `aws-ttl` disabled on purpose, a session of 1 hour has nothing that costs at most 15 minutes after its end (E-099); then `aws-ttl` is enabled again.
- **T47.1** `aws-golden` builds the photo up to 2018-10 and moves the pointer; the time of each chunk is written down.
- **T47.2** `aws-up` with `golden` leaves the system healthy at 2018-10, with the champions and the alerts of the photo; the time of the restore is measured (above 30 minutes, D-200 is discussed again).
- **T47.3** Advancing 2018-11 live works, and its time is measured; the aim is 5 to 10 minutes (with the clock of a demo, 1 vCPU, D-205).

## T48 Tables built from rows

F7, step 7.2, from the second build of the photo ([E-107](errors.md#e-107)). Built from rows, Polars takes the type of each column from the first 100; when they are all null it settles on `Null` and the first real value fails. Rows come from the database, where long runs of nulls are normal.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T48.1 | Every table of `src` built from rows (`pl.DataFrame(..., orient="row")`) declares the type of each column (a dict, never a list of names), read from the code itself so it holds for code written later; the rule is not empty (at least the three tables of today) and it catches a table whose types Polars would guess | `tests/unit/test_frames.py::test_every_table_built_from_rows_declares_the_type_of_each_column`, `tests/unit/test_frames.py::test_the_rule_catches_a_table_whose_types_polars_would_guess` | Unit | CI, image |

## T60 Cash flows and annual return

F7b, pull request 1 of the business value (D-301; cash flows of each note reconstructed from its totals and the date of its last payment). Unit tests on made-up loans, in `credit_risk.value`.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T60.1 | A loan paid on schedule, by hand: 36 equal instalments that add up to what it received; the monthly rate of return is exactly the interest rate over 12 | `tests/unit/test_value.py::test_a_loan_paid_on_schedule_returns_its_rate` | Unit | CI, image |
| T60.2 | A prepaid loan: instalments up to `last_pymnt_d`, the rest in that month; they add up to what it received; paying off exactly what was owed earns the loan's rate | `tests/unit/test_value.py::test_a_prepaid_loan` | Unit | CI, image |
| T60.3 | A defaulted loan with recoveries and collection fee: instalments up to the last payment, recoveries less the fee in `last_pymnt_d` + 5; the totals add up; the rate of return by hand | `tests/unit/test_value.py::test_a_defaulted_loan_with_recoveries` | Unit | CI, image |
| T60.4 | A loan that never paid: recoveries in the month of issue + 5 (the rule of the data audit); with no recoveries, a return of -100% without error | `tests/unit/test_value.py::test_a_loan_that_never_paid` | Unit | CI, image |
| T60.5 | A portfolio: the flows of several notes are added by month; money left idle by a shortfall of K goes out in its month and comes back unchanged at the end, so it earns zero (D-302) | `tests/unit/test_value.py::test_a_portfolio_adds_notes_by_month_and_idle_money_earns_zero` | Unit | CI, image |
| T60.6 | Dollars by hand: 100,000 x annual return, and the headline = 100,000 x (annual return of the model - annual return of the grade) | `tests/unit/test_value.py::test_dollars_on_the_reference_portfolio` | Unit | CI, image |
| T60.7 | Consistency with F3: on made-up loans, the reconstructed flows of every note add up to what `business.received` computes, so the total return of F3 is unchanged | `tests/unit/test_value.py::test_the_reconstructed_flows_add_up_to_what_f3_received` | Unit | CI, image |
| T60.8 | A loan paid off in its month of issue, by hand (5,500 $ lent, 5,528.39 $ back, as in the real file): minus 25 $ in that month and what it paid in the next; a finite annual return; charged off after that payment, recoveries 5 months later; a last payment before the month of issue is refused ([E-109](errors.md#e-109)) | `tests/unit/test_value.py::test_a_loan_paid_off_in_its_month_of_issue` | Unit | CI, image |
| T60.9 | Every resolved loan of the real file (over 1.3 million, cleaned as the system cleans them) gets its cash flows and a finite annual return ([E-109](errors.md#e-109)) | `tests/data/test_value_data.py::test_every_resolved_loan_of_the_real_file_gets_flows_and_a_finite_return` | Data | Local |

## T61 The four investors and the cap

F7b, pull request 1 of the business value (D-300, D-302, D-304, D-310). Unit tests on made-up loans, in `credit_risk.value`.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T61.1 | The threshold of a month, by hand: the score of the K-th (this month's K) eligible loan of the month before; with fewer than K, everything passes | `tests/unit/test_value.py::test_the_threshold_comes_from_the_month_before` | Unit | CI, image |
| T61.2 | Buying: loans at or above the threshold in id order up to K, never more; changing the scores or outcomes of later months changes no purchase of the month (no look ahead) | `tests/unit/test_value.py::test_buying_in_listing_order_up_to_k_and_never_looking_ahead` | Unit | CI, image |
| T61.3 | The random investor: the same seed buys the same, another seed something else; where the PD is informative, its default rate is within tolerance of the whole population's | `tests/unit/test_value.py::test_the_random_investor` | Unit | CI, image |
| T61.4 | The oracle takes the K loans of the month with the highest realised return; on made-up loans it earns at least as much as any other investor every month | `tests/unit/test_value.py::test_the_oracle_is_a_ceiling` | Unit | CI, image |
| T61.5 | Same rules: grade and model go through the same functions of buying, only their scores differ; the four investors buy only from one set of eligible loans (covered, D-070) | `tests/unit/test_value.py::test_grade_and_model_play_by_the_same_rules` | Unit | CI, image |
| T61.6 | Shortfall of K (D-310) by hand: computed from counts only (the function takes no outcomes); flags a mean shortfall above 5% and a gap of money invested between model and grade above 2%; the fallback aims at 1.1 x K and still stops at K | `tests/unit/test_value.py::test_the_shortfall_of_k_uses_counts_only` | Unit | CI, image |
| T61.7 | The ladder on made-up loans where the PD is informative: oracle above model, model above random; the share of the ceiling captured, (model - random) / (oracle - random), by hand | `tests/unit/test_value.py::test_the_ladder_on_made_up_loans` | Unit | CI, image |

## T62 Uncertainty and the criterion to win

F7b, pull request 1 of the business value (D-306). Unit tests on made-up loans, in `credit_risk.value`.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T62.1 | The bootstrap draws loans only within each month (each resample keeps the count of every month); seeded, two runs give the same; 1,000 resamples | `tests/unit/test_value.py::test_the_bootstrap_resamples_within_each_month` | Unit | CI, image |
| T62.2 | In every resample the purchases are made again with the thresholds and K fixed (not computed again from the resample) | `tests/unit/test_value.py::test_thresholds_and_k_stay_fixed_in_every_resample` | Unit | CI, image |
| T62.3 | When model and grade score alike, the interval of the annual difference contains zero; when the model is clearly better, it is above zero | `tests/unit/test_value.py::test_the_interval_of_the_difference` | Unit | CI, image |
| T62.4 | Months won by hand: a month counts when the annual return of the model's purchases beats the grade's; a tie does not count | `tests/unit/test_value.py::test_months_won_by_hand` | Unit | CI, image |
| T62.5 | The verdict by hand: interval above zero and 5 of 9 months is "wins"; interval above zero with 4 months, an interval touching zero with 9 months, and neither, are "no evidence of improvement" | `tests/unit/test_value.py::test_the_verdict_by_hand` | Unit | CI, image |
| T62.6 | Only the model against the grade has a verdict; random, oracle, the caps of 5% and 20% and the ranking by PD give numbers without one | `tests/unit/test_value.py::test_only_model_against_grade_has_a_verdict` | Unit | CI, image |

## T63 The new buy rule

F7b, pull request 2 (D-303, D-309, D-313). Unit tests by hand and on the made-up training set; the rule in the monthly flow is T19.1.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T63.1 | `a` and `c` by hand: ratio of sums of the interest collected over the interest scheduled, of the closed loans that paid and that defaulted, by term and grade, F and G in one cell; an open loan is left out; a grade the table never saw takes the value of its whole term | `tests/unit/test_rule.py::test_a_and_c_are_ratios_of_sums_by_term_and_grade_with_f_and_g_together` | Unit | CI, image |
| T63.2 | The rule reads only the loans of its training set: outcomes of other loans, extreme on purpose, change nothing | `tests/unit/test_rule.py::test_the_rule_reads_only_the_loans_of_its_training_set` | Unit | CI, image |
| T63.3 | With `a` = 1 and `c` = 0 (or an empty table) the corrected expected return is that of D-084; the two formulas by hand (0.12 and 0.108) | `tests/unit/test_rule.py::test_with_a_one_and_c_zero_the_score_is_that_of_d084` | Unit | CI, image |
| T63.4 | The grade baseline inside the rule depends only on the grade: one PD and one LGD per grade, and a worse grade has a higher PD | `tests/unit/test_rule.py::test_the_grade_baseline_depends_only_on_the_grade` | Unit | CI, image |
| T63.5 | The investor by grade is scored with the same table and the same function as the model, only its PD and LGD differ; checked by hand | `tests/unit/test_rule.py::test_the_grade_investor_is_scored_by_the_same_table_and_function` | Unit | CI, image |
| T63.6 | Every cell is logged with its number of loans and its 95% bootstrap interval (`a.36.B`, `c.36.FG`, `a.36.all`...) | `tests/unit/test_rule.py::test_every_cell_is_logged_with_its_loans_and_95_percent_interval` | Unit | CI, image |

## T64 The threshold of each month

F7b, pull request 2 (D-304, D-312). The API with the threshold of the listing month is T18.1 and T18.10; the investor buying with it is T21.1.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T64.1 | The threshold of the next month, for the model, the grade and the random investor: the score of the K-th eligible loan of this month (K = 10% of every loan listed, rounded down); the three share the eligible set; with fewer eligible loans than K everything passes, with K of 0 nothing | `tests/unit/test_thresholds.py::test_the_threshold_of_a_month_is_the_k_th_score_of_the_eligible_month_before` | Unit | CI, image |
| T64.2 | The same month again changes nothing; a new pair of champions and its rule get rows of their own and the old rows stay as they were | `tests/integration/test_clock.py::test_a_new_pair_gets_thresholds_of_its_own_and_the_old_ones_stay` | Integration | CI |
| T64.3 | The thresholds never read an outcome: no outcome table or column in the module, and the listings alone are enough | `tests/unit/test_thresholds.py::test_the_thresholds_never_read_an_outcome` | Unit | CI, image |
| T64.6 | In the clock story (API in its own process, several months): the first month after T0 has its threshold, every month has the three thresholds of the pair that served it, equal to what the listings of the month before give, and every covered answer of the month carries the threshold of the model | `tests/integration/test_clock.py::test_every_month_after_t0_is_held_against_the_threshold_of_the_month_before` | Integration | CI |

## T65 The business value inside the system

F7b, pull request 2 (D-311, D-314).

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T65.1 | `grafana_reader` reads `monitoring.business` and `monitoring.business_scores`, and not `serving.thresholds` | `tests/integration/test_grafana.py::test_the_reader_reads_the_business_tables` | Integration | CI |
| T65.2 | Every month of the story: K and the notes of the model (its purchases), of the grade and of the random investor (with their own thresholds, by `value.fill`), 25 dollars a note, the shortfall; recording the month again changes nothing | `tests/integration/test_clock.py::test_each_month_records_k_and_the_notes_of_every_investor` | Integration | CI |
| T65.3 | A cohort is measured only once it has matured (36 + 5 months), then the four investors get an annual return, the oracle buys K of the loans whose outcome is known, and it is measured once | `tests/integration/test_clock.py::test_a_matured_cohort_gets_the_returns_of_the_four_with_what_was_known_then` | Integration | CI |
| T65.4 | Only outcomes delivered by the date asked are used (checked in the same test as T65.3) | `tests/integration/test_clock.py::test_a_matured_cohort_gets_the_returns_of_the_four_with_what_was_known_then` | Integration | CI |
| T65.5 | The dashboard "Business" reads only `monitoring.business`, shows returns only of matured cohorts, and every dashboard links to it; its queries run as the reader in T32.2 and it is provisioned in T32.1 | `tests/unit/test_business_dashboard.py::test_the_business_dashboard_reads_only_the_business_table_and_is_linked` | Unit | CI, image |
| T65.6 | The loans of a cohort keep the type Postgres gives each column, whatever the rows: 150 loans without an outcome and then one with it (the shape that failed in AWS), a cohort where none has an outcome yet, an empty cohort; the values are those of the database, and `mature` goes through a cohort not yet matured. Written into a migrated Postgres and read through the real SQL ([E-107](errors.md#e-107)) | `tests/integration/test_business_types.py::test_the_loans_of_a_cohort_keep_the_types_of_postgres_whatever_the_outcomes` | Integration | CI |

## T66 The single measurement

F7b, pull request 2 (D-305, D-306, D-310, D-311). `make business-value`, in `credit_risk.simulator.business_value` (it reads the final file, so it lives with the simulator, T1.11).

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T66.1 | The shortfall check comes first: when it fails, the result says so and no outcome is read, no return computed | `tests/integration/test_clock.py::test_a_failed_shortfall_check_stops_before_any_return` | Integration | CI |
| T66.2 | The model investor is what the system bought (its purchases), 36 month loans only; the thresholds of the system give those loans back (checked inside the measurement) | `tests/integration/test_clock.py::test_the_measurement_on_a_made_up_system_is_what_the_value_functions_give` | Integration | CI |
| T66.4 | The result is written once and never overwritten; JSON without NaN | `tests/unit/test_business_value.py::test_the_result_is_written_once_and_never_overwritten` | Unit | CI, image |
| T66.5 | The README block of the business value is exactly what `result.json` gives: "pending" while there is none, then its verdict, headline, interval, dollars, months won and the four investors | `tests/unit/test_business_value.py::test_the_readme_says_pending_until_the_result_exists_then_its_numbers` | Unit | CI, image |
| T66.6 | On the made-up system the story leaves: a fixed schema (T66.3), and the annual return of the model equals the value functions applied directly to its notes and its idle money | `tests/integration/test_clock.py::test_the_measurement_on_a_made_up_system_is_what_the_value_functions_give` | Integration | CI |
| T66.7 | The decisions of the measurement keep the type Postgres gives each column in an empty month, a month with nothing bought and a month with a loan bought; the values are those of the database ([E-107](errors.md#e-107)) | `tests/integration/test_business_types.py::test_the_decisions_keep_the_types_of_postgres_whatever_the_months` | Integration | CI |

## T67 The workflow of the single measurement

F7b, pull request 3 (D-315). The workflow `business-value` restores the system's database of the photo of 2018-10 on a runner of GitHub, with the read-only role, and runs `make business-value` there once. Read from its YAML, as T46.7 and T46.9; the download against moto's S3.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T67.1 | By hand, from main only, asked for with the word `measure`; refused before anything is asked of AWS when `result.json` is in the repository or a run of the workflow already ended well (counted strictly); the command line the workflow runs answers the same | `tests/unit/test_business_value_workflow.py::test_the_measurement_is_asked_for_with_a_word_and_runs_only_once` | Unit | CI, image |
| T67.2 | Only the read-only role, for every step (`ci/aws-token.sh` takes the role named and the apply role when none is; no other workflow names one); nothing that creates, writes or deletes in AWS, only four commands run (the fingerprint since D-316); the group of the system, never cancelled; every step has a limit and they fit in the job | `tests/unit/test_business_value_workflow.py::test_the_measurement_only_reads_aws_and_fits_in_its_limit` | Unit | CI, image |
| T67.3 | Only the system's database of the current photo is downloaded (neither MLflow's nor Prefect's, nor a file), from a whole photo of 2018-10, with the hash of its manifest (a dump that differs is refused and not kept); the photo must come from the merge of the new rule or a later commit, checked before the restore and by the measurement itself; the Postgres is that of compose, listening only on the runner, and restores with its own tools and the options of the photo | `tests/unit/test_golden.py::test_the_measurement_downloads_only_the_systems_database_of_a_whole_photo_of_2018_10`<br>`tests/unit/test_business_value_workflow.py::test_the_measurement_restores_only_a_photo_built_with_the_new_rule` | Unit | CI, image |
| T67.4 | Only `result.json`, the fingerprint of the photo, its comparison and their logs leave the runner, also when it fails (the fingerprint since D-316); the dump is elsewhere and deleted once restored; the measurement fails the step when it fails, and its MLflow is thrown away with the runner; the summary shows what it found, the shortfall of K included when it fails | `tests/unit/test_business_value_workflow.py::test_only_the_result_and_its_log_leave_the_runner` | Unit | CI, image |

## T68 The fingerprint of the decisions

F7b, pull request 4 (D-316). Before measuring, the workflow `business-value` compares the fingerprint of the photo's decisions, month by month, with that of the local rehearsal; it measures only when they are equal, and otherwise opens an issue for the owner.

| ID | What it checks | Functions | Kind | Runs in |
|---|---|---|---|---|
| T68.1 | The query is that of the rehearsal, byte for byte; it reads only the five tables of the decisions, never a return, an outcome or the row of the oracle; the rehearsal's fingerprint has one record a month, 2014-02 to 2018-10, with exactly the parts of the module | `tests/unit/test_fingerprint.py::test_the_fingerprint_reads_only_decisions_with_the_query_of_the_rehearsal` | Unit | CI, image |
| T68.2 | On a real Postgres with a made-up system of two months: one record a month with its five hashes and its counts, the same when taken again; a return or the oracle changed changes nothing; a single purchase changed changes only the purchases of its month | `tests/integration/test_fingerprint.py::test_the_fingerprint_of_a_made_up_system_changes_only_where_a_decision_changed` | Integration | CI (job `integration`) |
| T68.3 | The comparison says "identical", or names the first month that differs and its parts; a month on one side only differs in every part; both files are kept, and the exit is 0 when identical, 1 when not, with the line logged | `tests/unit/test_fingerprint.py::test_the_comparison_names_the_first_month_and_the_parts_that_differ` | Unit | CI, image |
| T68.4 | In `business-value`, the fingerprint runs after the restore and before the measurement, which does not run when it differs; an issue for the owner is opened only then; the job may open issues; the summary shows the fingerprint, also when it failed | `tests/unit/test_business_value_workflow.py::test_the_fingerprint_is_compared_before_measuring_and_an_alert_tells_when_it_differs` | Unit | CI, image |

## Change history

| Date | Test | Change | Why |
|---|---|---|---|
| 2026-11-22 | B1, B2 | Written (step 1.1) | Approved by Juan |
| 2026-11-22 | B3 to B5 | Written (step 1.2); B5 budget 300 MB | Approved by Juan |
| 2026-11-23 | T1.1 to T1.12, T2.1 to T2.11, T3.1 to T3.13 | Written (step 2.1) | Approved by Juan |
| 2026-11-23 | B5 | Image budget raised from 300 MB to 500 MB | polars adds 170 MB and the API needs it ([D-052](decisions.md#d-052)) |
| 2026-11-23 | T4.1 to T4.16 | Written (step 2.2) | Approved by Juan |
| 2026-11-23 | T3.2 to T3.12 | Fixtures start from rows that pass validation (`tests/valid_rows.py`); `build_clean` builds a month; T3.9's outcome now has a late fee that matches its payments; T3.10 deletes the validation rows of the month first. What each test checks is unchanged | Validation runs inside every load and the month is the unit ([D-055](decisions.md#d-055)) |
| 2026-11-23 | B6 | Written; markers `# B1` to `# B5`, `# T1.12`, `# T2.11` and `# T4.16` added to the code | Approved by Juan: tests documented like decisions and errors, kept in step mechanically |
| 2026-11-23 | T3.14, T3.15 | Numbered: two functions written in step 2.1 without being presented as tests (the autocommit guard and the `COPY` measurement of D-047) | Found while writing this catalogue; approved by Juan |
| 2026-11-23 | B6 | Also fails if a test function in `tests/` is in no row | Approved by Juan with T3.14 and T3.15: no test enters without being catalogued |
| 2026-11-23 | T5.1 to T5.14 | Written (step 2.3) | Approved by Juan |
| 2026-11-23 | T5.13 | Expected counts changed from the audit's (12,078; train 7,745; validation 4,333 with 432 defaults) to those known at T0, plus a reconciliation with the audit | The audit used outcomes resolved after T0 ([E-022](errors.md#e-022)); approved by Juan |
| 2026-11-23 | T6.1 to T6.8 | Written (step 2.4) | Approved by Juan |
| 2026-11-23 | T3.13, T3.15, T4.15 | The full real load moved to `tests/data/conftest.py`, done once per session and shared with T6.8. What each test checks is unchanged | Loading the 142 months takes about 6 minutes; doing it twice is waste |
| 2026-11-24 | T5.4, T5.5, T5.12, T5.13, T5.15 | T5.13 also checks that T0 holds 36-month loans only and counts the loans with `lgd`; T5.4 checks the validation window per term; T5.5 expects the `lgd` column; T5.12 mirrors both rules in polars; T5.15 written | Approved by Juan ([D-069](decisions.md#d-069), [D-088](decisions.md#d-088)) |
| 2026-11-24 | T5.1 | One training loan added to its data. What it checks is unchanged | Under D-069 its two loans are both validation, and a set with no training loan is refused |
| 2026-11-24 | B5 | Runs on both images, `serve` (budget 800 MB) and `train` (1.5 GB); the size is the sum of the layers instead of `docker image inspect` | Two images ([D-078](decisions.md#d-078)); the inspected size depends on the Docker image store ([E-028](errors.md#e-028)). Approved by Juan |
| 2026-11-24 | T7.1 to T7.5, T8.1 to T8.4, T9.1 to T9.4, T10.1 to T10.6, T11.1 to T11.5, T12.1 to T12.6, B7, B8 | Written (F3, second pull request) | Approved by Juan |
| 2026-11-24 | T9.3 | Case added: clearly worse in a segment but within the margin passes | The margins of [D-093](decisions.md#d-093); approved by Juan |
| 2026-11-24 | T5.13, T5.14 | The load up to T0 moved from `tests/data/test_snapshot_data.py` to `tests/data/conftest.py`, shared with T10.6 and T12.6. What each test checks is unchanged | The load takes minutes; doing it twice is waste |
| 2026-11-24 | T12.6, T12.7 | T12.6 no longer checks that the mean predicted LGD lies inside the interval of the observed mean (true by construction after D-094): it checks the mean after the correction and that no shift exceeds 0.10, and logs the gap before. T12.7 written | The LGD was 5 points too low at T0 and its level is now corrected on validation ([D-094](decisions.md#d-094)); approved by Juan |
| 2026-11-24 | T13.1 to T13.5 | Written (F3, third pull request) | Approved by Juan |
| 2026-11-24 | T10.4 | Times each prediction together with its explanation | The PD is served with its reasons ([D-083](decisions.md#d-083)); approved by Juan |
| 2026-11-24 | T14.1 to T14.6 | Written (F3, third pull request) | Approved by Juan |
| 2026-11-24 | T15.1 to T15.7 | Written (F3, third pull request) | Approved by Juan |
| 2026-11-24 | T16.1 to T16.10 | Written (F4, first pull request) | Approved by Juan |
| 2026-11-24 | B7 | Also checks that `serve` cannot import Prefect | Prefect enters the `train` group ([D-103](decisions.md#d-103)); approved by Juan with T16 |
| 2026-11-24 | T16.7, T16.10 | T16.7: the test publishes the deliveries with the simulator before the flow, which no longer has a publish task. T16.10: the failing run of the deployment fails in the load task (no deliveries) instead of the publish task | Publishing belongs to the simulated world, not to the system ([D-105](decisions.md#d-105)); approved by Juan with D-105 |
| 2026-11-24 | T16.8 | Raw is left out of the "nothing new" comparison | Raw keeps every delivery as it came, by design ([D-044](decisions.md#d-044)); validation stops it at clean ([E-040](errors.md#e-040)) |
| 2026-11-24 | T17.1 to T17.9 | Written (F4, second pull request) | Approved by Juan |
| 2026-11-24 | T18.1 to T18.15, T19.1, T19.2 | Written (F5, first pull request) | Approved by Juan |
| 2026-11-24 | T18.13 | Open load of 20 requests a second for 60 s with p95 under 200 ms instead of 20 clients firing without pause; capacity measured and recorded, with no assertion | 20 busy clients measure saturation, not latency: each request waits for the other 19 ([D-122](decisions.md#d-122), [E-044](errors.md#e-044)); approved by Juan |
| 2026-11-24 | T16.8, T17.6 | T16.8: `buy-rule` and `reload` never run after a failed validation either. T17.6: the retraining months also run `buy-rule`, and `reload` when a champion or the rule changed | The flow gained these two tasks ([D-111](decisions.md#d-111), [D-120](decisions.md#d-120)). What each test checks is unchanged |
| 2026-11-25 | T20.1 to T20.5, T21.1 to T21.5 | Written (F5, second pull request) | Approved by Juan |
| 2026-11-25 | T17.9 | Also checks the investor: from 2014-02 every listing has one prediction through the API, no month buys more than K, and the purchases are what the rule gives; the API runs in a process of its own during the replay | The replayer lives inside the clock ([D-123](decisions.md#d-123)); checked on the real year rather than repeating its 25 minutes in another test. Approved by Juan |
| 2026-11-25 | T17.4 to T17.8 | The clock story runs with an API in a process of its own, batches of 4 listings and one more advance of 2012-04 with the API out of reach. What each test checks is unchanged | Each advance now sends its month to the API ([D-123](decisions.md#d-123)); approved by Juan with T21 |
| 2026-11-25 | T18.6 to T18.8, T18.11, T18.13 | T18.13: the API process is started by `tests/integration/api_process.py`, shared with the clock story. The module's fixture also empties `serving.purchases`, which refers to the predictions. What each test checks is unchanged | The same server is needed by T21; the new table of [D-124](decisions.md#d-124) |
| 2026-11-25 | T22.1 to T22.4 | Written (F5, third pull request). T22.1 also checks the release of a commit never published; T22.4 also the release without pushing and the commit tag never rewritten | Approved by Juan; the two cases were added the same day, when the implementation showed a release must not build again ([D-132](decisions.md#d-132), [D-133](decisions.md#d-133)) |
| 2026-11-25 | T22.5 | Written (F5, third pull request) | The rule of 90% of changed lines covered ([D-064](decisions.md#d-064)) showed that the brakes of `ci/publish.py`, which only fire when something goes wrong, had no test; approved by Juan |
| 2026-11-25 | T18.12 | The value that must not reach the log is `term="sixty months please"`, no longer `term="bad"`. What the test checks is unchanged | It failed at random on main: a random request id held "bad" ([E-053](errors.md#e-053)); approved by Juan |
| 2026-11-25 | T22.6 | Written (F5, after the first publication) | The clock had no admin key in compose and no test read compose ([E-056](errors.md#e-056)); Juan chose a unit test on compose over a slower integration test, and approved it |
| 2026-11-26 | T23.1 to T23.6, T24.1 to T24.3, T25.1 to T25.4, T26.1, T26.2, T27.1 to T27.5, T28.1, T28.2 | Written (F6, first pull request) | Approved by Juan |
| 2026-11-26 | T16.8, T17.6 | T16.8: `monitor` and `reference` never run after a failed validation either. T17.6: every month runs `monitor` after `load`, and the retraining months also `reference`. What each test checks is unchanged | The flow has two more tasks ([D-145](decisions.md#d-145), [D-142](decisions.md#d-142)) |
| 2026-11-26 | T29.1 to T29.5, T30.1 to T30.3, T31.1, T31.2, T32.1 to T32.6, T33.1 to T33.4 | Written (F6, second pull request). T33.3 is a unit test on the committed summary of the study, so it runs in CI; T33.1, T33.2 and T33.4 read the database of `make exam` instead of running the exam inside the test; the receiver of T32 runs in the test process, not in compose | Approved by Juan. The exam takes hours and the machine of the project restarts now and then, so it is a command that resumes; a receiver in the test process needs no extra service |
| 2026-11-26 | T25 to T27 (fixture `mdb` of `tests/integration/test_monitoring.py`) | The fixture also empties `ops.alerts` and gives the validation AUC of a version directly. What each test checks is unchanged | `monitor` now records alerts and reads the validation AUC from MLflow ([D-147](decisions.md#d-147)) |
| 2026-11-26 | T12.8, T22.7 | Written (F6, after PR #21) | Prevention of [E-065](errors.md#e-065) and [E-064](errors.md#e-064). Each was shown to fail without its fix and pass with it. The environment of the smoke test moved to its own function so T22.7 can read it without Docker; what the smoke test does is unchanged. Approved by Juan |
| 2026-11-26 | T33.5, T33.6; T33.1 (data part) | Written (F6, after PR #22). The record of what the study asks the database for moved from T33.1 to `tests/calibrate_support.py`, so that T33.5 uses the same one; what T33.1 checks is unchanged. As approved, T33.5 checked that `propose` gives values of its grids; the first run gave a PSI of the PD of 3.03 on 15 loans a month, and Juan chose that T33.5 and T33.6 check the refusal of the rules instead | The study is checked in CI instead of being left out of the coverage ([D-157](decisions.md#d-157)). Approved by Juan |
| 2026-11-28 | T34.1 to T34.3 | Written (F6, after PR #23). T34.1 was shown to fail without the change of the API (it recorded a `model_load_failed` error) | [D-158](decisions.md#d-158). Approved by Juan |
| 2026-11-28 | T35.1 to T35.7 | Written (F6, after PR #24). As approved, T35.4 ran on the synthetic training set; there nothing gets chosen, so the confirmation was never exercised, and its label was changed so that the payment to income carries risk the 30 features cannot draw. T35.7 compares its run with the committed report, which is the first run, so the experiment runs once inside the test instead of twice | [D-159](decisions.md#d-159) to [D-164](decisions.md#d-164). Approved by Juan |
| 2026-11-28 | T35.8 | Written (F6, after PR #24) | The publishing of the experiment and its command line were run only by T35.7, which is local, so 78% of the changed lines were covered, under the 90% of [D-064](decisions.md#d-064); Juan chose a fast unit test over an integration run of `make features` on the clock story. Approved by Juan |
| 2026-11-28 | T36.1 to T36.7 | Written (F6, step 6.3). T36.2 was approved as a unit test; the part that reads only what is known at the month lives in the query, so it runs against Postgres in `tests/integration/test_level.py`, and the window itself stays a unit test | [D-165](decisions.md#d-165) to [D-172](decisions.md#d-172). Approved by Juan |
| 2026-11-28 | T16.8, T17.6, T31.1 | T16.8: `trigger` and `level` never run after a failed validation either. T17.6 and T31.1: the months out of the cadence also run `trigger`, and the retraining months `level` after `train-pd`. What each test checks is unchanged | The flow has two more tasks ([D-165](decisions.md#d-165), [D-168](decisions.md#d-168)). Approved by Juan |
| 2026-11-29 | T22.2 | `publish` needs six jobs, not four, and the workflow has seven: `image` and `coverage` are new. What the rest of T22.2 checks is unchanged | [D-174](decisions.md#d-174): the job `integration` reached its 35-minute limit on main ([E-070](errors.md#e-070)). Approved by Juan |
| 2026-11-29 | T37.1 | Written (F7, before step 7.1) | [D-174](decisions.md#d-174): moving the coverage minimum to its own job must not lose it. Approved by Juan |
| 2026-11-29 | T38.1 to T38.4 | Written (F7, step 7.1). The made-up source and the valid rows moved from `tests/synthetic_source.py` and `tests/valid_rows.py` to `credit_risk.simulator.synthetic` and `credit_risk.simulator.rows`; the tests that used them import them from there, and what they check is unchanged | [D-177](decisions.md#d-177). Approved by Juan |
| 2026-11-29 | T22.2 | `publish` needs seven jobs: the new job `e2e` too. What the rest of T22.2 checks is unchanged | [D-176](decisions.md#d-176): no image is published that has not passed the README's path. Approved by Juan |
| 2026-11-29 | T38.5 | Written (F7, step 7.1). Its own marker, `reproducibility`, so that `make test-data`, which runs on a system already loaded, never wipes it; the reference `reports/reproducibility/t0.json` was written from a run of the block and checked by hand against the published results of T0 | [D-176](decisions.md#d-176). Approved by Juan |
| 2026-12-01 | T39.1 to T39.4 | Written (F7, step 7.2, base of the account). The catalogue names Python functions only (B6), so T39.1 and T39.4 name the test that keeps their configuration (the workflow and the recipe of the Makefile), and the check itself is the job that runs it; T39.2 names the Python check of the keys, and its 6 runs of `terraform test` are listed in the row | [D-181](decisions.md#d-181) to [D-184](decisions.md#d-184). Approved by Juan |
| 2026-12-01 | T40.1 to T40.4, T41.1 and T41.2 | Written (F7, step 7.2, PR 2a). Changed with them: T22.1, T22.2, T22.4 and T22.5 expect three published images instead of two (covered by T41.2); the fixture of T22.4 waits for its registry to answer (E-076), what it checks is unchanged | [D-194](decisions.md#d-194), [D-195](decisions.md#d-195). Approved by Juan |
| 2026-12-01 | T39.5, T42.1 to T42.9, T43.1 to T43.7, T45.1 and T45.2 | Written (F7, step 7.2, PR 2a). B6 reads the tests of Terraform too: a row may name `infra/<stack>/tests/<file>.tftest.hcl::<run>`, marked like a Python test, so T39.2 now names its six runs and T39.5 its own. Changed with them: T39.1 covers the three stacks; T39.3 allows the token for AWS to the four workflows of the system, with exactly their permissions and only from main. T44.1 to T44.5 and T45.3 are approved and listed, and get their rows when they first run in AWS | [D-186](decisions.md#d-186) to [D-197](decisions.md#d-197), [E-075](errors.md#e-075). Approved by Juan |
| 2026-12-01 | T43.8, T46.1 to T46.11 | Written (F7, step 7.2, PR 2b). The SQL of the photo also runs on the runner (T46.3), so its coverage is seen; the two calls to `pg_dump` and `pg_restore` are checked on the runner with the tools replaced, their exact options and the password only in the environment (T46.5, chosen by Juan), so nothing of the class is excluded from coverage (Juan chose this over measuring inside the container). Changed with them: T43.1, T43.3 and T43.6 read the steps of the session from `aws-session`, which `aws-up` now calls; T43.3, T43.4 and T43.5 expect the destroy and the alert also on a cancel (E-078); T43.6 covers `aws-golden`; T39.3 allows the token for AWS to the jobs of `aws-session` and `aws-golden`, each with its own permissions; T22.2's check that every action is pinned accepts a job that calls a workflow of this repository; T42.8 notes the clock of a build (D-205). What each of them checks is otherwise unchanged | [D-199](decisions.md#d-199) to [D-207](decisions.md#d-207), [E-078](errors.md#e-078) to [E-081](errors.md#e-081). Approved by Juan |
| 2026-12-01 | T41.3 | Written (F7, step 7.2, D-208): Grafana 13.3.2 with only its Postgres plugin. Approved by Juan with its four parts (the plugins, the configuration, no install at start, the size) | [D-208](decisions.md#d-208). Approved by Juan |
| 2026-12-03 | T46.5 | It reads the major version of Postgres of the image from the line `FROM postgres:... AS postgres` of the `Dockerfile`, which replaced `ARG POSTGRES_IMAGE` so that Dependabot sees it. What it checks is unchanged | [D-209](decisions.md#d-209), [E-085](errors.md#e-085). Approved by Juan |
| 2026-12-03 | T43.4, T39.2, T39.5 | The system moves to Stockholm (D-211). T43.4: the check after a destroy searches by tags only in Stockholm and asks CloudFront in us-east-1, and a new test checks that it opens no other client there (E-088). T39.2, T39.5 and the tests that simulate S3 name `eu-north-1` instead of `eu-west-1`; what they check is otherwise unchanged | [D-211](decisions.md#d-211), [E-088](errors.md#e-088). Approved by Juan |
| 2026-12-07 | T38.5 | It no longer compares the hash of the file `features.parquet`, which holds the version of Polars that wrote it and changed with Polars 2.2.0 while the data stayed the same; the version, which is the hash of the rows, still proves the training set is the same | [E-089](errors.md#e-089). Approved by Juan |
| 2026-12-10 | T39.2 | The plan role and the apply role trust the subject of the tokens of GitHub with the fixed numbers of the owner and of the repository (`repo:JuanGarridoGarcia@93251195/credit-risk-mlops@1465395100:...`), as GitHub writes it; the two checks of the conditions ask for that text. What they check is otherwise unchanged | [E-093](errors.md#e-093). Approved by Juan |
| 2026-12-10 | T43.9 | Written. `aws-data` failed on its first real run: `make data` calls `kaggle`, which is only in the group `notebooks`, and the workflow installed the default groups (E-094). Fails on the workflow before the fix, passes after | [E-094](errors.md#e-094). Approved by Juan |
| 2026-12-10 | T43.10, T45.4 | Written. The first real `aws-up` stopped at the plan, the boundary looked up by name (E-095), and its destroy then failed without a state file (E-096); nothing was created. Both fail before their fix and pass after | [E-095](errors.md#e-095), [E-096](errors.md#e-096). Approved by Juan |
| 2026-12-10 | T42.8, T43.4 | The second real `aws-up` created 63 of 113 resources and stopped: AWS refused to reserve a run of Lambda for the kill switch (E-097), and the check after its destroy listed things already deleted (E-098). T42.8: the kill switch reserves no concurrency. T43.4: what the search by tags still lists is asked to its own service; a new test with a search that lags. What each checks is otherwise unchanged | [E-097](errors.md#e-097), [E-098](errors.md#e-098). Approved by Juan |
| 2026-12-10 | T45.1, T45.3 | The kill switch runs when the session ends, not an hour later: GitHub runs the hourly turn-off only two or three times a day (E-099). T45.1 expects the schedule at the end and its run is renamed; T45.3 no longer adds the hour of margin. What each checks is otherwise unchanged | [E-099](errors.md#e-099). Approved by Juan |
| 2026-12-10 | T43.11 | Written. The third real `aws-up` created the whole system and then failed: the token of GitHub had expired when the next Terraform command traded it again (E-100). Fails on the script before the fix, passes after | [E-100](errors.md#e-100). Approved by Juan |
| 2026-12-10 | T42.10, T43.12, T43.4 | T42.10 and T43.12 written. The fourth real `aws-up` started every service, but the API never became healthy, and the destroy deleted the logs that would have said why (E-101). T42.10: the services behind the load balancer have 5 minutes of grace. T43.12: a failure writes what ECS and the logs say before the destroy; to fit it in the job, a demo's job may last 215 minutes instead of 210 (T46.7 unchanged). T43.4: the check after the destroy also asks ECS about its tasks, and the test with a search that lags lists three of them (E-102); what it checks is otherwise unchanged | [E-101](errors.md#e-101), [E-102](errors.md#e-102). Approved by Juan |
| 2026-12-11 | T8.5, T16.11, T42.11, T38.3, T43.3, T43.12 | T8.5, T16.11 and T42.11 written. The fifth real `aws-up` failed like the fourth; the new diagnosis showed MLflow killed for memory again and again (E-103), which a rehearsal on this machine with the sizes of AWS reproduced and then passed with the fix. T38.3: no service restarted or ran out of memory. T43.3: the wait also asks ECS for the health of each task, three checks in a row. T43.12: the logs of the clock, the worker and a stopped one-off task too. What each checks is otherwise unchanged | [E-103](errors.md#e-103). Approved by Juan |
| 2026-12-11 | T14.7, T43.13 | Written. The sixth real `aws-up` had the whole system healthy for the first time, then the replay up to T0 was cut at its 15 minutes: the card of each baseline waited four minutes for a file that does not exist, because MLflow answers 500 for a missing artefact in S3 and the client retries it ([E-104](errors.md#e-104)), and Fargate ran the replay at least three times slower than this machine ([E-105](errors.md#e-105)). T46.7 is unchanged; the limits it reads changed (replay of a demo 30 minutes, its step 35, the job 230, the wait 19) | Approved by Juan |
| 2026-12-12 | T43.14, T43.15 | Written. The first build of the photo replayed only to T0 and had no task to save with: Terraform, in its container, never received four variables of the session, and no test looked at what crosses into it ([E-106](errors.md#e-106)). T43.14 fails on the Makefile before the fix, naming the four | Approved by Juan |
| 2026-12-12 | T65.6, T66.7, T48.1 | Written. The second build of the photo failed in its third month on the real data: Polars guessed the type of a column of the business value from 100 loans with no outcome yet ([E-107](errors.md#e-107)). T65.6 and T66.7 run on a migrated Postgres, not on a fake connection, so the types compared are those Postgres gives; both fail on the old code, T65.6 with the error of AWS. T48.1 keeps the rule for the whole code. Juan asked to improve the first proposal (unit tests with a fake connection) | Approved by Juan |
| 2026-12-12 | T60.8, T60.9 | Written. The full local rehearsal failed in 2018-01: loans paid off in their month of issue had no month to be paid in ([E-109](errors.md#e-109)). T60.8 fails on the old code with the error of the rehearsal; T60.9 runs the reconstruction on every resolved loan of the real file, the check that found it was the only case | Approved by Juan |
| 2026-12-10 | T60.1 to T62.6 | Written (F7b, business value: cash flows and annual return, the four investors and the cap, uncertainty and the criterion to win) | [D-300](decisions.md#d-300) to [D-311](decisions.md#d-311). Approved by Juan |
| 2026-12-10 | T63.1 to T63.6, T64.1 to T64.3, T64.6, T65.1 to T65.5, T66.1, T66.2, T66.4 to T66.6 | Written (F7b, pull request 2: the new buy rule, the threshold of each month, the business value inside the system and the single measurement). T64.4 is T18.1 and T18.10, T64.5 is T21.1, T64.7 is T64.6 (the clock story runs the API in a process of its own over several months), T66.3 is checked inside T66.6 | [D-303](decisions.md#d-303), [D-304](decisions.md#d-304), [D-309](decisions.md#d-309) to [D-314](decisions.md#d-314). Approved by Juan |
| 2026-12-10 | T18.1, T18.10, T18.15, T19.1, T21.1 | T18.1: the expected return is the corrected one of the rule's table, not that of D-084, and the threshold is that of the listing month, with its month. T18.10: also a month whose threshold the flow has not computed yet gives "not available". T18.15: the rule of F7b fitted at T0 and the threshold of 2014-02 from the listings of 2014-01. T19.1: the rule holds the table of `a` and `c` with intervals and the grade baseline, fitted again the same, instead of a minimum. T21.1: the investor buys what passes the month's threshold, equal to `value.buy_by_threshold` instead of `business.buy`. T15 is unchanged (the result of F3 stays as history) | [D-303](decisions.md#d-303), [D-304](decisions.md#d-304), [D-309](decisions.md#d-309), [D-312](decisions.md#d-312), [D-313](decisions.md#d-313). Approved by Juan |
| 2026-12-10 | T16.8, T17.6, T31.1, T36.5, T32.1, T32.2 | T16.8: `business` and `thresholds` never run after a failed validation either. T17.6, T31.1 and T36.5: every month also runs `business` after `monitor` and `thresholds` at the end. T32.1 and T32.2: four dashboards, the business one included. What each test checks is unchanged | The flow has two more tasks and Grafana one more dashboard ([D-311](decisions.md#d-311), [D-312](decisions.md#d-312), [D-314](decisions.md#d-314)). Approved by Juan |
| 2026-12-10 | T27.2, T46.2 | T27.2: `business` runs right after `monitor` and before `version`. T46.2: the photo also compares the thresholds and the row of the business value of the month; instead of "the original bought something in 2012-03" it asks that the month has its three thresholds and that the original bought exactly what passed the threshold, in id order up to K | With the new rule K is 1 in a made-up month of about 15 loans, and the original bought nothing in 2012-03 because no loan reached the best of February ([D-304](decisions.md#d-304), [D-311](decisions.md#d-311), [D-312](decisions.md#d-312)). Approved by Juan |
| 2026-12-10 | T67.1 to T67.4, T39.3 | Written (F7b, pull request 3: the workflow of the single measurement). T39.3: the job `measure` of `business-value.yml` may also ask for a token for AWS, for the read-only role | [D-315](decisions.md#d-315). Approved by Juan |
| 2026-12-12 | T68.1 to T68.4, T67.2, T67.4, T39.3 | Written (F7b, pull request 4: the fingerprint of the decisions before the single measurement). T67.2: four commands run, the fingerprint too. T67.4: the fingerprint, its comparison and its log leave the runner too. T39.3: the job `measure` may also open issues | [D-316](decisions.md#d-316). Approved by Juan |
