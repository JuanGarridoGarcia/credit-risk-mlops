# Error log

Every error found while building the project: what was seen, why it happened, how it was fixed and what stops it from happening again. Format decided in [D-034](decisions.md#d-034).

The question for each entry is not "who did it" but "what was missing in the system for this to happen" (blameless postmortem). **Prevention** is, whenever possible, an automatic test or check; "be careful" does not scale. When no automatic prevention is possible, the entry says why.

## Index

| ID | Date | Step | Error | Severity |
|---|---|---|---|---|
| [E-001](#e-001) | 2026-11-21 | 0.2 | Session could not see the Kaggle token | Blocking |
| [E-002](#e-002) | 2026-11-21 | 0.2 | Kaggle CLI blocked by the network allowlist | Blocking |
| [E-003](#e-003) | 2026-11-21 | 0.2 | Main dataset has no data dictionary | Major |
| [E-004](#e-004) | 2026-11-21 | 0.2 | 33 summary rows inside the loan data | Major |
| [E-005](#e-005) | 2026-11-21 | 0.2 | Audit notebook ran out of memory | Blocking |
| [E-006](#e-006) | 2026-11-21 | 0.2 | Month-only dates did not parse | Minor |
| [E-007](#e-007) | 2026-11-21 | 0.2 | Estimated charge-off dates after the snapshot | Minor |
| [E-008](#e-008) | 2026-11-22 | 1.2 | `docker build` could not download anything in the cloud machine | Blocking (local only) |
| [E-009](#e-009) | 2026-11-22 | 1.2 | Postgres 18 moved its data directory (caught before it happened) | Major |
| [E-010](#e-010) | 2026-11-22 | 1.1 | Audit outputs changed row order between runs | Minor |
| [E-011](#e-011) | 2026-11-22 | 1.1 | Audit notebook deleted a variable a function still reads | Minor |
| [E-012](#e-012) | 2026-11-22 | 1.2 | Image test could not search the whole file system | Minor |
| [E-013](#e-013) | 2026-11-23 | 2.1 | Audit text and notebook disagreed on the charge-off month by one month | Minor |
| [E-014](#e-014) | 2026-11-23 | 2.1 | `dti = 999` proposed as "unknown" without looking at the income of those rows | Minor |
| [E-015](#e-015) | 2026-11-23 | 2.1 | Publishing every delivery took almost 6 minutes | Minor |
| [E-016](#e-016) | 2026-11-23 | 2.1 | Splitting the whole snapshot by month at once ran out of memory | Minor |
| [E-017](#e-017) | 2026-11-23 | 2.1 | The data tests folder was ignored by git | Minor |
| [E-018](#e-018) | 2026-11-23 | 2.1 | polars reads a row with too few fields as nulls instead of failing | Major |
| [E-019](#e-019) | 2026-11-23 | 2.1 | Column `desc` is a reserved word in SQL | Minor |
| [E-020](#e-020) | 2026-11-23 | 2.2 | Required columns taken from the whole file, not from the past | Major |
| [E-021](#e-021) | 2026-11-23 | 2.2 | Catalogue months of R2.13 written from a guess, not measured | Minor |
| [E-022](#e-022) | 2026-11-23 | 2.3 | First training set counted with outcomes known only after T0 | Minor |
| [E-023](#e-023) | 2026-11-23 | 2.4 | Notebooks workflow failed deep in the notebook when the Kaggle secret was missing | Minor |
| [E-024](#e-024) | 2026-11-23 | 2.4 | The audit figure came out different on GitHub | Minor |
| [E-025](#e-025) | 2026-11-23 | 2.4 | PR blocked: a required CI check was renamed | Minor |
| [E-026](#e-026) | 2026-11-23 | 2.4 | Notebooks check failed on a Dependabot PR: the Kaggle secret was empty | Minor |
| [E-027](#e-027) | 2026-11-24 | 3.2 | apt could not install `libgomp1` in the image build on the cloud machine | Minor |
| [E-028](#e-028) | 2026-11-24 | 3.2 | The image size measured by B5 depends on how Docker stores images | Moderate |
| [E-029](#e-029) | 2026-11-24 | 3.2 | The probability overflowed for an extreme input | Minor |
| [E-030](#e-030) | 2026-11-24 | 3.2 | The bootstrap of the LGD gave intervals of zero width | Moderate |
| [E-031](#e-031) | 2026-11-24 | 3.2 | The logistic regression gave wrong signs on the real data | Moderate |
| [E-032](#e-032) | 2026-11-24 | 3.3 | The segment rule blocked a promotion over a tiny calibration difference | Moderate |
| [E-033](#e-033) | 2026-11-24 | 3.4 | A registry test failed for the wrong reason | Minor |
| [E-034](#e-034) | 2026-11-24 | 3.2 | `make lint` failed: the lock file was out of step | Minor |
| [E-035](#e-035) | 2026-11-24 | 3.2 | The unit tests failed inside the test image: LightGBM could not load | Minor |
| [E-036](#e-036) | 2026-11-24 | 3.2 | A logged LGD metric fell outside its own interval | Minor |
| [E-037](#e-037) | 2026-11-24 | 4.1 | Unit tests with a local MLflow store failed on a SQLAlchemy warning | Minor |
| [E-038](#e-038) | 2026-11-24 | 4.1 | A run sent through the Prefect server failed before starting: its parameter could not be read | Minor |
| [E-039](#e-039) | 2026-11-24 | 4.1 | The first flow imported the simulator, against [D-043](decisions.md#d-043) | Moderate |
| [E-040](#e-040) | 2026-11-24 | 4.1 | T16.8 expected raw unchanged after a failed validation | Minor |
| [E-041](#e-041) | 2026-11-24 | 4.1 | The unit tests failed inside the test image: Prefect could not create its home folder | Minor |
| [E-042](#e-042) | 2026-11-24 | 4.1 | The alert of a failed flow did not name the failed task | Minor |
| [E-043](#e-043) | 2026-11-24 | 5.1 | The FastAPI test client failed to import: Starlette asks for a new HTTP client | Minor |
| [E-044](#e-044) | 2026-11-24 | 5.1 | The load test missed the latency objective: 31 ms of work for a single loan | Major |
| [E-045](#e-045) | 2026-11-24 | 5.1 | The first load test measured its own clients as much as the API | Minor |
| [E-046](#e-046) | 2026-11-24 | 5.1 | The real-month test sent listings without their empty columns | Minor |
| [E-047](#e-047) | 2026-11-25 | 4.2 (in F5) | The clock story expected several batches a month with batches of 40; a made-up month has 15 listings | Minor |
| [E-048](#e-048) | 2026-11-25 | 5.2 | The API in compose could not load its champions: the MLflow server refused its Host name | Major |
| [E-049](#e-049) | 2026-11-25 | 5.2 | The unit tests of delivery failed inside the test image: `ci/` and the workflows were not in it | Minor |
| [E-050](#e-050) | 2026-11-25 | 5.2 | The smoke test, run inside pytest, left MLflow pointing to its own server, and the tracking tests after it failed | Minor |
| [E-051](#e-051) | 2026-11-25 | 5.2 | In CI, moving `main` gave a new digest: the registry tool wrapped the image in a new index | Moderate |
| [E-052](#e-052) | 2026-11-25 | 5.2 | The integration job ran past its 25 minute limit and GitHub cancelled it, with every test passed | Minor |
| [E-053](#e-053) | 2026-11-25 | 5.1 (found in 5.2) | A log test failed at random on main: a random request id contained the word it looked for | Minor |
| [E-054](#e-054) | 2026-11-25 | 5.2 | The first publication was stopped by Trivy: two new HIGH findings in the Debian base image | Minor |
| [E-055](#e-055) | 2026-11-25 | 5.2 | The smoke test of the first real publication could not start Postgres: the fresh machine of the publish job had never pulled it | Moderate |
| [E-056](#e-056) | 2026-11-25 | 5.2 | In the demo from the published images, the investor of 2014-02 bought nothing: the clock could not tell the API about the new buy rule | Moderate |
| [E-057](#e-057) | 2026-11-26 | 6.1 | The Wilson interval of a cohort with no early default started a hair above zero, which the table refuses | Minor |
| [E-058](#e-058) | 2026-11-26 | 6.2 | Grafana kept sending to a channel that was no longer configured: provisioned contact points stay in its volume | Moderate |
| [E-059](#e-059) | 2026-11-26 | 6.2 | The study of the thresholds stopped at its first LGD cutoffs: no matured loan yet, and a temporary table left by the cutoff before | Minor |
| [E-060](#e-060) | 2026-11-26 | 6.2 | Three tests of the clock story failed: a new helper of T31 had the name of one they import | Minor |
| [E-061](#e-061) | 2026-11-26 | 6.2 | The receiver of the delivery test left its socket open, and pytest turned the warning into an error | Minor |
| [E-062](#e-062) | 2026-11-26 | 6.2 | The study read `sim.clock` to know whether the exam was over; T17.3 caught it | Minor |
| [E-063](#e-063) | 2026-11-26 | 6.2 | In CI, T33.3 failed inside the test image: the summary of the study was not copied into it | Minor |
| [E-064](#e-064) | 2026-11-26 | 6.2 (found on main) | The publication of the merge of #20 stopped: the smoke test could not read compose without the two Grafana passwords | Moderate |
| [E-065](#e-065) | 2026-11-26 | 6.2 (exam) | The exam stopped at 2016-04: the inner search of the LGD scored loans of a term the PD does not cover, and every error was NaN | Serious |
| [E-066](#e-066) | 2026-11-26 | 6.2 (exam) | Starting the exam again from nothing kept the models of the previous exam in MLflow, and its first month failed | Minor |
| [E-067](#e-067) | 2026-11-26 | 6.2 (exam) | Stopping the exam left its API running alone; it wrote ten false `model_load_failed` errors into the exam's database | Minor |
| [E-068](#e-068) | 2026-11-28 | 6.2 (features) | One listing and a whole month gave the new features with a different last digit | Minor |
| [E-069](#e-069) | 2026-11-28 | 6.2 (features) | In CI, T35.8 failed inside the test image: `docs/features.md` was not copied into it | Minor |
| [E-070](#e-070) | 2026-11-29 | F7 (before 7.1) | CI on main after PR #26 was cancelled at the 35-minute limit of the integration job, so the images of #26 were never published | Serious |
| [E-071](#e-071) | 2026-11-29 | F7 (before 7.1) | In CI, T37.1 failed inside the test image: the `Makefile` was not copied into it | Minor |
| [E-072](#e-072) | 2026-11-29 | 7.1 | `make replay` right after `make up` found no deployment: compose said the clock was ready before it had registered `replay/replay` | Major |
| [E-073](#e-073) | 2026-11-29 | 7.1 | In CI, T38.4 failed inside the test image: the README was not copied into it | Minor |
| [E-074](#e-074) | 2026-12-01 | 7.2 | On main, after the merge of PR #33, the job `infra` failed: tflint could not download its plugin because GitHub's anonymous rate limit was spent | Minor |
| [E-075](#e-075) | 2026-12-01 | 7.2 | The base merged in PR #33 would have stopped the system from being created: its role could not reach CloudFront or Route 53, nor give roles to the kill switch | Major |
| [E-076](#e-076) | 2026-12-01 | 7.2 | T22.4 failed in the cloud machine before any image was published: it spoke to its registry before the registry listened | Minor |
| [E-077](#e-077) | 2026-12-01 | 7.2 | In CI, B6 failed inside the test image: the Terraform test files were not in the build context | Minor |
| [E-078](#e-078) | 2026-12-01 | 7.2 | `aws-up` destroyed the system only on a failure: a run cancelled or cut by its time limit would have left it on | Major |
| [E-079](#e-079) | 2026-12-01 | 7.2 | The replay of `aws-up` did not wait for the replay: the start reported success while the world was still being lived | Major |
| [E-080](#e-080) | 2026-12-01 | 7.2 | A photo restored into a new RDS would have lost Grafana's role, its grants and its limits: they belong to the server, not to the dump | Major |
| [E-081](#e-081) | 2026-12-01 | 7.2 | A destroy would fail while a one-off task still ran: ECS does not delete a cluster that runs one, and Terraform does not know it | Major |
| [E-082](#e-082) | 2026-12-01 | 7.2 | pip-audit stopped a pull request of Dependabot: a new vulnerability in `semver`, which Prefect brings, already on main | Minor |
| [E-083](#e-083) | 2026-12-01 | 7.2 | The job `integration` passed its 35 minutes again: the merges of #38 and #39 published no images | Major |
| [E-084](#e-084) | 2026-12-02 | 7.2 | Trivy stopped the publication of main: a new vulnerability in the BusyBox of the Grafana image | Minor |
| [E-085](#e-085) | 2026-12-03 | 7.2 | Dependabot never updates the base images of the main Dockerfile: they are written as `ARG` | Major |
| [E-086](#e-086) | 2026-12-03 | 7.2 | The unit tests of the test image could not start: a module they import read the Dockerfile, which is not in that image | Minor |
| [E-087](#e-087) | 2026-12-03 | 7.2 | The AWS account allowed only Stockholm, and no trust in GitHub on its free plan | Blocking |
| [E-088](#e-088) | 2026-12-03 | 7.2 | The check after a destroy searched by tags in us-east-1, which no rule allows | Major |
| [E-089](#e-089) | 2026-12-07 | 7.2 | The weekly reproducibility failed: the hash of a parquet file changes with the version of Polars | Minor |
| [E-090](#e-090) | 2026-12-09 | 7.2 | Trivy stopped the publication of main: a new vulnerability in the glibc of the Python base image | Minor |
| [E-091](#e-091) | 2026-12-09 | 7.2 | Dependabot refused the grouped configuration: a limit of pull requests set on an ecosystem, not on its group | Minor |
| [E-092](#e-092) | 2026-12-09 | 7.2 | The weekly update of the Python packages by Dependabot failed every week since 2026-12-01: `boto3` cannot move alone | Minor |
| [E-093](#e-093) | 2026-12-10 | 7.2 | GitHub could not enter AWS: its tokens name the owner and the repository with their numbers, and the roles expected the names alone | Blocking |
| [E-094](#e-094) | 2026-12-10 | 7.2 | `aws-data` could not download the source: the command line of Kaggle is not in the default dependency groups | Minor |
| [E-095](#e-095) | 2026-12-10 | 7.2 | The plan of the system could not read the boundary of the base: by its name Terraform lists every policy, which the apply role may not do | Blocking |
| [E-096](#e-096) | 2026-12-10 | 7.2 | The destroy of a system never created failed: without a state file, `terraform state list` is an error, not an empty list | Major |
| [E-097](#e-097) | 2026-12-10 | 7.2 | AWS refused to reserve a run of Lambda for the kill switch: a new account has 10 in all and keeps them unreserved | Blocking |
| [E-098](#e-098) | 2026-12-10 | 7.2 | The check after a destroy listed resources already deleted: the search by tags of AWS lags behind deletes | Major |
| [E-099](#e-099) | 2026-12-10 | 7.2 | The hourly turn-off of GitHub runs only two or three times a day | Major |
| [E-100](#e-100) | 2026-12-10 | 7.2 | The token of GitHub expired in the middle of a step: it lasts minutes, and each new process that talks to AWS trades it again | Blocking |
| [E-101](#e-101) | 2026-12-10 | 7.2 | The API never became healthy in AWS, and the destroy deleted the logs that would have said why | Blocking |
| [E-102](#e-102) | 2026-12-10 | 7.2 | The check after a destroy listed the stopped tasks of ECS as left behind | Minor |
| [E-103](#e-103) | 2026-12-11 | 7.2 | MLflow ran out of memory in AWS, again and again, and the API waited for it | Blocking |
| [E-104](#e-104) | 2026-12-11 | 7.2 | In AWS, the card of each baseline waited four minutes for a file that does not exist | Blocking |
| [E-105](#e-105) | 2026-12-11 | 7.2 | The replay up to T0 did not fit in its 15 minutes on Fargate | Major |
| [E-106](#e-106) | 2026-12-12 | 7.2 | Terraform never received four variables of the session: the first build of the photo replayed only to T0 and had nothing to save with | Blocking |
| [E-107](#e-107) | 2026-12-12 | 7.2 | On the real data, the business value of the third month failed: Polars guessed the type of a column from 100 loans with no outcome yet | Blocking |
| [E-108](#e-108) | 2026-12-12 | 7.2 | Publishing the images of main failed once: the registry of GitHub answered "unknown blob" | Minor |
| [E-109](#e-109) | 2026-12-12 | 7.2 | In the local rehearsal, the business value of 2018-01 failed: loans paid off in their month of issue had no month to be paid in | Blocking |
| [E-110](#e-110) | 2026-12-12 | 7.2 | The estimates of the cost of AWS left out the CPU credits of the database | Minor |
| [E-111](#e-111) | 2026-12-12 | 7.2 | A watch of the build that failed would have passed: its failure was lost inside an echo | Blocking |
| [E-112](#e-112) | 2026-12-12 | 7.2 | The build wrote none of its lines: importing Prefect silenced every INFO log | Blocking |
| [E-113](#e-113) | 2026-12-12 | 7.2 | The S3 of the tests listed only the first 1,000 objects of a bucket | Minor |
| [E-114](#e-114) | 2026-12-12 | 7.2 | In CI, T43.16 did not find the options of Prefect: their help came in colour | Minor |
| [E-115](#e-115) | 2026-12-13 | 7.2 | The watch of the build did not copy the lines it read to the log of GitHub, which showed no month of a 14.6 hour build | Minor |
| [E-116](#e-116) | 2026-12-14 | 7.3 | The version of uv was no longer one: Dependabot moved the image and `uv_build`, never the workflows | Minor |
| [E-117](#e-117) | 2026-12-14 | 7.3 | In CI, T37.2 failed inside the test image: the Dockerfile was not copied into it | Minor |
| [E-118](#e-118) | 2026-12-14 | 7.3 | The panel "Last month processed" of Grafana always showed No data: a stat panel shows numbers, and the month is text | Minor |
| [E-119](#e-119) | 2026-12-14 | 7.3 | In the first live month in AWS, ECS killed the worker and the clock in the middle of the month: their health checks asked a slow Prefect server | Blocking |
| [E-120](#e-120) | 2026-12-14 | 7.3 | In AWS the panels of the API in Grafana were empty: on the micro database their queries hit the 30 second limit | Major |
| [E-121](#e-121) | 2026-12-14 | F7c | After a rollback the investor would buy nothing until the next monthly flow: the pair had no buy rule and no threshold, and nothing alerted | Major |
| [E-122](#e-122) | 2026-12-14 | F7c | A hyperparameter search with NaN scores chose its value in silence, or stopped the month with an obscure error | Major |
| [E-123](#e-123) | 2026-12-14 | F7c | Two advances of the clock could run at once and live the same month twice | Major |
| [E-124](#e-124) | 2026-12-14 | F7c | The clock of a demo had 3 GB: a live month that retrains was killed for memory 7 seconds into its training set | Major |
| [E-125](#e-125) | 2026-12-14 | F7c | The reference of a new pair explained again some 500,000 past loans and threw the explanations away: 38 minutes of a live month on 1 vCPU | Major |
| [E-126](#e-126) | 2026-12-14 | F7c | A task whose process was killed left no trace: no failed row, no alert, 0 failed attempts in Grafana | Major |
| [E-127](#e-127) | 2026-12-14 | F7c | The clock's own tasks, publish and invest, left no row and no alert when they failed | Major |
| [E-128](#e-128) | 2026-12-14 | F7c | Past the end of the source, the clock failed with a cryptic FileNotFoundError at every click | Minor |
| [E-129](#e-129) | 2026-12-14 | F7c | Three bootstraps dropped a resample with no value in silence, which could narrow or empty an interval without a word | Minor (latent) |
| [E-130](#e-130) | 2026-12-14 | F7c | In compose, a restarted worker or clock looked healthy while it still waited for Prefect: its ready file of the earlier start was still there | Minor (local only) |
| [E-131](#e-131) | 2026-12-20 | F7c | In AWS the two panels of the API showed "No data" again: the browser ignored their own time of 7 days in a dashboard of fixed time | Major |
| [E-132](#e-132) | 2026-12-20 | F7c | The dashed lines of the alert thresholds were out of their axis, never seen | Minor |
| [E-133](#e-133) | 2026-12-20 | F7c | In AWS the pages of runs and models of MLflow failed: MLflow refused the browser's searches from the address of CloudFront | Major |
| [E-134](#e-134) | 2026-12-20 | F8 | The images of main were not published after #90 and #91: Trivy found new vulnerabilities, and the gate blocked unseen | Major |
| [E-135](#e-135) | 2026-12-20 | F8 | The first file of the demo on real data was refused by its own closed list of fields: the key `model` was missing | Minor |
| [E-136](#e-136) | 2026-12-21 | F8 | The map of the loans drew no dots: its links were made as HTML inside the SVG | Minor |
| [E-137](#e-137) | 2026-12-21 | F8 | The filters of the loans hid nothing: a rule of layout overrode `hidden` | Minor |
| [E-138](#e-138) | 2026-12-21 | F8 | The key of a figure of "How it works" was missing: lists inside lists were not drawn | Minor |
| [E-139](#e-139) | 2026-12-21 | F8 | Accessibility: white text on sage and on red had too little contrast, and the map hid its links from screen readers | Minor |
| [E-140](#e-140) | 2026-12-21 | F8 | On a phone two labels of the time lines went past the screen or were cut | Minor |
| [E-141](#e-141) | 2026-12-21 | F8 | Every page asked for an icon that did not exist | Minor |
| [E-142](#e-142) | 2026-12-21 | F8 | The page of a loan could show two expected returns for the system: the API's answer and the measurement's rounded score | Minor |
| [E-143](#e-143) | 2026-12-21 | F8 | The weekly reproducibility check failed for two weeks: its reference still held the metrics the buy rule logged before the new rule | Minor |
| [E-144](#e-144) | 2026-12-22 | F8 | The secret scan of CI stopped #100: the name of a password looked like a password, and the check before the push had looked at nothing | Minor |
| [E-145](#e-145) | 2026-12-22 | F8 | A vulnerability published overnight in LightGBM stopped the images of #100 | Minor |
| [E-146](#e-146) | 2026-12-22 | F8 | Five more vulnerabilities with no fix stopped the images again, on the run after #101 | Minor |
| [E-147](#e-147) | 2026-12-22 | F8 | The registry of GitHub answered "unknown blob" again and the images of main were not published | Minor |
| [E-148](#e-148) | 2026-12-29 | F8 | The alerts reached the phone, but nobody could read them: Grafana's default text | Minor |
| [E-200](#e-200) | 2026-12-10 | F7b | In CI, T65.5 failed inside the test image: the dashboards were not copied into it | Minor |
| [E-201](#e-201) | 2026-12-10 | F7b | With the database down the API answered 500 instead of 503: it reads the threshold of the month before saving | Major |
| [E-202](#e-202) | 2026-12-10 | F7b | The measurement left out loans with no known outcome before deciding the purchases, which changed what each investor bought | Major |
| [E-203](#e-203) | 2026-12-13 | F7b | The shortfall check failed on the golden photo: the volume of each month changes too much for the threshold of the month before | Major |
| [E-204](#e-204) | 2026-12-13 | F7b | The aim times K was rounded up after a floating point error: 1.1 x 50 gave the 56th best score, not the 55th | Minor |
| [E-205](#e-205) | 2026-12-13 | F7b | The files of the rehearsal did not give back the photo's thresholds bit for bit: models trained on other machines | Minor |
| [E-206](#e-206) | 2026-12-14 | F7b | The guard of the edge stopped the measurement on the grade investor, whose score takes one value per sub-grade | Minor |
| [E-207](#e-207) | 2026-12-14 | F7b | The check of the system's purchases looked at the 36 month loans only, and ran after the holdout's outcomes were read | Major |

## Errors

<a id="e-001"></a>
### E-001 Session could not see the Kaggle token

Date: 2026-11-21 · Step: 0.2 · Severity: blocking

- **Symptom**: the first F0 session could not find `KAGGLE_API_TOKEN`.
- **Cause**: environment variables are read when the cloud machine starts; the token was added afterwards.
- **Fix**: a new session for step 0.2.
- **Prevention**: secrets are configured before a session starts. No automatic check is possible from inside the project.

<a id="e-002"></a>
### E-002 Kaggle CLI blocked by the network allowlist

Date: 2026-11-21 · Step: 0.2 · Severity: blocking

- **Symptom**: `kaggle` CLI failed with a proxy 403 on `api.kaggle.com`.
- **Cause**: the new CLI (2.x, needed for the new token format) talks to `api.kaggle.com`, which was not in the network allowlist (only `kaggle.com`, `www.kaggle.com`, `storage.googleapis.com`).
- **Fix**: `api.kaggle.com` added to the environment allowlist.
- **Prevention**: the automated download step of F2 (step 2.1) fails fast with a clear message naming the host it could not reach.

<a id="e-003"></a>
### E-003 Main dataset has no data dictionary

Date: 2026-11-21 · Step: 0.2 · Severity: major

- **Symptom**: the main Kaggle dataset ships without column descriptions.
- **Cause**: the uploader could not upload Lending Club's .xlsx dictionary.
- **Fix**: a second Kaggle dataset with the official dictionary, used as documentation only, with its hash recorded.
- **Prevention**: the dictionary file is pinned by SHA-256 like the data ([D-012](decisions.md#d-012)); a changed file stops the audit.

<a id="e-004"></a>
### E-004 33 summary rows inside the loan data

Date: 2026-11-21 · Step: 0.2 · Severity: major

- **Symptom**: 33 rows with text in `id` and nulls elsewhere.
- **Cause**: summary rows that Lending Club appended to its exports.
- **Fix**: detected by missing `loan_amnt` and removed.
- **Prevention**: a data validation rule in F2 (step 2.2) rejects rows without `loan_amnt` or with a non-numeric `id`, and reports how many were removed.

<a id="e-005"></a>
### E-005 Audit notebook ran out of memory

Date: 2026-11-21 · Step: 0.2 · Severity: blocking

- **Symptom**: the notebook was killed at 14 GB of memory.
- **Cause**: the full 151-column table was copied several times by filters.
- **Fix**: load once and keep only the needed columns after the dictionary step. Peak now 9.8 GB.
- **Prevention**: the F2 pipeline reads only the columns it needs (column selection at load time); a memory budget for the pipeline is set in F2.

<a id="e-006"></a>
### E-006 Month-only dates did not parse

Date: 2026-11-21 · Step: 0.2 · Severity: minor

- **Symptom**: dates such as `Dec-2015` did not parse.
- **Cause**: the parser needs a day.
- **Fix**: prefix `01-` and parse as the first day of the month.
- **Prevention**: a unit test of the date parser in F2, with this format among its cases.

<a id="e-007"></a>
### E-007 Estimated charge-off dates after the snapshot

Date: 2026-11-21 · Step: 0.2 · Severity: minor

- **Symptom**: some charged-off loans had an estimated charge-off date after the data snapshot.
- **Cause**: the 5-month charge-off lag is typical, not fixed.
- **Fix**: estimate capped at the snapshot.
- **Prevention**: a data validation rule in F2: no event date later than the snapshot date.

<a id="e-008"></a>
### E-008 `docker build` could not download anything in the cloud machine

Date: 2026-11-22 · Step: 1.2 · Severity: blocking, only in the cloud machine (not in CI, not on a normal PC)

- **Symptom**: pulling `ghcr.io/astral-sh/uv` failed (DNS error on `pkg-containers.githubusercontent.com`), and steps inside the build could not reach PyPI.
- **Cause**: the cloud machine reaches the internet only through a proxy that inspects TLS with its own certificate authority. Containers do not see the proxy and do not trust its certificate; the GitHub container registry's download host was not reachable at all.
- **Fix**: uv is taken from the same image published on Docker Hub (`astral/uv`, pinned by digest). Builds in the cloud machine run with `--network host`, the proxy as a build argument (Docker never stores proxy arguments in the image history), and the proxy certificate as a BuildKit **secret**, which is mounted only while a step runs and never written into a layer. The Dockerfile uses it only if present; elsewhere the build is unchanged. The flags go in `DOCKER_BUILD_FLAGS` (see the Makefile).
- **Prevention**: test B5 checks that no proxy, password or token appears in the image configuration or history.

<a id="e-009"></a>
### E-009 Postgres 18 moved its data directory (caught before it happened)

Date: 2026-11-22 · Step: 1.2 · Severity: major (it would lose every stored prediction)

- **Symptom (avoided)**: with the volume mounted on `/var/lib/postgresql/data`, as in most tutorials for earlier versions, Postgres 18 would start and work normally but write its data inside the container, losing it whenever the container is recreated.
- **Cause**: the official Postgres 18 image stores data in `/var/lib/postgresql/18/docker` (checked: `PGDATA` in the image).
- **Fix**: the volume is mounted on `/var/lib/postgresql`.
- **Prevention**: test B4 writes a random value, destroys and recreates the container, and checks the value is still there.

<a id="e-010"></a>
### E-010 Audit outputs changed row order between runs

Date: 2026-11-22 · Step: 1.1 · Severity: minor

- **Symptom**: re-running the audit notebook with the new uv environment ([D-024](decisions.md#d-024)) changed three output files (`bad_rate_by_state.csv`, `loans_per_month.csv`, `quality.json`).
- **Cause**: only the order of rows changed, never a number: polars does not guarantee the order of `group_by` and `unique`, and a sort on one column leaves ties in any order.
- **Fix**: every output is now fully sorted (ties broken by a second column; lists and dictionaries sorted). Re-ran the notebook twice: both runs byte-identical, and every value identical to F0.
- **Prevention**: in F2, pipeline outputs are written with an explicit total order, and a test runs a step twice and compares the outputs.

<a id="e-011"></a>
### E-011 Audit notebook deleted a variable a function still reads

Date: 2026-11-22 · Step: 1.1 · Severity: minor (latent, never triggered)

- **Symptom**: ruff reported `by_year` as undefined in `first_year()` (rule F821) the first time it checked the notebook.
- **Cause**: a later cell ran `del fico, by_year` to free memory, but `first_year()` reads `by_year`. Calling it after that cell would have failed.
- **Fix**: `by_year` (a small table) is no longer deleted.
- **Prevention**: ruff now checks notebooks in pre-commit and CI.

<a id="e-012"></a>
### E-012 Image test could not search the whole file system

Date: 2026-11-22 · Step: 1.2 · Severity: minor

- **Symptom**: the first version of `test_image_has_no_env_file` failed with "Permission denied".
- **Cause**: the image runs as an unprivileged user ([D-025](decisions.md#d-025)), which cannot read some system folders, so `find` exited with an error.
- **Fix**: the test inspects the image as root (`--user 0`), only to look; the image itself still runs unprivileged, which `test_image_runs_as_non_root` checks.
- **Prevention**: the test itself; recorded so the reason for `--user 0` is clear.

<a id="e-013"></a>
### E-013 Audit text and notebook disagreed on the charge-off month by one month

Date: 2026-11-23 · Step: 2.1 · Severity: minor

- **Symptom**: while specifying the simulator's resolution month, `data_audit.md` section 4.2 described the charge-off month as "5 months after the first missed payment" (`last_pymnt_d` + 6), while the notebook computes `last_pymnt_d` + 5 (and issue + 5 for loans that never paid, which the text called "issue + 1").
- **Cause**: the text was written from Lending Club's 150-day rule, the code from the data; nothing compared them.
- **Fix**: checked against the data on 2026-11-23, using the months between the last payment and the snapshot (2019-03) for loans still open: "In Grace Period" 0 to 1 months, "Late (16-30 days)" mostly 1, "Late (31-120 days)" 2 to 4 (3,938 loans at 4, only 17 at 5), "Default" (121+ days, not yet charged off) only 40 loans. Loans leave the late states at about 5 months after the last payment, so `last_pymnt_d` + 5 is the supported rule. Text corrected; numbers in the audit and in [D-040](decisions.md#d-040) to [D-042](decisions.md#d-042) were computed with the notebook's rule and do not change.
- **Prevention**: the rule is implemented once, in the simulator, with unit tests that state it explicitly; the documentation points to that code.

<a id="e-014"></a>
### E-014 `dti = 999` proposed as "unknown" without looking at the income of those rows

Date: 2026-11-23 · Step: 2.1 · Severity: minor (caught before any code was written)

- **Symptom**: the audit (section 5) proposed turning `dti = 999` into missing, and it was repeated as the example of a cleaning rule. Checking the related columns (`annual_inc = 0`) showed that the 135 loans with `dti = 999` have annual incomes of only 15 to 3,600 dollars: 999 is a cap on an enormous ratio caused by an implausible income, not a code for "unknown".
- **Cause**: the proposal was based on the value alone, without checking the columns it is computed from.
- **Fix**: under the cleaning boundary ([D-051](decisions.md#d-051)), cleaning keeps `dti = 999` and `dti = -1` as they are; validation flags them and feature engineering (step 2.4) decides. The same check showed that all 1,667 loans with `annual_inc = 0` are joint applications with `annual_inc_joint` filled and, in 1,659 of them, `dti` empty (division by zero income): a real value, not a code.
- **Prevention**: a value is treated as a code only if Lending Club's documentation says so; otherwise it is a validation rule. Every rule about a derived column is checked against the columns it is derived from.

<a id="e-015"></a>
### E-015 Publishing every delivery took almost 6 minutes

Date: 2026-11-23 · Step: 2.1 · Severity: minor

- **Symptom**: the first version of the simulator took 5 min 40 s to publish the 284 deliveries (2007-06 to 2019-03).
- **Cause**: Python's `gzip` compresses at level 9 by default. Measured on the largest month (2016-03, 36.5 MB of CSV): level 9 takes 10 s for 8.4 MB, level 6 takes 1.1 s for 8.8 MB.
- **Fix**: level 6 (`GZIP_LEVEL` in `simulator/io.py`). Full publication: 60 s.
- **Prevention**: measure before optimising; the measurement is recorded next to the constant.

<a id="e-016"></a>
### E-016 Splitting the whole snapshot by month at once ran out of memory

Date: 2026-11-23 · Step: 2.1 · Severity: minor

- **Symptom**: a version that split the prepared snapshot into all monthly deliveries in one `group_by` was killed by the kernel for lack of memory (15 GB machine).
- **Cause**: it held the full table (2.26 million rows, 151 text columns) plus a copy split into 284 pieces.
- **Fix**: the prepared snapshot is cached as Parquet and read lazily; each delivery reads only its month.
- **Prevention**: the data test (T1.12) publishes the full file on every run of `make test-data`, so a change that brings the problem back is seen at once.

<a id="e-017"></a>
### E-017 The data tests folder was ignored by git

Date: 2026-11-23 · Step: 2.1 · Severity: minor (caught before pushing)

- **Symptom**: after committing the simulator, `tests/data/` was missing from the commit.
- **Cause**: `.gitignore` had `data/`, which matches a folder called `data` at any depth, not only the top-level data folder.
- **Fix**: `/data/` (anchored to the repository root).
- **Prevention**: `git status` is checked after every commit for files that should be there; the anchored pattern makes the intent explicit.

<a id="e-018"></a>
### E-018 polars reads a row with too few fields as nulls instead of failing

Date: 2026-11-23 · Step: 2.1 · Severity: major (caught by test T3.5 before any real load)

- **Symptom**: test T3.5 appends a truncated row (`4,this row has too few fields`) to a delivery and expects the load to fail. It loaded: polars `read_csv` filled the missing 107 fields with nulls. A row with too many fields does fail.
- **Cause**: lenient default of polars for short rows; there is no option to make it strict.
- **Fix**: ingestion reads deliveries with `read_delivery` (standard `csv` module, `strict=True`): the header must equal the contract and every record must have exactly that many fields, or the load stops naming the record. The rest of the pipeline keeps polars.
- **Prevention**: test T3.5 (now expects `DeliveryError`, "record 5 has 2 fields"). Lesson: "fail fast" must be checked, not assumed, for every library at a boundary.

<a id="e-019"></a>
### E-019 Column `desc` is a reserved word in SQL

Date: 2026-11-23 · Step: 2.1 · Severity: minor

- **Symptom**: the raw-tables migration failed with `syntax error at or near "desc"`.
- **Cause**: `desc` (the loan description) is a reserved word (`ORDER BY ... DESC`).
- **Fix**: quoted as `"desc"` in the migrations. Python code composes every name with `psycopg.sql.Identifier`, which always quotes, so it was not affected. dbmate runs each migration in a transaction, so the failed one left nothing behind.
- **Prevention**: test T3.1 applies every migration on an empty database in CI.

<a id="e-020"></a>
### E-020 Required columns taken from the whole file, not from the past

Date: 2026-11-23 · Step: 2.2 · Severity: major (caught before implementation)

- **Symptom**: the first version of rules R4.1 and R4.2 (approved as group 4) listed the columns that "never came empty", measured on 2007 to 2018. A team at 2013-12 could not have known that: 4 columns complete through 2013 get empty values later (`num_rev_accts` 2015-10, `inq_last_6mths` 2016-01, `zip_code` 2017-01, one row each; `last_credit_pull_d` from 2014-08, 53 sporadic rows).
- **Cause**: the same mistake as with the allowed values ([D-056](decisions.md#d-056), option B): using knowledge of the file's future to define the contract.
- **Fix**: found while implementing, before any code was merged: required columns come only from the history up to 2013-12 (complete through 2013, required from the month after their last gap); the 3 single rows became reviewed exceptions and `last_credit_pull_d` the dated change C9.
- **Prevention**: test T4.16 runs the base contract alone over every real delivery and checks that it stops exactly at the months of the recorded changes, so a rule built from future data shows up as an unexplained stop. Every threshold chosen from data now says which months it was measured on.

<a id="e-021"></a>
### E-021 Catalogue months of R2.13 written from a guess, not measured

Date: 2026-11-23 · Step: 2.2 · Severity: minor

- **Symptom**: the catalogue said R2.13 (rate above every rate seen) fires in 2015 at 28.99% and in 2016 at 30.99%. The full load showed 2015-05 (26.77%), 2016-04 (29.96%) and 2016-05 (30.99%), plus 18 months of the history as rates rose.
- **Cause**: the months were inferred from the yearly maximum rates instead of being measured with the rule itself.
- **Fix**: catalogue corrected with the measured months.
- **Prevention**: test T4.15 checks every number of the catalogue against the full real load, so a number written from a guess fails.

<a id="e-022"></a>
### E-022 First training set counted with outcomes known only after T0

Date: 2026-11-23 · Step: 2.3 · Severity: minor

- **Symptom**: test T5.13 expected the counts of the audit and of [D-041](decisions.md#d-041)/[D-042](decisions.md#d-042) at T0 = 2014-01: 12,078 matured loans, train 7,745, validation 4,333 with 432 defaults, 2,230 old-policy loans. The version built from clean at T0 has 12,057: train 7,733 (1,019 defaults), validation 4,324 (429 defaults), 2,226 old-policy loans and 25 matured loans with no outcome yet.
- **Cause**: the audit counted matured loans with their final status in the 2019-03 snapshot. 25 of them were resolved after T0, between 2014-02 and 2016-01 (21 of the current policy, 9 of them defaults; 4 of the old policy), so at T0 nobody could know their label. The same mistake as [E-020](#e-020): a figure computed with knowledge of the file's future.
- **Fix**: T5.13 checks the counts known at T0 and reconciles them with the audit: the 21 and 4 loans are found in the later deliveries and added back give 12,078 and 2,230. The decisions keep their text; the numbers of the first model are those of technical.md, step 2.3. The difference does not change [D-041](decisions.md#d-041) (still enough defaults for the first model).
- **Prevention**: every count of a training set comes from a version built at its cutoff (T5.13, T5.14), never from the whole file.

<a id="e-023"></a>
### E-023 Notebooks workflow failed deep in the notebook when the Kaggle secret was missing

Date: 2026-11-23 · Step: 2.4 · Severity: minor

- **Symptom**: the first run of the Notebooks workflow ([D-065](decisions.md#d-065)), on PR #5, failed in cell 3 of the audit notebook with `CalledProcessError` from `kaggle datasets metadata`. The log does not say why.
- **Cause**: the repository secret `KAGGLE_API_TOKEN` was not created yet, so the job ran with an empty token. Nothing checked it before the notebook started.
- **Fix**: a first step in the workflow stops the job with a clear error when the secret is empty. The secret is added by the repository owner in the GitHub settings.
- **Prevention**: the same check stops every later run at the first step with the message, so a missing or deleted secret is seen at once. Since [E-026](#e-026) the message names both places where the secret must exist.

<a id="e-024"></a>
### E-024 The audit figure came out different on GitHub

Date: 2026-11-23 · Step: 2.4 · Severity: minor

- **Symptom**: the first full run of the Notebooks workflow ([D-065](decisions.md#d-065)) on GitHub executed the notebook without error and every table matched, but `reports/data_audit/loans_per_month.png` changed from 58,213 to 49,354 bytes; decoded, 38,719 pixels differed, spread over the whole plot.
- **Cause**: the cloud machine where the figure was made has a system-wide `/etc/matplotlib/matplotlibrc` that sets the font to Inter (plus `figure.dpi` and text hinting). matplotlib reads it silently, so the committed figure used Inter while GitHub, without that file, used matplotlib's own DejaVu Sans. The figure depended on the machine's settings, not only on the code and the locked versions. Found by printing the GitHub image in the job log: same plot, different font. On the way, comparing pixels instead of bytes was tried and failed for the same reason.
- **Fix**: the notebook calls `matplotlib.rcdefaults()` right after choosing the backend, so it ignores any machine settings. The figure was made again: the new file is byte-identical to the one GitHub produced. Independently, the PNG figures were left out of the comparison (`git diff --exit-code -- reports/data_audit ':(exclude)*.png'`): a figure only draws a table that is still compared, so a changed number is still caught, and a figure check is more likely to fail for reasons that are not errors. A failed run uploads its outputs as a workflow artifact, kept 14 days.
- **Prevention**: `rcdefaults()` makes every figure of the notebook independent of the machine. Every number shown in a figure is also written to a table in `reports/data_audit`, which is compared.

<a id="e-025"></a>
### E-025 PR blocked: a required CI check was renamed

Date: 2026-11-23 · Step: 2.4 · Severity: minor

- **Symptom**: with every check of PR #5 green, GitHub still showed it as blocked.
- **Cause**: the `protect-main` ruleset ([D-037](decisions.md#d-037)) requires checks by their job name. [D-064](decisions.md#d-064) renamed the job `integration (image + Postgres)` to `integration (image + Postgres, coverage)`, so the required check never reported and GitHub waited for it.
- **Fix**: the job keeps its original name; the coverage steps stay inside it.
- **Prevention**: a comment above each required job in `ci.yml` says that its name is required by the ruleset and must not change without changing the ruleset too.

<a id="e-026"></a>
### E-026 Notebooks check failed on a Dependabot PR: the Kaggle secret was empty

Date: 2026-11-23 · Step: 2.4 · Severity: minor

- **Symptom**: on Dependabot PR #4 (`psycopg` floor), the `Notebooks` workflow stopped at the [E-023](#e-023) guard: `KAGGLE_API_TOKEN` was empty, although the repository secret existed.
- **Cause**: GitHub gives workflows started by Dependabot only the secrets stored as **Dependabot secrets**, never the Actions secrets, so a malicious dependency update cannot read them.
- **Fix**: `KAGGLE_API_TOKEN` was added also as a Dependabot secret (Settings > Secrets and variables > Dependabot). PR #4 was then green and merged.
- **Prevention**: the guard message, `docs/technical.md` and [D-065](decisions.md#d-065) say that the secret must exist in both places.

<a id="e-027"></a>
### E-027 apt could not install `libgomp1` in the image build on the cloud machine

Date: 2026-11-24 · Step: 3.2 · Severity: minor

- **Symptom**: building the images on the cloud machine, `apt-get update` failed: first `405 Method Not Allowed`, then `403 Forbidden`, then `Could not load certificates from /run/secrets/extra_ca ... Permission denied`.
- **Cause**: three things in a row. The machine's proxy only tunnels HTTPS, and Debian's sources use plain HTTP; `deb.debian.org` was not on the machine's list of allowed hosts; and apt downloads as its own unprivileged user `_apt`, which cannot read a build secret mounted with the default mode (readable by root only).
- **Fix**: `deb.debian.org` added to the allowed hosts of the cloud environment. In the Dockerfile, only when the `extra_ca` secret is present ([E-008](#e-008)), apt goes over HTTPS through the proxy with that CA, the secret is mounted with mode `0444` at `/run/extra_ca.pem` (outside `/run/secrets`: this step stays in the history of the shipped images, which B5 scans for secret words, and the CA is a public certificate), and the sources are restored to HTTP afterwards. Without the secret (CI, a normal PC) the step is the plain `apt-get install`.
- **Prevention**: the comment in the Dockerfile explains the three parts.

<a id="e-028"></a>
### E-028 The image size measured by B5 depends on how Docker stores images

Date: 2026-11-24 · Step: 3.2 · Severity: moderate

- **Symptom**: the first `serve` image measured 973 MB with `docker image inspect --format {{.Size}}` (the measure of B5), above its 800 MB budget ([D-078](decisions.md#d-078)), although its layers add up to 752 MB.
- **Cause**: Docker reports `Size` differently by image store. With the containerd image store (the default of new Docker installs, used on the cloud machine) it adds the compressed layers to the unpacked ones; with the classic store it is the unpacked size only. The same image gives two numbers, so a budget can pass in one place and fail in another. The 466 MB of the F2 image ([D-052](decisions.md#d-052)) was measured the first way: its layers add up to 356 MB.
- **Fix**: B5 now measures the unpacked size as the sum of the image's layers (`docker history`), the same on every machine (changed on 2026-11-24). Measured that way: `serve` 752 MB, `train` 1,229 MB, the F2 image 356 MB.
- **Prevention**: B5 states which size it measures and why.

<a id="e-029"></a>
### E-029 The probability overflowed for an extreme input

Date: 2026-11-24 · Step: 3.2 · Severity: minor

- **Symptom**: T7.2 failed while it was being written: a row with extreme values (an interest rate of 500%) gave a NumPy overflow warning, which the test settings turn into an error.
- **Cause**: the logistic function was written as `1 / (1 + exp(-x))`; for a very negative `x`, `exp(-x)` overflows.
- **Fix**: `scipy.special.expit`, which computes the same function without overflow.
- **Prevention**: T7.2 keeps the extreme row; warnings stay errors in the test settings.

<a id="e-030"></a>
### E-030 The bootstrap of the LGD gave intervals of zero width

Date: 2026-11-24 · Step: 3.2 · Severity: moderate

- **Symptom**: comparing two LGD models gave intervals with the low and high ends equal, so any difference, however small, looked certain.
- **Cause**: the paired bootstrap stratifies by the label, so each resample keeps the number of defaults ([D-075](decisions.md#d-075)). The LGD label is continuous: every value was its own stratum, so every resample was the original sample.
- **Fix**: the resample is stratified only when the label is 0 or 1; the LGD is drawn plainly.
- **Prevention**: T12.3 checks that the baseline wins on pure noise, which fails if the intervals collapse.

<a id="e-031"></a>
### E-031 The logistic regression gave wrong signs on the real data

Date: 2026-11-24 · Step: 3.2 · Severity: moderate

- **Symptom**: at T0 the coefficients of `pub_rec` and of the credit history had the opposite sign to [D-080](decisions.md#d-080), so the signs rule would block every promotion.
- **Cause**: most likely overlap with other features (the grade, FICO, the number of accounts) and little own signal on 7,733 loans, so their coefficients fall on either side of zero depending on the sample.
- **Fix**: [D-092](decisions.md#d-092): the feature with the worst wrong sign is removed and the model refitted, until every sign holds. At T0 both features were removed.
- **Prevention**: the removed features are logged in the run; T9.4 keeps checking the signs.

<a id="e-032"></a>
### E-032 The segment rule blocked a promotion over a tiny calibration difference

Date: 2026-11-24 · Step: 3.3 · Severity: moderate

- **Symptom**: the logistic regression beat the baseline clearly overall, yet was rejected because one quarter's calibration error was worse by less than one point, with an interval entirely below zero.
- **Cause**: with enough loans, a paired bootstrap finds even a negligible difference "clear". The rule of [D-081](decisions.md#d-081) had no notion of a difference too small to matter.
- **Fix**: [D-093](decisions.md#d-093): a segment blocks only if it is clearly worse by more than a margin (PD: 0.01 of AUC and of calibration error; LGD: 0.02 of calibration error).
- **Prevention**: T9.3 has a case clearly worse but within the margin, which passes.

<a id="e-033"></a>
### E-033 A registry test failed for the wrong reason

Date: 2026-11-24 · Step: 3.4 · Severity: minor

- **Symptom**: in T11.1, the challenger built to fail only the segment rule also failed the noise rule.
- **Cause**: on 6,000 made-up loans (about 290 defaults in validation) even the sound logistic regression did not beat the grade baseline by more than the noise, so no challenger could fail exactly one rule.
- **Fix**: the registry tests use 20,000 made-up loans (about 970 defaults in validation). Each challenger now fails exactly its rule. What the tests check is unchanged.
- **Prevention**: the fixture says why it needs that size.

<a id="e-034"></a>
### E-034 `make lint` failed: the lock file was out of step

Date: 2026-11-24 · Step: 3.2 · Severity: minor

- **Symptom**: `uv lock --check` failed although no dependency had changed.
- **Cause**: `default-groups = ["dev", "train"]` was added to `pyproject.toml` and the lock was not regenerated; uv records the default groups in the lock.
- **Fix**: `uv lock`, which only added that line.
- **Prevention**: `make lint` (and CI) runs `uv lock --check`, which caught it.

<a id="e-035"></a>
### E-035 The unit tests failed inside the test image: LightGBM could not load

Date: 2026-11-24 · Step: 3.2 · Severity: minor

- **Symptom**: `make test-image` failed while collecting the training tests: `OSError: libgomp.so.1: cannot open shared object file`.
- **Cause**: the `test` stage was built on the builder, which has the Python packages but not the OpenMP runtime; only the `runtime` base installs `libgomp1` ([E-027](#e-027)).
- **Fix**: the dependencies of the test image are installed in a `builder-test` stage and copied onto the `runtime` base, so the tests run with the same system libraries as the shipped images.
- **Prevention**: `make test-image` (also in CI) runs every unit test, LightGBM included, inside that image.

<a id="e-036"></a>
### E-036 A logged LGD metric fell outside its own interval

Date: 2026-11-24 · Step: 3.2 · Severity: minor

- **Symptom**: after [D-094](decisions.md#d-094), T8.3 failed: an LGD run logged a calibration error of 0.0000 with an interval of [0.0003, ...], so the value was below its own interval.
- **Cause**: two things. The level correction is fitted on validation, so the calibration error of the corrected model on validation is zero by construction and says nothing. And the calibration error is an absolute value, bounded at zero: when it is near zero, every bootstrap resample is above it, so a percentile interval can leave it out.
- **Fix**: the calibration error of each LGD run is now cross-fitted, as [D-076](decisions.md#d-076) does for the PD's Platt scaling: the correction is fitted on four fifths of validation and judged on the other fifth, five times. And `interval` widens the interval to hold the value when a metric bounded at zero sits below every resample.
- **Prevention**: T8.3 keeps checking that every logged value lies inside its interval.

<a id="e-037"></a>
### E-037 Unit tests with a local MLflow store failed on a SQLAlchemy warning

Date: 2026-11-24 · Step: 4.1 · Severity: minor

- **Symptom**: the first unit test of T16.3 failed with `SADeprecationWarning: The noload loader strategy is deprecated`.
- **Cause**: the unit tests of T16 run MLflow on a local SQLite store (no Docker). MLflow's store uses a SQLAlchemy loader deprecated in SQLAlchemy 2.1, and the project turns every warning into an error (`filterwarnings = ["error"]`).
- **Fix**: that one warning is ignored in `tests/unit/test_flows.py` only, with the reason next to it. It is MLflow's code, not ours; every other warning still fails.
- **Prevention**: the ignore names the exact message and category, so a different warning, or this one from our own code, still fails.

<a id="e-038"></a>
### E-038 A run sent through the Prefect server failed before starting: its parameter could not be read

Date: 2026-11-24 · Step: 4.1 · Severity: minor

- **Symptom**: T16.10 failed: the run sent through the deployment ended at once with `Validation of flow parameters failed with error: cannot specify both default and default_factory`. The same flow called in process worked.
- **Cause**: the folders of the flow were a frozen dataclass. In process the object is passed as it is; through the server it arrives as JSON and Prefect must rebuild it, which failed for that dataclass.
- **Fix**: `Paths` is a frozen pydantic model, which Prefect rebuilds from JSON natively.
- **Prevention**: T16.10 sends a real run through the server, with a parameter given as JSON.

<a id="e-039"></a>
### E-039 The first flow imported the simulator, against D-043

Date: 2026-11-24 · Step: 4.1 · Severity: moderate

- **Symptom**: the full unit suite failed T1.11, "system code never touches the simulator", after the flow was written.
- **Cause**: the flow had a `publish` task that called the simulator. [D-043](decisions.md#d-043) keeps the simulated world (the only code that opens the 2019 file) apart from the system.
- **Fix**: [D-105](decisions.md#d-105): publishing is not a task of the system's flow; the simulator runs before it. The flow starts from the deliveries that have arrived.
- **Prevention**: T1.11 did its job. New system modules are covered by it automatically, because it scans the whole installed package.

<a id="e-040"></a>
### E-040 T16.8 expected raw unchanged after a failed validation

Date: 2026-11-24 · Step: 4.1 · Severity: minor

- **Symptom**: T16.8 failed: after the flow stopped on a critical validation failure, `raw.listings` and `raw.outcomes` had the rows of the bad month.
- **Cause**: an error in the test, not in the system. By design ([D-044](decisions.md#d-044)) raw keeps every delivery as it came; validation runs between raw and clean and stops the bad month there.
- **Fix**: T16.8 compares everything except raw: clean, the training sets, the runs, the registered versions and the champions must be unchanged, and clean must have no row of the bad month.
- **Prevention**: recorded in the change history of the test catalogue.

<a id="e-041"></a>
### E-041 The unit tests failed inside the test image: Prefect could not create its home folder

Date: 2026-11-24 · Step: 4.1 · Severity: minor

- **Symptom**: `make test-image` failed while collecting `tests/unit/test_flows.py`: `UserWarning: Failed to create the Prefect home directory at /nonexistent/.prefect`, an error because every warning is one.
- **Cause**: Prefect creates its settings folder (`~/.prefect`) when it is imported. The image users (`nobody` in the test image, `app` in the others) have no home folder.
- **Fix**: `PREFECT_HOME=/tmp/prefect` in the `test` and `train` stages of the Dockerfile, so every container of the image has it, inside compose or not.
- **Prevention**: `make test-image` (also in CI) imports Prefect as the image user.

<a id="e-042"></a>
### E-042 The alert of a failed flow did not name the failed task

Date: 2026-11-24 · Step: 4.1 · Severity: minor

- **Symptom**: in T17.2 the `flow_failed` alert had `task = None`, although the `load` task had failed and the Prefect UI showed it failed.
- **Cause**: Prefect 3 sends task states to the server as events, which the server records a moment later. The `on_failure` hook of the flow runs right after the flow fails and asked the server for the task runs before the failed state of `load` was recorded.
- **Fix**: `flows.failed_tasks` asks again every half second, for up to 15 seconds, until it sees a failed task. A flow that failed before any task waits it out and records the alert without a task.
- **Prevention**: T17.2 checks the task in the alert on a real (temporary) Prefect server, and T17.7 on the server of docker compose.

<a id="e-043"></a>
### E-043 The FastAPI test client failed to import: Starlette asks for a new HTTP client

Date: 2026-11-24 · Step: 5.1 · Severity: minor

- **Symptom**: collecting `tests/unit/test_api.py` failed: `StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated; install httpx2 instead`, an error because every warning is one.
- **Cause**: Starlette 1.10 (in `uv.lock` through FastAPI) now prefers a new client package, `httpx2`, for its test client; `httpx` still works.
- **Fix**: `httpx` (already in the lock through Prefect) in the `dev` group, and this one warning ignored by its exact message in the pytest settings. Adding a new, unreviewed package to the lock was not done in this pull request.
- **Prevention**: the ignore names the message only, so any other warning still fails; it is revisited when the lock moves to `httpx2`.

<a id="e-044"></a>
### E-044 The load test missed the latency objective: 31 ms of work for a single loan

Date: 2026-11-24 · Step: 5.1 · Severity: major

- **Symptom**: T18.13 (20 clients without pause) gave p95 1,625 ms; one process answered about 14 requests a second.
- **Cause**: two. (1) Scoring one loan took 31 ms: `Prepare.transform` and `cleaning.convert` call polars once per column (about 100 calls for one row), and the PD's model matrix was built three times (PD, explanation, and the LGD's own). (2) The measuring clients ran in the same Python process as the server ([E-045](#e-045)).
- **Fix**: `Prepare.transform` computes the numeric and gap columns in one polars call and the categories in numpy; `cleaning.convert` computes every mask in one call; the API builds the PD's matrix once and passes it to the PD and its explanation (`x` argument). Same values to the last bit (every model test unchanged and green). The LGD's linear model sums row by row, like the PD, so a loan gets exactly the same LGD alone or in a batch (T18.4). 12 ms of work a loan, 70 answers a second for one process. With 20 clients always waiting the p95 was still 364 ms: that test measured saturation, so it was changed to an open load ([D-122](decisions.md#d-122)).
- **Prevention**: T18.13 runs in every CI and fails above 200 ms; it prints the capacity, recorded in technical.md.

<a id="e-045"></a>
### E-045 The first load test measured its own clients as much as the API

Date: 2026-11-24 · Step: 5.1 · Severity: minor

- **Symptom**: the first T18.13 served the API with uvicorn in a thread of the test process: 14 answers a second, against 70 once separated.
- **Cause**: Python runs one thread at a time per process (the GIL). The 20 client threads and the server shared it, so the clients' own work counted as the API's latency.
- **Fix**: T18.13 starts the API in a process of its own (`python -m credit_risk.api --port N`), as in compose.
- **Prevention**: the test's docstring says why; a load test never shares a process with what it measures.

<a id="e-046"></a>
### E-046 The real-month test sent listings without their empty columns

Date: 2026-11-24 · Step: 5.1 · Severity: minor

- **Symptom**: T18.15 got 13,786 of 15,269 loans of 2014-02 refused: `mths_since_last_delinq: Field required`.
- **Cause**: an error in the test, not in the API: it dropped the empty columns of each row before sending, and the columns the model reads must be present even when empty ([D-116](decisions.md#d-116)).
- **Fix**: the test sends every column of the delivery, empty ones as null, as the replayer will.
- **Prevention**: the replayer (second pull request) sends delivery rows as they are; T18.15 shows that a whole real month passes with no refusal.

<a id="e-047"></a>
### E-047 The clock story expected several batches a month with batches of 40; a made-up month has 15 listings

Date: 2026-11-25 · Step: 4.2 (in F5) · Severity: minor

- **Symptom**: T21.2 failed on `len(batches) > len(INVESTED)`: five months, five batches of 15 listings each.
- **Cause**: an error in the test: the batch size of the story (40) was chosen without looking at the size of a month of `tests/synthetic_source.py`, about 15 listings.
- **Fix**: batches of 4 in the story, so that every month takes four requests and the batching of the replayer is exercised.
- **Prevention**: the constant's comment states the size of a made-up month.

<a id="e-048"></a>
### E-048 The API in compose could not load its champions: the MLflow server refused its Host name

Date: 2026-11-25 · Step: 5.2 · Severity: major

- **Symptom**: the first run of the new smoke test ([D-134](decisions.md#d-134)) never got `/health` 200. The API logged `no champion: pd None, lgd None` although the champions were registered; the MLflow server logged `Rejected request with invalid Host header: mlflow:5000` and answered 403.
- **Cause**: MLflow 3.x protects its server against DNS rebinding: it answers only the Host names it allows, by default localhost and private IP addresses. The services of compose (the API, the worker of the monthly flow and the clock) call it by its compose name, `mlflow:5000`, which is neither. Every test of the API, the flows and the clock calls MLflow from the host through `localhost`, so none could see it; the healthcheck of the API in compose is liveness only (`/health/live`), so `make up` showed everything healthy.
- **Fix**: `MLFLOW_SERVER_ALLOWED_HOSTS` in the `mlflow` service of compose lists localhost, 127.0.0.1 and `mlflow`, with any port.
- **Prevention**: the smoke test runs the API of compose against the MLflow server of compose, on every pull request (T22.3) and after every publication. F7 sets the allowed hosts of the server in AWS.

<a id="e-049"></a>
### E-049 The unit tests of delivery failed inside the test image: `ci/` and the workflows were not in it

Date: 2026-11-25 · Step: 5.2 · Severity: minor

- **Symptom**: `make test-image` stopped at collection: `ModuleNotFoundError: No module named 'ci'` in `tests/unit/test_release.py` and `tests/unit/test_workflows.py`; on the machine they passed.
- **Cause**: the build context lets in only what the Dockerfile needs (`.dockerignore`), and `ci/` and `.github/workflows/` were new.
- **Fix**: both enter the context and are copied into the test stage only, as `docs/tests.md` for B6; serve and train still carry neither.
- **Prevention**: `make check` runs the unit tests inside the image, as CI does; this is how it was caught before the pull request.

<a id="e-050"></a>
### E-050 The smoke test, run inside pytest, left MLflow pointing to its own server, and the tracking tests after it failed

Date: 2026-11-25 · Step: 5.2 · Severity: minor

- **Symptom**: in `make check`, every test of `tests/integration/test_tracking.py` failed with `Connection refused` on `127.0.0.1` and a port that was not the one of `.env`; alone, they passed.
- **Cause**: T22.3 called the smoke test as a function. To register its champions it sets the address of MLflow (`mlflow.set_tracking_uri`) to the server it starts; MLflow keeps it in a global of the process, so after the smoke test had removed that server, the next tests of the same pytest process still called it.
- **Fix**: T22.3 runs the smoke test as `ci/publish.py` does, in a process of its own (`python -m tests.smoke`), and reads its exit code and messages.
- **Prevention**: the module's docstring says why it must run in its own process.

<a id="e-051"></a>
### E-051 In CI, moving `main` gave a new digest: the registry tool wrapped the image in a new index

Date: 2026-11-25 · Step: 5.2 · Severity: moderate

- **Symptom**: the rehearsal of the publication (T22.4) passed on the cloud machine and failed in GitHub Actions: `localhost:…/credit-risk-serve:main does not point to sha256:51eb…`. The check of `ci/publish.py` refused to finish a publication whose `main` was not the image smoke tested.
- **Cause**: `main` is put on the image with `docker buildx imagetools create`, in the registry. Given a single plain image manifest, that command does not copy it: it writes a new index (a list of manifests) that contains it, with a digest of its own. On the cloud machine Docker keeps images in the containerd store and pushes an index already, which the command copies as it is; the runners of GitHub use the classic store, which pushes a plain manifest. Checked by hand against a local registry: a plain manifest gets a new digest by default and keeps its digest with `--prefer-index=false`; an index keeps it either way.
- **Fix**: `--prefer-index=false`, a carbon copy in both cases.
- **Prevention**: this is why the rehearsal runs on every pull request: it failed in the pull request, not on main. The check that the moved tag has the digest tested stays.

<a id="e-052"></a>
### E-052 The integration job ran past its 25 minute limit and GitHub cancelled it, with every test passed

Date: 2026-11-25 · Step: 5.2 · Severity: minor

- **Symptom**: the job `integration` of the pull request ended as `cancelled` ("The operation was canceled") at 25 minutes, after all its tests had passed (110 integration, 2 destructive), while it wrote the coverage summary.
- **Cause**: `timeout-minutes: 25`, set in F3, left a few minutes of margin; the smoke test and the rehearsal of the publication (T22.3, T22.4) add about 4 minutes on the runners of GitHub, which are slower than the cloud machine (the integration tests took 14 minutes).
- **Fix**: the limit is now 35 minutes. The job was not split into parallel ones (2026-11-25), to keep a single build ([D-133](decisions.md#d-133)) and a single coverage ([D-064](decisions.md#d-064)).
- **Prevention**: the limit's comment says what fills it; a limit hit with green tests shows as cancelled, not failed, and is read in the job's log.

<a id="e-053"></a>
### E-053 A log test failed at random on main: a random request id contained the word it looked for

Date: 2026-11-25 · Step: 5.1 (found in 5.2) · Severity: minor

- **Symptom**: on the run of main after the merge of the third pull request of F5, the job `tests` failed in T18.12 (`test_one_json_line_per_request_without_keys_or_bodies`): `assert 'bad' not in ...`. The word was inside the request id `33a0f2fa-19a0-4bad-8d4e-f461dffd472a`. The same code had passed on the pull request. As `publish` needs the four jobs, nothing was published on that run, and `main` stayed where it was.
- **Cause**: the test sends a loan with `term="bad"` and checks that the text never reaches the log. Each request id is a random UUID written in hexadecimal, and b, a and d are hexadecimal digits, so an id can hold "bad" by chance: about 0.7% of ids, and with four requests in the test about one run in 35. The API logged nothing it should not; the test was flaky.
- **Fix**: the value is now `term="sixty months please"`, which has letters that are not hexadecimal and spaces, so no id can contain it. The test checks the same thing.
- **Prevention**: the values a test looks for in a log are never short words made of hexadecimal letters; the comment in the test says why. No other test of the repository looks for such a word.

<a id="e-054"></a>
### E-054 The first publication was stopped by Trivy: two new HIGH findings in the Debian base image

Date: 2026-11-25 · Step: 5.2 · Severity: minor

- **Symptom**: on the run of main after the merge of #15, every test passed and the job `publish` stopped at its Trivy step: `credit-risk:serve (debian 13.7) Total: 4 (HIGH: 4)`. Nothing was pushed to GHCR and no tag moved.
- **Cause**: two findings published after the weekly scan of Monday, both in OS packages of the official base image, none in our code or our Python packages: CVE-2026-107494 (OpenSSL, denial of service of a QUIC server; no fix in Debian yet) and CVE-2026-124851 (zstd, information disclosure; fixed in Debian, not yet in the official Python image). Scanned again on the cloud machine: serve and train show the same two and nothing else, also with the newest base image.
- **Fix**: the base image moves to its digest of 2026-11-24 (Debian 13.8, OpenSSL 3.5.9), and the two findings enter `.trivyignore.yaml` with reason and expiry as [D-029](decisions.md#d-029) and [D-038](decisions.md#d-038) say ([D-038](decisions.md#d-038) is kept, 2026-11-25, now that the images are public, as nothing is deployed until F7): OpenSSL until 2026-12-22, zstd until 2026-12-06 (short on purpose). Neither is reachable: nothing speaks QUIC, nothing loads libzstd.
- **Prevention**: none needed; this is the brake of [D-135](decisions.md#d-135) doing its job. New findings appear any day, so a publication can stop for a reason that did not exist when the pull request passed; the expiries force a review.

<a id="e-055"></a>
### E-055 The smoke test of the first real publication could not start Postgres: the fresh machine of the publish job had never pulled it

Date: 2026-11-25 · Step: 5.2 · Severity: moderate

- **Symptom**: on the run of main after the merge of #16, Trivy passed and `ci/publish.py` pushed `sha-5ae1947` of serve and train and pulled them back by digest, then the smoke test stopped: `No such image: postgres:18.7-trixie@sha256:eb63…`. `main` did not move; the two commit tags stay in GHCR, unchanged, as every commit tag does.
- **Cause**: the smoke test starts its services with `--pull never`, so that it runs the very images pulled by digest and never pulls or builds ours by itself. But it also starts Postgres, which is not ours. On the pull requests it ran in the integration job, where Postgres had been pulled long before (T22.3, T22.4); the publish job runs on a fresh machine of its own, which had never pulled it.
- **Fix**: the smoke test pulls Postgres first (`docker compose pull postgres`, by the digest pinned in compose) and keeps `--pull never` for the rest. Checked on the cloud machine with the Postgres image deleted first: the smoke test pulls it and passes.
- **Prevention**: the comment in `tests/smoke.py` says why. A test cannot repeat a fresh machine cheaply: on the runners of the pull requests Postgres is running for the other integration tests, so its image cannot be removed. This is the first real run of the publish job, the one part the rehearsal could not cover; it stopped safely, before moving `main`.

<a id="e-056"></a>
### E-056 In the demo from the published images, the investor of 2014-02 bought nothing: the clock could not tell the API about the new buy rule

Date: 2026-11-25 · Step: 5.2 · Severity: moderate

- **Symptom**: the stack started from the images of `sha-ff1c554` pulled from GHCR without logging in, empty volumes, `make replay TO=2014-02`. The month 2014-01 trained and promoted PD, LGD and the buy rule; then the investor of 2014-02 sent its 15,269 listings to the API and bought none (`sim.invested`: scored 15,269, bought 0). Every prediction was stored with `rule_version` empty. The log of the clock said `API_URL or API_ADMIN_KEY not set: the API will notice by polling`.
- **Cause**: the clock runs the monthly flow in its own process ([D-107](decisions.md#d-107)), and after a promotion the flow tells the API to reload with the admin key ([D-111](decisions.md#d-111)). In `docker-compose.yml` the worker had that key but the clock did not, so the notice was skipped. The investor of the next month started 10 seconds after the buy rule was promoted, and the API only loaded it by polling 50 seconds later. The integration tests of the clock set the key in the environment of the test process, so they never went through compose.
- **Fix**: the clock service gets `API_ADMIN_KEY`, like the worker. Checked on the cloud machine with the same published images: with the clock recreated, the reload step of the flow, run inside it, reaches the API (`/admin/reload` answers); the investors of 2014-03 and 2014-04 bought 1,526 and 1,651 notes with buy rule 1.
- **Prevention**: T22.6 reads compose: the services that run the monthly flow (worker and clock) have the admin key and no other service has it; a new service of the train image fails the test until someone decides whether it runs the flow. This unit test was chosen over an integration test that would train a model in compose, slower in a job already close to its limit ([E-052](#e-052)); a wrong key already leaves a `reload_failed` alert.

<a id="e-057"></a>
### E-057 The Wilson interval of a cohort with no early default started a hair above zero, which the table refuses

Date: 2026-11-26 · Step: 6.1 · Severity: minor

- **Symptom**: T25.3 failed while being written: `wilson(0, 50)` gave a lower end of `6.9e-18` instead of 0.
- **Cause**: in exact arithmetic the Wilson interval always contains the observed proportion, and at 0 defaults its lower end is exactly 0; in floating point `centre - half` can land a few units of rounding above it. `monitoring.early_warning` checks `ratio_low <= ratio`, so a cohort with no default in its first year (observed ratio 0) would have failed the whole month in the flow.
- **Fix**: the bounds are clamped to contain the observed proportion (`outcomes.wilson`).
- **Prevention**: T25.3 checks both edges (0 of 50 and 50 of 50), and the check in the table stays: an impossible row still fails loudly.

<a id="e-058"></a>
### E-058 Grafana kept sending to a channel that was no longer configured: provisioned contact points stay in its volume

Date: 2026-11-26 · Step: 6.2 · Severity: moderate

- **Symptom**: T32.4 failed: the new warning never reached the receiver within 2 minutes, although the rule fired. Grafana's contact point still pointed at the port of a receiver of an earlier run, which no longer existed.
- **Cause**: `start.sh` wrote the file of contact points only for the channels that were set. Grafana stores what it provisions in its own database (the volume `grafanadata`), and a contact point that disappears from the files is not removed: it stays until a file asks for its deletion. The policy kept routing to it.
- **Fix**: `start.sh` also writes `deleteContactPoints` for every channel that is not set, and with no channel at all resets the notification policy (`resetPolicies`), so Grafana starts with no destination and the alerts are only shown. Checked by starting Grafana with no channel (contact points `[]`, policy back to the default) and by T32.4 and T32.5.
- **Prevention**: T32.5 checks that the contact point holds exactly the channels set; the fixture of T32 starts Grafana again without the webhook at the end, which goes through the deletion every time.

<a id="e-059"></a>
### E-059 The study of the thresholds stopped at its first LGD cutoffs: no matured loan yet, and a temporary table left by the cutoff before

Date: 2026-11-26 · Step: 6.2 · Severity: minor

- **Symptom**: the first run of `calibrate.study` failed in `level_study`: `build_frames` raised "no matured loan" at the cutoff 2011-01; once that was skipped, the next cutoff failed with "relation training_ids already exists".
- **Cause**: the early quarterly cutoffs have no 36-month loan matured yet (the data starts in 2007), which the snapshot refuses, as it should. `build_frames` creates a temporary table that lives until the end of the transaction; on a connection that is not in autocommit, the failed cutoff left the transaction, and its table, open for the next one.
- **Fix**: a cutoff that raises `SnapshotError` is skipped (the first one with matured loans is 2011-07), and each cutoff runs in its own transaction on an autocommit connection (`make calibrate` opens it so).
- **Prevention**: T33.1 and T33.2 run the whole study on the exam's database.

<a id="e-060"></a>
### E-060 Three tests of the clock story failed: a new helper of T31 had the name of one they import

Date: 2026-11-26 · Step: 6.2 · Severity: minor

- **Symptom**: T17.6, T27.2 and T21.4 failed with `AttributeError: 'UUID' object has no attribute 'conninfo'` after T31 was added.
- **Cause**: the helper that reads `ops.task_runs` was named `_task_runs`, the name of the helper imported from `test_flows.py` that asks Prefect for the task runs of a flow run; the new definition replaced the import for the whole module.
- **Fix**: the new helper is `_recorded_runs`. The 17 tests of the story pass.
- **Prevention**: none beyond running the module; a linter does not flag a redefinition of an import used later (it was not unused).

<a id="e-061"></a>
### E-061 The receiver of the delivery test left its socket open, and pytest turned the warning into an error

Date: 2026-11-26 · Step: 6.2 · Severity: minor

- **Symptom**: with every test of T32 passed, the run ended with an error at the teardown of the module: `PytestUnraisableExceptionWarning ... socket.socket ... laddr=('0.0.0.0', ...)`.
- **Cause**: the fixture stopped the receiver with `shutdown()`, which ends its loop but does not close its socket; the project turns warnings into errors.
- **Fix**: `server_close()` after `shutdown()`.
- **Prevention**: warnings stay errors, which is what found it.

<a id="e-062"></a>
### E-062 The study read `sim.clock` to know whether the exam was over; T17.3 caught it

Date: 2026-11-26 · Step: 6.2 · Severity: minor

- **Symptom**: T17.3 failed: `credit_risk/monitoring/calibrate.py` mentions the schema `sim`.
- **Cause**: the command line of the study read the clock to decide whether to write the table of the exam. The system must never touch the clock of the simulated world ([D-043](decisions.md#d-043), [D-107](decisions.md#d-107)).
- **Fix**: it reads the last month monitored (`monitoring.drift`) instead; the test of the exam, which is not system code, still reads the clock.
- **Prevention**: T17.3 itself.

<a id="e-063"></a>
### E-063 In CI, T33.3 failed inside the test image: the summary of the study was not copied into it

Date: 2026-11-26 · Step: 6.2 · Severity: minor

- **Symptom**: the integration job of PR #20 failed at `docker run --rm credit-risk:test`: `FileNotFoundError: /app/reports/thresholds/summary.json`; 308 of 309 unit tests passed. The jobs after it then failed for lack of `coverage.xml` and `.env`.
- **Cause**: the test image copies, one by one, the files outside the package that tests read (the data dictionary, the catalogue). The new summary of the study was not among them; locally the tests run from the repository, where it is.
- **Fix**: the test image also copies `reports/thresholds/summary.json` (Dockerfile and `.dockerignore`). Checked with `make test-image`.
- **Prevention**: `make test-image` is part of `make check`; it was skipped locally because the machine was busy with the exam, which is how this reached CI.

<a id="e-064"></a>
### E-064 The publication of the merge of #20 stopped: the smoke test could not read compose without the two Grafana passwords

Date: 2026-11-26 · Step: 6.2 (found on main) · Severity: moderate

- **Symptom**: on main, after the merge of PR #20, the job `publish (GHCR)` failed: `smoke: FAILED: SmokeError('cannot pull Postgres: error while interpolating services.grafana.environment.GF_SECURITY_ADMIN_PASSWORD: required variable GRAFANA_ADMIN_PASSWORD is missing a value')`. Nothing was published and `main` in the registry stayed on the commit of #19, as [D-134](decisions.md#d-134) intends.
- **Cause**: the smoke test (`tests/smoke.py`, [D-134](decisions.md#d-134)) runs compose with an environment of its own, not `.env`. Compose reads the whole file before starting any service, and 6.2 added two variables it requires (`GRAFANA_ADMIN_PASSWORD`, `GRAFANA_DB_PASSWORD`, written `${...:?}`). The smoke test does not start Grafana, but compose refuses to interpolate the file without them. The publish job runs only on main, so the pull request could not show it.
- **Fix**: the smoke test gives both a placeholder, as it already did for the keys of the worker and the clock. Reproduced with `docker compose config` and the smoke environment alone: it fails without them and passes with them.
- **Prevention**: [T22.7](tests.md#t22-delivery): every variable compose requires (`${NAME:?...}`) is set by the smoke test, so a new required variable fails in the pull request, not on main. Written, it also showed the two API keys of [E-056](#e-056) would have been caught the same way.

<a id="e-065"></a>
### E-065 The exam stopped at 2016-04: the inner search of the LGD scored loans of a term the PD does not cover, and every error was NaN

Date: 2026-11-26 · Step: 6.2 (exam of the thresholds) · Severity: serious

- **Symptom**: the monthly flow of 2016-04 of the exam failed in `train-lgd`: the 50 LightGBM trials ended `failed with value nan` and Optuna raised `ValueError: No trials are completed yet.` The clock stopped there with a `flow_failed` alert.
- **Cause**: the LGD only predicts the terms the PD covers ([D-100](decisions.md#d-100), [D-101](decisions.md#d-101)) and gives null (NaN) for any other term. At 2016-04 the PD covered only 36 months (too few 60-month defaults in its validation, [D-070](decisions.md#d-070)), but the first 60-month loans already had a known LGD inside the inner validation of the LGD (36 of 1,876 rows). The inner search scored every row, so one NaN made each RMSE NaN. The outer comparison already filtered to the covered terms ([D-094](decisions.md#d-094)); the inner search did not. The ridge search hid the same fault: `max` over NaN scores silently kept the first alpha of the grid.
- **Fix**: `train_lgd` scores the inner search (and its early stopping) only on the rows of the covered terms, as validation is scored; training keeps every term, as before. Reproduced on the training set of 2016-04 of the exam: RMSE NaN before, 0.235 on the covered rows after. Every earlier cutoff is unchanged, because the uncovered rows only appear from 2016-04 (earlier they would have failed the same way).
- **Prevention**: [T12.8](tests.md#t12-lgd): made-up data with a term outside the covered ones in the inner validation; it fails on the code before the fix. The exam itself caught it, which is its purpose: the period 2014 to 2018 is the first time 60-month loans enter the LGD before the PD covers them.

<a id="e-066"></a>
### E-066 Starting the exam again from nothing kept the models of the previous exam in MLflow, and its first month failed

Date: 2026-11-26 · Step: 6.2 (exam of the thresholds) · Severity: minor

- **Symptom**: after [E-065](#e-065), `FRESH=1 make exam` failed in its first month: `exam-pd version 9: training set 5e8c517a... not found`.
- **Cause**: `FRESH=1` dropped the database of the exam but not what the exam leaves outside it: the models `exam-*` in the MLflow registry and the folders of `data/exam`. The new run found the champion of the old one, whose training set only existed in the dropped database. The folders were a worse risk: the landing of the old run held months up to 2016-04, which a new run could have loaded early (data from the future).
- **Fix**: `tests/data/exam.py` removes, before a fresh start, the folders `landing`, `validation` and `training_sets`, the models `exam-*` and the runs of the experiments `exam-*` (the experiments stay, emptied, because MLflow does not log into a deleted one). The log stays. The first start at 12:40 had not met it because the prefix was new then.
- **Prevention**: the fresh start is checked by the exam itself: the first month trains version 1 of each model again.

<a id="e-067"></a>
### E-067 Stopping the exam left its API running alone; it wrote ten false `model_load_failed` errors into the exam's database

Date: 2026-11-26 · Step: 6.2 (exam of the thresholds) · Severity: minor

- **Symptom**: from 18:17 UTC, `ops.alerts` of the exam received `model_load_failed` errors every few months: `MlflowException("Failed to download artifacts from path 'model' ...")`, keeping pd 9 and lgd 9. The predictions of the exam itself were right: from 2016-02 they use the new versions (lgd 10 to 12, pd 13 and 14).
- **Cause**: the exam had been stopped with SIGTERM to move it to another way of running (the machine is suspended while the session is idle, so the exam now runs as a task the session follows). SIGTERM ends Python at once, without running the `finally` of `api_process`, so the API of the exam kept running, orphaned, on the exam's database. Its standard error was a pipe whose reader had died: MLflow writes its download progress there, so every reload it attempted failed, and it recorded the failure as an alert.
- **Fix**: the orphans were stopped. `tests/data/exam.py` turns SIGTERM into a normal exit, so the API is stopped with the exam. Checked: SIGTERM to a running exam stops its API within seconds and writes no alert. The ten rows stay in the exam's database as a record; the exam reads only the alerts of monitoring.
- **Prevention**: the check above; the exam is now stopped and resumed only this way.

<a id="e-068"></a>
### E-068 One listing and a whole month gave the new features with a different last digit

Date: 2026-11-28 · Step: 6.2 (engineered features, [D-159](decisions.md#d-159)) · Severity: minor

- **Symptom**: T35.2, written to check that every candidate depends only on its own row, failed while being written: on 2,000 synthetic loans, the instalment computed for each loan alone differed from the one computed for the whole set on 652 loans, in the last binary digit. The payment to income also differed when divided by `annual_inc / 12`.
- **Cause**: polars computes some operations on a whole column with vectorised code and on a single value in another way. `pow` (in the amortisation formula) and dividing a column by a number can then round the last digit differently. The logarithm and dividing one column by another gave the same result both ways. The 30 features of [D-063](decisions.md#d-063) are not affected: the only arithmetic among them is the FICO midpoint, a division by 2, which is exact.
- **Fix**: the instalment is rounded to cents, as Lending Club states it, so both ways give the same value; the ratios over the income are written as `12 * instalment / annual_inc` and `1200 * instalment / annual_inc`, never over `annual_inc / 12`. A first attempt, raising to the power by repeated squaring, still differed and made the expression slow (12 seconds), so it was dropped. Checked bit for bit on two samples of 5,000 loans.
- **Prevention**: T35.2 compares a whole set with every row computed alone, for every candidate; T6.6 already does it for the 30 features. The API scores one listing and training a whole month, so a difference here would be a small training and serving skew.

<a id="e-069"></a>
### E-069 In CI, T35.8 failed inside the test image: `docs/features.md` was not copied into it

Date: 2026-11-28 · Step: 6.2 (engineered features, [D-159](decisions.md#d-159)) · Severity: minor

- **Symptom**: the job `integration (image + Postgres)` of PR #25 ran the unit tests inside the test image and T35.8 failed with `FileNotFoundError: /app/docs/features.md`. Locally it passed, because there the tests run from the repository.
- **Cause**: the same as [E-063](#e-063). The test image receives only the files listed in `.dockerignore` and copied by the `Dockerfile`; T35.8 reads the real document to run the command line on a copy of it, and the new document was in neither list.
- **Fix**: `.dockerignore` lets `docs/features.md` in and the test stage of the `Dockerfile` copies it, with a comment saying which test reads it. It never reaches the images that are shipped.
- **Prevention**: CI itself, which runs the unit tests inside the test image; a file a new test reads fails there before the merge, as here. Kept as the check, since listing every file a test reads in advance would be a second list to keep in step.

<a id="e-070"></a>
### E-070 CI on main after PR #26 was cancelled at the 35-minute limit of the integration job, so the images of #26 were never published

Date: 2026-11-29 · Step: F7, before 7.1 (found in the review of what was left for F7) · Severity: serious

- **Symptom**: the run of CI for the merge of PR #26 into main ([run 46255718615](https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/runs/46255718615)) ended as cancelled: the job `integration (image + Postgres)` was stopped at 35 minutes while the destructive tests were starting, and `publish` was skipped. GHCR kept the images of the commit before. Nobody was told: a cancelled run on main sends no alert, and it was found while reviewing what was left for F7.
- **Cause**: the job had been growing with every phase ([E-052](#e-052) already raised its limit from 25 to 35 minutes). The runs of PR #26 took 23 to 33 minutes; on main the same job is a little slower (the runners vary) and it also saves the images for `publish`. Of the 35 minutes, 10.5 were unit tests run twice more inside the same job (inside the image, and again for the coverage of [D-064](decisions.md#d-064)), work the job `tests` already did.
- **Fix**: [D-174](decisions.md#d-174). The unit tests leave the job: their coverage comes from the job `tests`, joined in a new job `coverage`, and the tests inside the image get their own job `image`. The integration job falls to about 25 minutes (measured: 13 minutes of integration tests in the cloud machine, 18 on the runners of GitHub). The merge of this fix publishes the images of #26 and of the fix.
- **Prevention**: T37.1 keeps the unit tests out of `integration` and the coverage minimums in `coverage`. The limit stays at 35 minutes on purpose: a run that grows past it fails loudly instead of slowing every pull request. Watching the length of the job is part of each F7 pull request.

<a id="e-071"></a>
### E-071 In CI, T37.1 failed inside the test image: the `Makefile` was not copied into it

Date: 2026-11-29 · Step: F7, before 7.1 (PR #27) · Severity: minor

- **Symptom**: the new job `image (unit tests on the installed package)` of PR #27 failed: T37.1 raised `FileNotFoundError: /app/Makefile`. In the cloud machine it passed, because there the tests run from the repository.
- **Cause**: the same as [E-063](#e-063) and [E-069](#e-069). The test image receives only the files `.dockerignore` lets in and the `Dockerfile` copies; T37.1 reads the `Makefile` to check the recipes of `test-integration` and `coverage`, and the `Makefile` was in neither list.
- **Fix**: `.dockerignore` lets the `Makefile` in and the test stage of the `Dockerfile` copies it, with a comment saying which test reads it. It never reaches the images that are shipped. Checked with `make test-image` (332 passed).
- **Prevention**: the job `image` itself, which caught it before the merge, as designed ([D-174](decisions.md#d-174)).

<a id="e-072"></a>
### E-072 `make replay` right after `make up` found no deployment: compose said the clock was ready before it had registered `replay/replay`

Date: 2026-11-29 · Step: 7.1 · Severity: major

- **Symptom**: the first local run of T38.5 stopped at the last command of the README's block `repro`: `make replay TO=2014-01` exited 2 four seconds after `make up`, with `Deployment 'replay/replay' not found!`. Run again a minute later by hand, the same command worked. A new user following the README could hit it on the first try.
- **Cause**: `make up` is `docker compose up -d --wait`, which waits for each service to be healthy. The clock and the worker had no healthcheck, so compose counted them ready as soon as their process started, before they had registered their deployments with the Prefect server (`advance/advance` and `replay/replay`, `monthly/monthly`). After `docker compose down -v` the Prefect database is empty, so the race is there on every fresh system; the end to end run on the made-up world (T38.3) had won it by chance.
- **Fix**: the clock and the worker have a healthcheck that asks the Prefect server for their deployments by name; `make up` now returns only when they can be run. Checked with T38.3 and T38.5 from an empty system.
- **Prevention**: T38.3 in every pull request and T38.5 every week follow the README from an empty system, which is how this was found.

<a id="e-073"></a>
### E-073 In CI, T38.4 failed inside the test image: the README was not copied into it

Date: 2026-11-29 · Step: 7.1 (PR #28) · Severity: minor

- **Symptom**: the job `image (unit tests on the installed package)` of PR #28 failed. T38.4 reads the README's block marked `e2e`, and in the test image there was no `README.md`. In the cloud machine it passed, because there the tests run from the repository.
- **Cause**: the same as [E-063](#e-063), [E-069](#e-069) and [E-071](#e-071). `.dockerignore` lets the README in, because the package build needs it, but the test stage of the `Dockerfile` did not copy it.
- **Fix**: the test stage copies `README.md`, with a comment naming the test that reads it. It never reaches the images that are shipped. Checked with `make test-image` (344 passed).
- **Prevention**: the job `image` caught it before the merge, as designed ([D-174](decisions.md#d-174)). A new unit test that reads a file of the repository must add it to the test stage.

<a id="e-074"></a>
### E-074 On main, after the merge of PR #33, the job `infra` failed: tflint could not download its plugin because GitHub's anonymous rate limit was spent

Date: 2026-12-01 · Step: 7.2 (after PR #33) · Severity: minor

- **Symptom**: the workflow `Infrastructure` failed on main at 70c192c, a minute after PR #33 passed the same job on its branch. `tflint --init` stopped with `403 API rate limit exceeded` when asking `api.github.com` for the release of the plugin `tflint-ruleset-aws` v0.50.0.
- **Cause**: `tflint --init` finds its plugins through the GitHub API, and without a token it calls anonymously. Anonymous calls are limited to 60 an hour per IP address, and the runners of GitHub share addresses with other jobs, so the limit can be spent before our job starts. It passed on the branch by luck. Any pull request could have hit it, and `infra` is a required check.
- **Fix**: the job gives tflint its own `GITHUB_TOKEN` (read only, like the job), and the Makefile passes it into the tflint container when it is set. With a token the limit is that of the repository (1,000 calls an hour), not that of the address. Locally nothing changes: without the variable, tflint calls anonymously as before.
- **Prevention**: the job on main, which runs after every merge, found it. Every tool that downloads from GitHub in CI should get the job's token.

<a id="e-075"></a>
### E-075 The base merged in PR #33 would have stopped the system from being created: its role could not reach CloudFront or Route 53, nor give roles to the kill switch

Date: 2026-12-01 · Step: 7.2 PR 2a (fixes PR #33) · Severity: major (caught before any use)

- **Symptom**: none in AWS: the base had not been applied yet. Writing the Terraform of the system against the policy of the role `credit-risk-github-apply` showed that three things it needs would be denied: the CloudFront distributions and their VPC origin ([D-188](decisions.md#d-188)), the private names of Cloud Map ([D-196](decisions.md#d-196)) and the kill switch ([D-197](decisions.md#d-197)).
- **Cause**: the statement `OnlyIreland` denied every action asked outside `eu-west-1`, except the global services known when the base was designed (IAM, STS, Budgets, billing, support, account). CloudFront is global and its API is called in `us-east-1`; Cloud Map creates a private hosted zone of Route 53, another global service. And `iam:PassRole` only let the roles of the system go to ECS tasks, so neither Lambda nor EventBridge Scheduler could receive theirs. The base was designed before the system it serves, and its tests (T39.2) checked that the role stays in Ireland, not that it can do what the system needs.
- **Fix**: `OnlyIreland` also exempts `cloudfront:*` and `route53:*`; `iam:PassRole` also allows `lambda.amazonaws.com` and `scheduler.amazonaws.com`; the boundary of the roles of the system lets the kill switch find and delete only what carries the tag `Stack=system`. New test T39.5 checks the exact list of exceptions, the services that may receive roles, and the tag condition of the kill switch.
- **Prevention**: T39.5 fixes the list, so any widening is a visible change to an approved test. T45.1 checks that every action the policies of the system use is allowed by the boundary, so the next missing permission fails in the pull request, not in the first real `aws-up`. The first real run (T44) is the last check.

<a id="e-076"></a>
### E-076 T22.4 failed in the cloud machine before any image was published: it spoke to its registry before the registry listened

Date: 2026-12-01 · Step: 7.2 PR 2a · Severity: minor

- **Symptom**: the four tests of `tests/integration/test_release.py` stopped in their fixture with `cannot ask the registry about localhost:<port>/rehearsal/credit-risk-serve:sha-...: connection reset by peer`, twice in a row. In CI they had always passed.
- **Cause**: the fixture starts the throwaway registry with `docker run --detach` and asks it for its first manifest a moment later. Docker opens the published port at once, but the registry inside starts listening a little after; a request in between is reset. In CI other steps took long enough to hide the race. A test that fails only sometimes is a test nobody trusts.
- **Fix**: the fixture waits until `GET /v2/` answers (every 0.2 s, at most 30 s) before using the registry. What the tests check is unchanged. Checked: 4 passed.
- **Prevention**: anything a test starts in a container is waited for by a request that proves it serves, never by the container having started (the same lesson as [E-072](#e-072) for compose).

<a id="e-077"></a>
### E-077 In CI, B6 failed inside the test image: the Terraform test files were not in the build context

Date: 2026-12-01 · Step: 7.2 PR 2a (PR #35) · Severity: minor

- **Symptom**: the job `image (unit tests on the installed package)` of PR #35 failed in B6: the catalogue named T42.1 and other IDs whose markers it could not find. In the cloud machine it passed, because there the tests run from the repository.
- **Cause**: this pull request extended B6 to the runs of `infra/*/tests/*.tftest.hcl`. The test stage copies `infra`, but `.dockerignore` only lets in `infra/**/*.tf`, so the `.tftest.hcl` files never reached the image. The same family as [E-071](#e-071) and [E-073](#e-073), through `.dockerignore` this time.
- **Fix**: `.dockerignore` lets in `infra/*/tests/*.tftest.hcl`, with a comment naming B6. They never reach the images that are shipped. Checked by building the test stage and running B6 inside it: 1 passed.
- **Prevention**: the job `image` caught it before the merge, as designed ([D-174](decisions.md#d-174)). A unit test that reads a new kind of file must let it through `.dockerignore` and copy it in the test stage; running `make test-image` before opening the pull request would have found it.

<a id="e-078"></a>
### E-078 `aws-up` destroyed the system only on a failure: a run cancelled or cut by its time limit would have left it on

Date: 2026-12-01 · Step: 7.2 PR 2b · Severity: major (caught before any use)

- **Symptom**: none in AWS; found in the review of the tests of PR 2b, looking for where money could leak. The step that destroys everything in `aws-up` ran only `if: failure()`.
- **Cause**: GitHub does not count a run cancelled by hand, or a job cut by its `timeout-minutes`, as a failure: `failure()` is false, so the destroy and the alert were skipped and the half-made system stayed on until the hourly turn-off or the kill switch. The same in `aws-down`, `aws-ttl` and `aws-data`, whose alert also ran only on a failure.
- **Fix**: the session (now `aws-session`) destroys on `failure() || cancelled()`, and a chunk of a build always at its end; every workflow of the system alerts on `failure() || cancelled()`. Every step has its own time limit and all of them, the destroy included, fit in the job (T46.7), so a slow step fails and the destroy still has its time instead of being cut with the job.
- **Prevention**: T43.3 to T43.5 check the conditions; T46.7 checks the limits.

<a id="e-079"></a>
### E-079 The replay of `aws-up` did not wait for the replay: the start reported success while the world was still being lived

Date: 2026-12-01 · Step: 7.2 PR 2b · Severity: major (caught before any use)

- **Symptom**: none in AWS; found in the same review. The one-off task `replay` ran `prefect deployment run replay/replay`, which only creates the run and ends.
- **Cause**: without `--watch`, the Prefect command does not wait for the flow, so the task ended at once with code 0 whatever the replay did. `aws-up` would report a system at T0 that was not there, and a chunk of a build would save a photo before living its year.
- **Fix**: the task runs `prefect deployment run ... --watch --watch-timeout <limit>`, which waits and ends with an error unless the run completed (checked in Prefect's code). The limit is a variable of Terraform, below that of the command that waits for the task, below that of its step. A task past its limit is stopped ([E-081](#e-081)).
- **Prevention**: T46.4 checks the command in Terraform; T46.7 checks that each limit gives up before the next one.

<a id="e-080"></a>
### E-080 A photo restored into a new RDS would have lost Grafana's role, its grants and its limits: they belong to the server, not to the dump

Date: 2026-12-01 · Step: 7.2 PR 2b · Severity: major (caught before any use)

- **Symptom**: none; found while designing the restore of [D-200](decisions.md#d-200). Grafana reads the database with its own role, `grafana_reader`, created by a migration with a 30 s limit and read-only transactions ([D-155](decisions.md#d-155)).
- **Cause**: a role, and the settings given to it with `ALTER ROLE`, belong to the whole Postgres server, not to a database, so `pg_dump` does not carry them. The dump keeps the grants to the role, which fail to restore if the role does not exist; and in a new RDS it does not.
- **Fix**: the restore creates the role, with the same limits as the migration, before restoring the dumps, which keep their grants; the migration then gives it its login of the session.
- **Prevention**: T46.2 restores into another Postgres server and checks that Grafana reads with its new login, within its limit, and can neither write nor read outside its grants.

<a id="e-081"></a>
### E-081 A destroy would fail while a one-off task still ran: ECS does not delete a cluster that runs one, and Terraform does not know it

Date: 2026-12-01 · Step: 7.2 PR 2b · Severity: major (caught before any use)

- **Symptom**: none in AWS; found while writing the build of the photo, which runs long one-off tasks (restore, replay, save).
- **Cause**: a task started with `RunTask` belongs to no service, so Terraform does not know it, and ECS refuses to delete a cluster that still runs one. A job cut while such a task ran would leave its destroy failing, and the system on until the kill switch. The first fix found two more leaks in itself: stopping every task also stopped those of the services, which ECS starts again at once, pulling their image through the NAT (about 7 GB, 0.35 USD, per destroy); and a failure to stop them stopped `make` before the destroy.
- **Fix**: before every destroy (`make aws-system-destroy`, the one path of every workflow) `ci.aws stop-tasks` stops the one-off tasks only, and waits for them; if it fails, the destroy runs anyway and any task left makes it fail, which the alert reports. A task past its limit is stopped by the command that waits for it.
- **Prevention**: T43.8.

<a id="e-082"></a>
### E-082 pip-audit stopped a pull request of Dependabot: a new vulnerability in `semver`, which Prefect brings, already on main

Date: 2026-12-01 · Step: 7.2 · Severity: minor

- **Symptom**: on Dependabot's #37 (six Python packages up), every test passed and the job `dependencies (pip-audit)` failed: `semver 3.1.2 CVE-2026-140095, fix 3.1.3`.
- **Cause**: a vulnerability published after the last scan, in `semver`, which the project does not use directly; Prefect requires it (`semver>=3.0.4`). #37 does not change it: main locks the same 3.1.2, so the weekly scan of Monday would have failed too.
- **Fix**: `uv lock --upgrade-package semver==3.1.3`, the patch with the fix and nothing more (chosen over 3.2.0, the newest, and over an exception with a date, since the fix exists). `make audit` finds nothing after it.
- **Prevention**: none needed; pip-audit on every change of `uv.lock` and every Monday is the brake of [D-029](decisions.md#d-029) doing its job.

<a id="e-083"></a>
### E-083 The job `integration` passed its 35 minutes again: the merges of #38 and #39 published no images

Date: 2026-12-01 · Step: 7.2 · Severity: major (no image of those two commits in GHCR; nothing ran in AWS yet)

- **Symptom**: the runs of CI for the merges of #38 and #39 into main ended as cancelled: `integration (image + Postgres)` was stopped at 35 minutes during its last tests, and `publish` was skipped, so GHCR has no image of either commit (`aws-up` runs the images of its commit). PR #40 was stopped the same way.
- **Cause**: the same as [E-070](#e-070). The pull request of #38 passed with the job at about 32 minutes; on main the runners are slower and it went past 35. On main: about 6 minutes building the three images and 29 of tests, of which `test_flows` 10, the release and the smoke test 6, the photo of the system (T46, added by #38) about 2. #40 adds about 3 minutes the first time, pulling the new image of Grafana. Watching the length of the job was part of each pull request of F7 ([E-070](#e-070)), and the margin left by #38 was not reported.
- **Fix**: the limit is now 45 minutes (chosen on 2026-12-01, to publish main again at once, over splitting the job in two parallel ones or first looking into `test_flows`; those are to study in step 7.3).
- **Prevention**: the limit still fails loudly when the job grows; the length of the job, on main and not only on the pull request, is reported in each pull request.

<a id="e-084"></a>
### E-084 Trivy stopped the publication of main: a new vulnerability in the BusyBox of the Grafana image

Date: 2026-12-02 · Step: 7.2 · Severity: minor (nothing published; nothing ran in AWS yet)

- **Symptom**: on the run of main after the merge of #40, every job passed (`integration` in 31.5 minutes, [E-083](#e-083)) and `publish` stopped at its Trivy step: `credit-risk:grafana (alpine 3.24.4) Total: 3 (HIGH: 3)`, the same finding in `busybox`, `busybox-binsh` and `ssl_client` 1.37.0-r31. `serve` and `train` were clean. Nothing was pushed to GHCR.
- **Cause**: CVE-2026-140044, published after the scan of the evening before, in the Alpine of the official Grafana image, so also in 12.4.16: an information disclosure of the BusyBox web server, which nothing in the image runs. Alpine fixed it (1.37.0-r32); the official image of Grafana was not rebuilt yet.
- **Fix**: an exception in `.trivyignore.yaml` with its reason, until 2026-12-15, short on purpose, as [D-038](decisions.md#d-038) and [E-054](#e-054) do with fixes not yet in an official image (chosen on 2026-12-02 over upgrading the package inside our image, which would make the build depend on the repositories of Alpine at that moment, and over waiting).
- **Prevention**: none needed; this is the brake of [D-135](decisions.md#d-135) doing its job, as in [E-054](#e-054).

<a id="e-085"></a>
### E-085 Dependabot never updates the base images of the main Dockerfile: they are written as `ARG`

Date: 2026-12-03 · Step: 7.2 · Severity: major (security updates of the base images could be missed; found before any harm)

- **Symptom**: reviewing the Trivy exceptions due on 2026-12-06, the official `python:3.12.16-slim-trixie` had a newer digest than ours and no pull request of Dependabot proposed it. Dependabot never changed the `Dockerfile` (its history has only our commits), and #30 moved the digest of Postgres in compose but not in the `Dockerfile` (#42 aligned it by hand).
- **Cause**: the `Dockerfile` names its four base images (Python, uv, dbmate, Postgres) as `ARG NAME=image@digest` and then `FROM ${NAME}`; Dependabot reads only images written in a `FROM` line, so it never sees them. The exceptions of `.trivyignore.yaml` said "Dependabot proposes the new digest", which was not true for these images. The `Dockerfile` of Grafana writes its image in `FROM` and gets its pull requests (#36).
- **Fix**: on 2026-12-03 the newest digest of the Python image, checked by hand, still had the zstd finding and no longer the zlib one (in neither digest); zstd was extended to 2026-12-20, with its reason corrected, and zlib was removed. Then each base image went into a `FROM` line of its own, and the `Makefile` and the tests read dbmate from it ([D-209](decisions.md#d-209)).
- **Prevention**: the `Dockerfile` has no `ARG` with an image left; its header says why. T46.5 reads the `FROM postgres` line, and the `Makefile` and the integration tests stop if the `FROM ... AS dbmate` line is missing, so the lines cannot go back to `ARG` without a failure.

<a id="e-086"></a>
### E-086 The unit tests of the test image could not start: a module they import read the Dockerfile, which is not in that image

Date: 2026-12-03 · Step: 7.2 · Severity: minor (caught by the CI of the pull request, before merging)

- **Symptom**: in the pull request of [D-209](decisions.md#d-209), the job `image` stopped while collecting the tests: `FileNotFoundError: /app/Dockerfile`, from `tests/unit/test_compose.py`.
- **Cause**: [D-209](decisions.md#d-209) made `tests/integration/conftest.py` read dbmate's image from the `Dockerfile` when imported. The unit test `test_compose.py` imports `tests.smoke`, which imports that module, and the test image carries only the files its unit tests read (`.dockerignore`), not the `Dockerfile`. Locally the test image was built but its tests were not run.
- **Fix**: the image is read when dbmate runs (`dbmate_image()`), not at import; only integration tests run dbmate, and they run from the repository.
- **Prevention**: the job `image` of the CI runs on every pull request and caught it. When a change touches a module the unit tests import, the test image is run locally too (`make test-image`), not only built.

<a id="e-087"></a>
### E-087 The AWS account allowed only Stockholm, and no trust in GitHub on its free plan

Date: 2026-12-03 · Step: 7.2 · Severity: blocking (nothing could be created; found before any cost)

- **Symptom**: CloudShell in Ireland answered "Your project is assigned to Europe (Stockholm) eu-north-1"; in Stockholm it waited for the verification of the account. Adding the OpenID Connect provider of GitHub in the console of IAM answered "Feature not available. To use this feature, activate advanced features".
- **Cause**: the account was opened with the new sign-up of AWS (projects, [AWS docs](https://docs.aws.amazon.com/accounts/latest/reference/project-regions.html)). It gives each project one region by the country of its address (Spain: Stockholm), and applies rules (service control policies) that cannot be changed: only that region, a short list of global services in us-east-1, and, on the free and paid plans, no identity providers in IAM (`iam:*Provider*`, [AWS docs](https://docs.aws.amazon.com/accounts/latest/reference/scps-and-rcps-for-projects.html)). [D-180](decisions.md#d-180) (Ireland) and [D-181](decisions.md#d-181) (OIDC) assumed a classic account.
- **Fix**: the account was moved to the paid plan and the advanced features were activated ([D-210](decisions.md#d-210)); the provider of GitHub was then created and deleted by hand. The system moved to Stockholm ([D-211](decisions.md#d-211)).
- **Prevention**: the technical document says what kind of account the project needs and how to check it before the base (`bootstrap.sh`): the provider of GitHub can be created, and the region is Stockholm.

<a id="e-088"></a>
### E-088 The check after a destroy searched by tags in us-east-1, which no rule allows

Date: 2026-12-03 · Step: 7.2 · Severity: major (every destroy would have reported a system left on, every hour; found before the first real run)

- **Symptom**: none yet; found while moving the system to Stockholm ([D-211](decisions.md#d-211)). `ci.aws sweep` asked the search by tags (`tag:GetResources`) in Ireland and in us-east-1.
- **Cause**: the apply role may act outside its region only on the global services it needs (IAM, STS, budgets, billing, CloudFront, Route 53; T39.5), and the rules of the organization allow even fewer in us-east-1. The search by tags is in neither list, so the check would always fail and open an issue saying the system may still be on. The unit tests simulate AWS without its permissions, so they could not see it.
- **Fix**: the search by tags runs only in the region of the system; in us-east-1 the check asks CloudFront for its distributions, the one thing the system has there.
- **Prevention**: T43.4 checks that the sweep opens in us-east-1 no client but CloudFront's.

<a id="e-089"></a>
### E-089 The weekly reproducibility failed: the hash of a parquet file changes with the version of Polars

Date: 2026-12-07 · Step: 7.2 · Severity: minor (a false alarm of a scheduled check; the system and its results were right)

- **Symptom**: the workflow `reproducibility` (T38.5) failed on main on 2026-12-07. Of its three checks, the champions and every metric of every run were the published ones; in the training set of T0, the version (the hash of its rows) and its sizes were the same, but `features_sha256`, the hash of the file `features.parquet`, was not.
- **Cause**: Polars writes its own version in the header of every parquet file ("Polars version 2.1.0, build ..."); writing the same frame with 2.1.0 and 2.2.0 gives two different files. Dependabot #37 (merged 2026-12-02) moved Polars to 2.2.0; the last good run was on 2026-11-30. Pull requests do not run this check ([D-176](decisions.md#d-176)), so the first scheduled run after the update found it. T38.5 used the hash of the file as a proof of the same data, which is the job of the version.
- **Fix**: T38.5 no longer compares the hash of the file; the version, the hash of the rows, proves the same training set (chosen over writing the reference again, which would fail at the next Polars, and over writing the parquet without the version, which would still depend on the library of zstd). The hash of the file keeps its own job: a training set stored on disk is checked against it before use, so a damaged or changed file is still refused.
- **Prevention**: the reference of T38.5 holds only what describes the data and the models, nothing that describes the tools that wrote them.

<a id="e-090"></a>
### E-090 Trivy stopped the publication of main: a new vulnerability in the glibc of the Python base image

Date: 2026-12-09 · Step: 7.2 · Severity: minor (no image was published with it; nothing is deployed)

- **Symptom**: after merging #53, the job `publish (GHCR)` of main failed at Trivy on the images `serve` and `train`: CVE-2026-136270, HIGH, in `libc6` and `libc-bin` 2.41-12+deb13u5. Every test job passed, and the image of Grafana was clean.
- **Cause**: the vulnerability was published on 2026-12-08, after the last good publication. Debian fixed it in 2.41-12+deb13u6, but the official `python:3.12.16-slim-trixie` image still carries deb13u5, also in its newest digest (Dependabot #47). It lets someone who already runs code in a container, and controls its environment, raise privileges through `OUTPUT_CHARSET` and a program with setuid.
- **Fix**: an exception in `.trivyignore.yaml` with its reason, until 2026-12-20, short on purpose, as [D-038](decisions.md#d-038) does with fixes not yet in the official image (chosen on 2026-12-09 over upgrading glibc inside our image, which would make the build depend on the repositories of Debian at that moment). The pull requests of Dependabot wait until main publishes again.
- **Prevention**: none needed; this is the brake of [D-135](decisions.md#d-135) doing its job, as in [E-054](#e-054) and [E-084](#e-084). [D-038](decisions.md#d-038) is reviewed at the first real start of the system in AWS.

<a id="e-091"></a>
### E-091 Dependabot refused the grouped configuration: a limit of pull requests set on an ecosystem, not on its group

Date: 2026-12-09 · Step: 7.2 · Severity: minor (caught by the check of Dependabot on the pull request, before merging)

- **Symptom**: in the pull request of [D-212](decisions.md#d-212), the check `.github/dependabot.yml` of Dependabot failed: "open-pull-requests-limit should only be set on the associated multi-ecosystem group, not directly on updates that are part of a multi-ecosystem update group". The tests of the CI passed; they do not read this file.
- **Cause**: the entry of uv kept its `open-pull-requests-limit: 5` from [D-029](decisions.md#d-029) when it joined the group. The documentation of the groups across ecosystems does not list which keys move to the group.
- **Fix**: the limit moved to the group `weekly`.
- **Prevention**: Dependabot checks its file on every pull request that changes it; the pull request is merged only with that check green.

<a id="e-092"></a>
### E-092 The weekly update of the Python packages by Dependabot failed every week since 2026-12-01: `boto3` cannot move alone

Date: 2026-12-09 · Step: 7.2 · Severity: minor (no update was lost but `boto3`; the failure hid any other)

- **Symptom**: with [D-212](decisions.md#d-212), Dependabot opened no pull request. Its log: "Handled error whilst updating boto3: dependency_file_not_resolvable", uv finding no versions that fit. The same error is in every run of the update of the Python packages since 2026-12-01 (six runs), each marked failed; no one saw it because the other pull requests were still opened.
- **Cause**: `boto3` entered as a direct dependency with the storage in S3 ([D-194](decisions.md#d-194)), next to `s3fs`. Each `boto3` asks for the `botocore` of its own release, and `s3fs`, through `aiobotocore`, allows only a narrow range of `botocore`. So `boto3` can move only when `aiobotocore` moves; Dependabot tries to move it alone and uv finds no solution.
- **Fix**: Dependabot no longer proposes `boto3` (an `ignore` with its reason in `.github/dependabot.yml`). When Dependabot moves `s3fs`, uv moves `boto3` with it in the same lock. pip-audit still checks it every Monday ([D-029](decisions.md#d-029)).
- **Prevention**: a run of Dependabot that fails is a real failure again, not a constant one. The logs of Dependabot are in the Actions tab of the repository (runs named after each ecosystem).

<a id="e-093"></a>
### E-093 GitHub could not enter AWS: its tokens name the owner and the repository with their numbers, and the roles expected the names alone

Date: 2026-12-10 · Step: 7.2 · Severity: blocking (no workflow could reach AWS; found by the first real run, before anything was created by GitHub)

- **Symptom**: after `bootstrap.sh` ran in the project account, the first run of `infra-drift` (T39.4) failed: "Not authorized to perform sts:AssumeRoleWithWebIdentity". The identity provider and the role existed, with the expected conditions.
- **Cause**: CloudTrail of the account showed the subject of the token: `repo:JuanGarridoGarcia@93251195/credit-risk-mlops@1465395100:ref:refs/heads/main`. GitHub writes the fixed number of the owner and of the repository after each name; the roles asked for `repo:JuanGarridoGarcia/credit-risk-mlops:...` ([D-181](decisions.md#d-181)), so the condition never matched. The tests of T39.2 simulate AWS and checked the condition against the same text, so they could not see it.
- **Fix**: both roles ask for the subject with the numbers (chosen over accepting both forms, which would let a repository created later with the same name enter). The numbers never change nor are reused. T39.2 checks the new text. `bootstrap.sh` runs again from CloudShell to change the two roles.
- **Prevention**: `infra-drift` is the real check of the entry of GitHub and runs every Monday. When a role of GitHub is refused, CloudTrail (`lookup-events` with `AssumeRoleWithWebIdentity`) shows the subject the token brought.

<a id="e-094"></a>
### E-094 `aws-data` could not download the source: the command line of Kaggle is not in the default dependency groups

Date: 2026-12-10 · Step: 7.2 · Severity: minor (no cost: only the data bucket was created, which costs nothing by the hour)

- **Symptom**: the first run of `aws-data` created the data bucket and then stopped at `make data`: "Failed to spawn: kaggle". Its alert opened issue #58 with the generic text of the workflows of the system ("the system may still be on"); nothing was on.
- **Cause**: `make data` runs `kaggle` through uv, and `kaggle` is only in the dependency group `notebooks` ([D-024](decisions.md#d-024)). The workflow installed the default groups (`uv sync --frozen`). Locally and in the reproducibility check `make install` installs every group, so it always worked there; `aws-data` had never run, as the AWS account did not exist yet, and T43.7 reads what the workflow does with the file, not what it installs.
- **Fix**: `aws-data` installs the group `notebooks` too (`uv sync --frozen --group notebooks`), as the workflow of the notebooks does.
- **Prevention**: T43.9 checks that every workflow that runs `make data` first installs a group that holds `kaggle`, read from `pyproject.toml`.

<a id="e-095"></a>
### E-095 The plan of the system could not read the boundary of the base: by its name Terraform lists every policy, which the apply role may not do

Date: 2026-12-10 · Step: 7.2 · Severity: blocking (no system could start; found by the first real `aws-up`, before anything was created)

- **Symptom**: the first `aws-up` (2 hours from T0) stopped at `terraform plan`: "not authorized to perform: iam:ListPolicies" on `data.aws_iam_policy.boundary`. Nothing was created and nothing cost money.
- **Cause**: the system reads the boundary policy of the base ([D-181](decisions.md#d-181)), which every role of the system must carry, through a data source looked up by its name and path. To find a policy by name, the AWS provider of Terraform lists every policy of the account (`iam:ListPolicies`) and filters them. The apply role may only get a policy it names (`iam:GetPolicy`), on purpose: it does not need to see the rest of the account. The tests of Terraform simulate AWS, so a missing permission cannot show there.
- **Fix**: the data source reads the policy by its ARN, built from the account and the fixed path and name the base gives it. By ARN the provider only calls `iam:GetPolicy`, which the apply role has. The base does not change, so `bootstrap.sh` does not run again.
- **Prevention**: T45.4 checks that the system reads the boundary by its ARN, the path and name the base gives it, and never by name. The first real `aws-up` is the check of the rest of the permissions; each new one it finds gets its entry here.

<a id="e-096"></a>
### E-096 The destroy of a system never created failed: without a state file, `terraform state list` is an error, not an empty list

Date: 2026-12-10 · Step: 7.2 · Severity: major (nothing was on, but the hourly turn off would fail and alert every hour from the end of the session until the fix)

- **Symptom**: after [E-095](#e-095), `aws-up` ran its destroy on failure, as it must. The destroy failed: "No state file was found!". The alert of the workflow reopened issue #58 ("the system may still be on"); nothing was on.
- **Cause**: `make aws-system-destroy` first asks Terraform which resources the state holds, and destroys only if there are any. A system whose plan failed never wrote its state, and for a missing state file `terraform state list` ends with an error, not with an empty list. The recipe treated every error as a failure. Every earlier test of the recipe had a state to read. And `aws-up` writes the end of the session before the plan (T43.3, [D-184](decisions.md#d-184)), so `aws-ttl` would try to turn off that session every hour after its end and fail the same way.
- **Fix**: only the message "No state file was found" means "nothing to destroy"; any other failure to read the state (no access, no network, a lock) still stops the recipe with its message, so a system that is on is never taken for off. Checked by hand with the four cases: no state, empty state, state with resources, access denied.
- **Prevention**: T43.10 runs the text of the recipe with Terraform replaced, in the four cases above. The check after every destroy (T43.4) still looks for anything left, by its tags, whatever the state says.

<a id="e-097"></a>
### E-097 AWS refused to reserve a run of Lambda for the kill switch: a new account has 10 in all and keeps them unreserved

Date: 2026-12-10 · Step: 7.2 · Severity: blocking (no system could start; the run destroyed what it had created, at a cost of cents)

- **Symptom**: the second real `aws-up` (2 hours from T0) created 63 of its 113 resources in a minute and stopped: "Specified ReservedConcurrentExecutions for function decreases account's UnreservedConcurrentExecution below its minimum value of [10]". Its destroy on failure removed all 63.
- **Cause**: the kill switch ([D-197](decisions.md#d-197)) reserved one concurrent run of Lambda, so that two copies never ran at once. AWS gives a new account 10 concurrent runs of Lambda in all, not the 1,000 of the documentation, and always keeps 10 of them unreserved, so nothing can be reserved. The tests of Terraform simulate AWS and cannot see the limits of an account.
- **Fix**: the kill switch reserves nothing. Two runs at once are harmless: each one only stops or deletes what is still there, and a resource already gone does not stop the rest (T45.2).
- **Prevention**: T42.8 checks the function reserves no concurrency. The limits of a real account are seen only by the first real runs (T44, T47), each new one documented here.

<a id="e-098"></a>
### E-098 The check after a destroy listed resources already deleted: the search by tags of AWS lags behind deletes

Date: 2026-12-10 · Step: 7.2 · Severity: major (no cost, but every turn off would end in a false alarm, and a real one could be missed among them)

- **Symptom**: after the destroy of [E-097](#e-097) ("63 destroyed"), the check that nothing is left (T43.4) listed 14 rules of security groups, one security group and the ECS cluster, all with the tags of the system, and opened the alert. `aws-down`, run 3 minutes later, listed the same. The checks by kind (NAT, address, database, load balancer, active cluster) found nothing.
- **Cause**: the log of Terraform shows each of them destroyed, and the VPC with them. The check searches by tags through the Resource Groups Tagging API, which is eventually consistent: it keeps listing a deleted resource for a while (minutes or more; AWS gives no bound), and an ECS cluster or a task definition that is INACTIVE keeps its tags. The test with moto could not see it, as moto answers the search from what exists.
- **Fix**: each resource the search finds is asked again to its own service (EC2 for the network, ECS, the load balancer, Lambda, Parameter Store), and dropped only when that service says it is gone or INACTIVE. A kind the check does not know how to ask, or an answer that is not "not found", still counts as left, so nothing real is ever dropped.
- **Prevention**: T43.4 runs the check with a search that still lists deleted resources: those its service has deleted are dropped, what still exists and what cannot be asked stays.

<a id="e-099"></a>
### E-099 The hourly turn-off of GitHub runs only two or three times a day

Date: 2026-12-10 · Step: 7.2 · Severity: major (a session could cost up to an hour more than asked, until the kill switch; no cost so far)

- **Symptom**: while watching the first real sessions, `aws-ttl` had not run for more than eight hours. Its history shows 18 runs in eight days (2026-12-02 to 2026-12-10), two or three a day at random times, although its schedule is every hour at minute 23.
- **Cause**: GitHub runs scheduled workflows on a best-effort basis: under load it delays them, and drops the runs it cannot fit; its documentation gives no bound. [D-184](decisions.md#d-184) took the hourly turn-off as the main way to end a session, and the kill switch ([D-197](decisions.md#d-197)) waited an hour after the end to give GitHub its chance. With GitHub this late, the kill switch was in fact the turn-off, an hour late.
- **Fix**: the kill switch runs when the session ends, not an hour later. It stops on time everything that costs by the hour; `aws-ttl` removes what is left, which costs nothing at rest, whenever GitHub runs it. A chunk of the photo ends by its own job before its 6 hours, so the kill switch never meets a running build.
- **Prevention**: T45.1 checks the schedule runs at the end itself. A schedule of GitHub is never the only guard of money: what must happen on time runs inside AWS.

<a id="e-100"></a>
### E-100 The token of GitHub expired in the middle of a step: it lasts minutes, and each new process that talks to AWS trades it again

Date: 2026-12-10 · Step: 7.2 · Severity: blocking (no system could finish starting, and a chunk of the photo would have failed after an hour; this run cost about 0.15 USD)

- **Symptom**: the third real `aws-up` (2 hours from T0, with the new buy rule of F7b) created all 113 resources of the system in 15 minutes, with no error from AWS. The next command of the same step, `terraform output`, failed: "ExpiredTokenException: Token expired". The destroy removed all 113 in 13 minutes and the check found nothing left.
- **Cause**: `ci/aws-token.sh` asked GitHub for its token once, at the start of each step, and its comment said it was valid for an hour. The hour is that of the role AWS gives in exchange; the token of GitHub itself expires about 10 minutes after it is signed. Every new process that talks to AWS trades the token again: the second Terraform command of the step, after an apply of 15 minutes, found it expired. A long Python step would fail the same way when it renews its hour of AWS, so a chunk of the photo (6 hours) could never have finished.
- **Fix**: `ci/aws-token.sh` writes the first token, fails the step if GitHub refuses it, and leaves a process in the background that asks for a new one every 4 minutes while the step runs. Each new token replaces the last whole, by a rename, in a folder of its own; Terraform mounts that folder, since a file mounted in Docker keeps showing its first copy (checked by hand with Docker). A new step stops the renewal of the last.
- **Prevention**: T43.11 runs the script against a fake GitHub: the token is renewed, whole, after the command that sourced it; one renewal at a time; a refusal fails the step; Terraform mounts the folder.

<a id="e-101"></a>
### E-101 The API never became healthy in AWS, and the destroy deleted the logs that would have said why

Date: 2026-12-10 · Step: 7.2 · Severity: blocking (no system could finish starting; this run cost roughly 0.3 USD, an estimate)

- **Symptom**: the fourth real `aws-up` (2 hours from T0, images `sha-78ee6c9`) created the system in 16 minutes, migrated the database and started the services. The wait gave up after its 18 minutes: "not healthy after 1080 s: api". The other five services were fine. The destroy removed all 113 resources, and the check after it listed about 20 stopped tasks of the API ([E-102](#e-102)), so ECS had started a new API task about once a minute.
- **Cause**: not known for certain, because the destroy deletes the log groups and the tasks with everything they said, and the workflow printed nothing of them before. The likely cause: the services behind the load balancer had no grace period, so a new task counted as unhealthy as soon as the load balancer's checks failed (5 failures 15 s apart, about 75 s). The API loads its champions from MLflow before it answers `/health/live`, on half a vCPU; if that takes longer, ECS kills the task and starts another, which starts from zero again.
- **Fix**: two parts. First, when a session fails or is cancelled, a step before the destroy prints what ECS and the logs say: each service with its tasks, deployments and last events; each stopped task with its reason and the exit code of its container; and the last lines of the logs of the two newest tasks of each service in trouble. It never stops the destroy: a call that fails is written down, the step may fail, and the destroy runs anyway. Second, the four services behind the load balancer get 300 s of grace: a failed health check of a new task counts only after 5 minutes.
- **Prevention**: T43.12 checks the diagnosis against a fake ECS and fake logs (events, more than a page of stopped tasks, logs only of the services in trouble, a failing call does not stop the rest) and its place in the workflow; T42.10 checks the grace of the four services. If the next run still fails, its log says why.

<a id="e-102"></a>
### E-102 The check after a destroy listed the stopped tasks of ECS as left behind

Date: 2026-12-10 · Step: 7.2 · Severity: minor (a false alarm: a stopped task costs nothing)

- **Symptom**: after the destroy of [E-101](#e-101), the check listed about 20 `arn:aws:ecs:...:task/credit-risk/...` as left behind and opened an issue, although the cluster and its services were gone.
- **Cause**: a task keeps its tags for a while after it stops, and the search by tags keeps listing it, like the resources of [E-098](#e-098). The check asks each ARN to its own service, but knew no way to ask ECS about a task, so it kept it, as it keeps every kind it cannot ask.
- **Fix**: the check asks ECS about a task. A task that has stopped or is stopping, one ECS no longer knows, and one in a cluster that no longer exists are dropped; a task that still runs stays.
- **Prevention**: T43.4's test with a search that lags lists a stopped task, a forgotten one and a running one: only the running one stays.

<a id="e-103"></a>
### E-103 MLflow ran out of memory in AWS, again and again, and the API waited for it

Date: 2026-12-11 · Step: 7.2 · Severity: blocking (no system could finish starting; this run cost roughly 0.4 USD, an estimate)

- **Symptom**: the fifth real `aws-up` (2 hours from T0, images `sha-78ee6c9`) failed like the fourth: "not healthy after 1080 s: api". This time the diagnosis of [E-101](#e-101) was printed before the destroy. MLflow had been killed five times in 18 minutes, "OutOfMemoryError: container killed due to memory usage" (exit 137). The API, which asks MLflow for its champions before it answers, kept retrying and failed the checks of the load balancer. The destroy removed all 113 resources and the check after it found nothing.
- **Cause**: `mlflow server` (MLflow 3.18) starts four processes that serve and, by default, a job runner with about ten processes of its own for features this project does not use; each loads MLflow. Together they passed the 1 GB of the task. Compose sets no limit of memory, so it never showed on this machine or in CI. The wait did not see it either: through CloudFront, MLflow answers 401 before any request reaches it, so only the API showed as unhealthy.
- **How it was found**: a rehearsal on this machine, with compose given the images, CPU and memory of each task in AWS, every service starting at once as in ECS, and the real file. It reproduced the failure. One serving process was not enough (killed after 4 minutes); one process without the job runner stayed at about 430 MB. The same rehearsal found a second risk: the worker and the clock failed at once when they started before the Prefect server, as they did once each in AWS; ECS stops starting a service after three failed starts, so the replay would never have run.
- **Fix**: MLflow runs one process and no job runner, the same in compose and in AWS. The worker and the clock wait for the Prefect server, up to 10 minutes, before they register their deployments. The wait also asks ECS for the health of every task, three checks in a row. The diagnosis also prints the logs of the clock and the worker, where a replay fails. Compose gives each service the memory of its task in AWS, so what does not fit fails here first. With all of it, the rehearsal from nothing had the seven services healthy in 71 s, no restart, the replay to T0 done in 4 minutes on 1 vCPU (the clock used 860 MB of its 3 GB), and the API serving the champions.
- **Prevention**: T8.5 (one process, no job runner), T16.11 (the wait for Prefect), T42.11 (the memory of compose is that of AWS), T38.3 (no service restarts or runs out of memory on the path of the README), T43.3 (healthy in ECS, three checks in a row) and T43.12 (the logs of the clock and the worker).

<a id="e-104"></a>
### E-104 In AWS, the card of each baseline waited four minutes for a file that does not exist

Date: 2026-12-11 · Step: 7.2 · Severity: blocking (about eight minutes lost in every replay from T0, enough to cut the sixth `aws-up` at its 15 minutes; roughly 0.5 USD, an estimate)

- **Symptom**: the sixth real `aws-up` (2 hours from T0, images `sha-675e1cf`) was the first to have the whole system healthy: migrations, the seven services, ECS and CloudFront. The replay up to T0 was then cut at its limit. The log of the clock showed the PD champion promoted at 09:55:14, then one download of an artefact that stood still for `04:08`, then the alert of the promotion at 09:59:24. The destroy removed all 113 resources and the check after it found nothing.
- **Cause**: every registered version gets its card ([D-095](decisions.md#d-095)), and the card asked MLflow for `promotion/evidence.json`, going on without it when the request failed. The baseline is never judged, so its run never has that file. With the artefacts on disk, as on this machine and in CI, the server answers "not found" at once. With the artefacts in S3, the server of MLflow 3.18 does not turn the "not found" of S3 into a 404: the error escapes and it answers 500. The client takes a 500 as a passing failure and retries it seven times, waiting 2 + 4 + 8 + 16 + 32 + 64 + 120 = 246 s, the four minutes of the log. It happens once for the PD and once for the LGD.
- **How it was found**: the times of the log matched the retries of the client to the second. Then the same server ran on this machine, once with the artefacts in a simulated S3 (moto) and once on disk: a file that exists was read in under a tenth of a second in both; the missing one gave three answers 500 with two retries in S3, and an answer in 0.0 s on disk. Letting the role of MLflow list the bucket would not have helped: the simulated S3 already answers 404 and the server still answers 500. No other place of the code asks for an artefact that may be missing.
- **Fix**: the card reads the evidence only when the run carries the tag of the decision, which is written right after the evidence is stored, so it no longer asks S3 for a file to find out whether it exists. When the tag is there and the file cannot be read, the card now fails with the error of MLflow instead of going on without it.
- **Prevention**: T14.7. A rehearsal with the artefacts on disk cannot see what S3 does differently: a new read of an artefact that may be missing must first check, by something stored in the run, that it exists.

<a id="e-105"></a>
### E-105 The replay up to T0 did not fit in its 15 minutes on Fargate

Date: 2026-12-11 · Step: 7.2 · Severity: major (with [E-104](#e-104) fixed, the replay fits in 15 minutes only by a little)

- **Symptom**: the same sixth `aws-up`: "replay did not end within 1020 s". The first PD champion came 12 minutes after the replay started, from 09:43 to 09:55. (At first this was read as 12 minutes of training; the times of the seventh run showed it was almost all the load of the history, see below.)
- **Cause**: the limit of 15 minutes ([D-202](decisions.md#d-202)) came from this machine, where the whole replay up to T0 takes about 4 minutes on 1 CPU. On Fargate, with 1 vCPU and Postgres and the files over the network, the same work took at least three times as long. Without the eight minutes of [E-104](#e-104) it would have fitted, with little room: the seventh run took 12 min 50 s against 15, and the times of a session depend on the database and the network of that day.
- **Fix**: the replay of a session from T0 may take 30 minutes; its step 35 and the job of a demo 230 (215 before), so everything still fits (T46.7). The session costs the same: it lasts the hours asked for. A new step after the replay, whether it ended or was cut, prints from the logs of the clock when each task and flow finished, with the time since the one before (`python -m ci.aws timings`). The limits of the replay, the 135 minutes of each year of a build included, are checked against those times before the photo is built. To make room for that step in a chunk of a build, whose job has no minute to spare, the wait for a healthy system gives up at 18 minutes as before but its step is cut at 19 instead of 20.
- **Measured** (seventh `aws-up`, 2026-12-11, images `sha-31db1db`, the times printed by the new step): the replay up to T0 took 12 min 50 s, inside its 30. The load of the history from 2007 into Postgres took 538 s, almost all of it: the database of a session is the smallest of RDS (`db.t4g.micro`) and is reached over the network. Then `version` 38 s, `train-pd` 54 s, `train-lgd` 7 s, `reference` 18 s, and every other task under 5 s. Training is not what is slow on Fargate; the first load is, and it happens once, at T0. Each later month loads only its own month, so the limit of a year of a build is checked on the times of its first chunk.
- **Prevention**: T43.13 (the times of the replay) and T46.7 (every limit fits in the job). The local rehearsal ([E-103](#e-103)) stays the check for memory and starts, not for time.

<a id="e-106"></a>
### E-106 Terraform never received four variables of the session: the first build of the photo replayed only to T0 and had nothing to save with

Date: 2026-12-12 · Step: 7.2 · Severity: blocking (no photo could be built and no demo could start from one; the first build cost roughly 0.55 USD, an estimate)

- **Symptom**: the first `aws-golden` (run 48939259159, images `sha-31db1db`) created its 2014 session and had it healthy, but the replay asked for `until=2014-01` instead of 2014-12, and the save then failed at once: `KeyError: 'save'`, no such task. The destroy removed all 113 resources, the sweep found nothing, and the later years never started.
- **Cause**: Terraform runs in a container, and `TF_AWS` in the Makefile passed it only four of the eight variables the session workflow sets: the session, its end, the images and whether the services run. `replay_to`, `replay_minutes`, `save_version` and `photo_version` never reached it, so Terraform used their defaults: the replay to 2014-01 in 20 minutes, no task to save, the clock at 1 vCPU, no role to write the photo, and no task to restore one. The demos from T0 worked only because the default month is T0; the 30 minutes of [E-105](#e-105) reached the command that waits but not Prefect. No test looked at what crosses into the container: the tests of the workflow checked that the variables were set, not that they arrived.
- **Fix**: `TF_AWS` passes the eight variables. After each apply the session compares the output `asked` (the variables as Terraform received them) with what the workflow set (`python -m ci.aws asked`) and stops before anything runs if one differs; the destroy follows as for any failure.
- **Prevention**: T43.14 (every variable the workflows set reaches the container, and every variable of the system with no default is among them) and T43.15 (the session stops when Terraform did not build what was asked).

<a id="e-107"></a>
### E-107 On the real data, the business value of the third month failed: Polars guessed the type of a column from 100 loans with no outcome yet

Date: 2026-12-12 · Step: 7.2 · Severity: blocking (no photo could be built; the second build cost roughly 0.6 USD, an estimate)

- **Symptom**: the second `aws-golden` (run 48953795575, images `sha-b5fac34`) went further than the first: the session was healthy, the eight variables arrived (the fix of [E-106](#e-106) worked), and the replay lived T0 and 2014-02. In 2014-03 the task `business` failed: `polars.exceptions.ComputeError: could not append value: 5600.0 of type: f64 to the builder`, in `ladder._loans`, called by `mature`. The destroy removed all 113 resources and the sweep found nothing.
- **Cause**: `_loans` read the loans of a cohort with what is known of them and built the table with `pl.DataFrame(rows, schema=[names], orient="row")`: names only, no types. Polars then takes the type of each column from the first 100 rows. Two months after a cohort is listed almost none of its loans has an outcome, so the first hundreds of rows had `funded_amnt` and the other amounts null; Polars settled on the type `Null` and the first real amount, 5,600.0, could not go in. `business_value.decisions` (the single measurement, F7b) built its table the same way and would fail on an empty month. The tests of F7b ran on the made-up world, where outcomes arrive early and the first rows are never all null, and the local rehearsal ([E-103](#e-103)) went only to T0: this code had never run on a month of the real data after T0.
- **Fix**: both tables declare the type of each column, the type of its column in Postgres, so the rows are never looked at to guess. The rest of `src` was checked: every other table built from rows already declared its types.
- **Prevention**: T65.6 and T66.7 write the shape that failed into a migrated Postgres (150 loans without an outcome and then one with it, a cohort where none has one, an empty cohort or month) and read it through the real SQL: every column must keep the type Postgres gives it, and `mature` must go through. Both were checked to fail on the old code, T65.6 with the same error as in AWS. T48.1 reads the code: no table built from rows may leave its types to Polars, so the same mistake cannot come back in another file; it reads the package as it is imported, because its first version read `src/` and failed in the test image, which has none (the family of [E-200](#e-200)). Before the next build, the whole replay from 2014-01 to 2018-10 runs on this machine with the real data and the new images, at no cost, so any other error of the later months shows here and not in AWS.

<a id="e-108"></a>
### E-108 Publishing the images of main failed once: the registry of GitHub answered "unknown blob"

Date: 2026-12-12 · Step: 7.2 · Severity: minor (main had no images for 40 minutes; nothing was published by halves)

- **Symptom**: after PR #71 merged, every job of CI on main passed, Trivy found nothing, and then `publish (GHCR)` stopped: `publish: cannot push ghcr.io/juangarridogarcia/credit-risk-serve:sha-9ad24b2: unknown blob`.
- **Cause**: the registry of GitHub lost track of a layer while the first image was being pushed. Nothing in the diff touched the images or the publisher.
- **Fix**: the failed job was run again once, and it published the three images. The publisher stops at the first image that fails and can be run again safely, since it never writes over the tag of a commit ([D-132](decisions.md#d-132)), so nothing half done was left.
- **Prevention**: none in the code at first. It happened again ([E-147](#e-147)), and the publisher now tries again by itself ([D-267](decisions.md#d-267)).

<a id="e-109"></a>
### E-109 In the local rehearsal, the business value of 2018-01 failed: loans paid off in their month of issue had no month to be paid in

Date: 2026-12-12 · Step: 7.2 · Severity: blocking (every build of the photo would have failed in 2018-01, and the single measurement of F7b on its window)

- **Symptom**: the full rehearsal on this machine (real data, the images of PR #71, the sizes of AWS) lived 2014-01 to 2017-12 without an error. In 2018-01 the cohort of 2014-08 matured, and the task `business` failed: `ValueError: the last payment is not after the month of issue`, from `value.note_flows`. Nothing ran in AWS.
- **Cause**: the cash flows of a note are rebuilt month by month from the month of issue to `last_pymnt_d` ([D-301](decisions.md#d-301)). Some loans were paid off in their month of issue, with a little interest (5,500 $ lent, 5,528.39 $ back): `last_pymnt_d` is the month of issue, so the note had no month to be paid in, and the code refused it. They are not errors of the data. The made-up loans of T60 never had this shape. Run on every resolved loan of the final file (1,348,099, cleaned as the system cleans them), it is the only case that fails: 8,965 loans (0.66%), with no other error and no annual return that is not a number. The single measurement of F7b (window 2015-02 to 2015-10) uses the same function, so it would have failed too.
- **Fix**: Such a payment counts in the month after issue, the first a monthly calendar allows: no loan is left out, and the note lives one month. Recoveries, if any, come 5 months after that, as for any other loan. A last payment before the month of issue, which the file never has, is still refused.
- **Prevention**: T60.8 (by hand: a loan paid off in its month of issue, also charged off after that payment, and a last payment before issue refused) and T60.9 (a data test: every resolved loan of the real file gets its flows and a finite annual return). The full local rehearsal, which found it at no cost, goes on from 2018-01 to 2018-10 before the next build.

<a id="e-110"></a>
### E-110 The estimates of the cost of AWS left out the CPU credits of the database

Date: 2026-12-12 · Step: 7.2 · Severity: minor (estimates only: up to about 0.12 USD an hour more than said for a micro, nothing was charged unexpectedly)

- **Symptom**: while choosing the database for the build ([D-215](decisions.md#d-215)), the official price list of Stockholm showed a line no estimate had counted: the CPU credits of T4g databases.
- **Cause**: RDS runs T4g instances in unlimited mode: when the database uses more CPU than its baseline for longer than its credits last, each extra vCPU-hour costs 0.075 USD. A db.t4g.micro has 2 vCPU, so a busy micro can cost up to about 0.135 USD an hour, not 0.016. The estimates of [D-184](decisions.md#d-184), [D-205](decisions.md#d-205) and of each session took only the price of the instance.
- **Fix**: every estimate from [D-214](decisions.md#d-214) on counts the credits (a build: about 0.62 USD an hour, 0.72 with credits); the estimates of the demos were small enough that the change does not alter any decision taken.
- **Prevention**: no automatic check can read a bill before it exists. The rule is written in the "where can money escape" review that every change with AWS money gets before it is approved: every line of the official price list of each resource, not only its hourly price. The budget of [D-184](decisions.md#d-184) still warns at 25, 50 and 100 %.

<a id="e-111"></a>
### E-111 A watch of the build that failed would have passed: its failure was lost inside an echo

Date: 2026-12-12 · Step: 7.2 · Severity: blocking (found before any run: a build that failed early would have stayed on, unwatched, for up to about 18 hours, about 11 USD)

- **Symptom**: found while reviewing the jobs of `aws-golden` before the pull request. Each watch saved its result with `echo "state=$(python -m ci.aws watch ...)" >> "$GITHUB_OUTPUT"`.
- **Cause**: GitHub runs each step with `bash -e`, which stops on a command that fails, but a command substitution inside the arguments of another command (here `echo`) does not count: the echo succeeds, and the failure is lost. `bash -e -c 'echo "x=$(false)"'` goes on; `bash -e -c 'x="$(false)"'` stops. So a watch that found the build failed would have ended green with an empty state, the next watch would have watched a stopped task, and only the last one, about 18 hours later, would have failed and let the end destroy everything. The same pattern chose the checkpoint to resume from (an empty answer would have started again from T0 without saying so), and two lines of `aws-session.yml` (the photo version and the end of the session).
- **Fix**: each of those values is first assigned to a variable on its own line (`state="$(...)"`), so its failure fails the step, and then written out.
- **Prevention**: T43.17, across every workflow of the repository: a step that hands a value to a later step or job (it writes `GITHUB_OUTPUT` or `GITHUB_ENV`) uses a command substitution only as the whole value of an assignment on its own line. It runs bash itself to show why. It failed on the six places before the fix.

<a id="e-112"></a>
### E-112 The build wrote none of its lines: importing Prefect silenced every INFO log

Date: 2026-12-12 · Step: 7.2 · Severity: blocking (found before any run: the watch would have stopped a healthy build after 130 minutes, about 1.5 USD each try, and the photo would never have been built)

- **Symptom**: in T46.12, run on this machine with the train image, both builds ended well (two whole photos, the resumed one identical), but their output held none of the lines `build: month ... done` or `build: starting with ...`, only the last `print`.
- **Cause**: the driver imports `credit_risk.flows`, which imports Prefect, and Prefect puts its own handler on the root logger, at level WARNING, when it is imported. `logging.basicConfig` does nothing when the root logger already has a handler, so the level INFO asked for afterwards never took effect, and every INFO line was dropped. The watch of `aws-golden` decides whether the build lives by reading those lines in CloudWatch ([D-219](decisions.md#d-219)): with none, it would have taken a healthy build for a stuck one. The same cause drops the INFO lines of `flows serve`, `clock serve` and the measurement of `business_value`; nothing reads those, so it only cost lines in their logs.
- **Fix**: for every command, not the build alone. Each command line sets up its logs with one function, `credit_risk.logs.setup`, which calls `logging.basicConfig(..., force=True)`: force replaces the handler of Prefect. A command of the build adds the time to each line.
- **Prevention**: T46.12 found it, which is what it was written for. T49.1 runs a process with Prefect imported, before or after the setup, and checks that a line of the build is written (and that the old setup loses it). T49.2 keeps the rule for the whole code: only `logs.py` calls `basicConfig`, and every command line calls `logs.setup`.

<a id="e-113"></a>
### E-113 The S3 of the tests listed only the first 1,000 objects of a bucket

Date: 2026-12-12 · Step: 7.2 · Severity: minor (in the tests only: the code that lists photos in AWS already reads every page)

- **Symptom**: once [E-112](#e-112) was fixed, T46.12 failed on `golden/v1/` missing from the bucket, although the log showed every file of that photo uploaded.
- **Cause**: `LocalS3.objects()` in `tests/s3_support.py` asked S3 for its listing once, and S3 answers at most 1,000 keys a time. Three checkpoints filled the first 1,000 in alphabetical order, so the photo was never seen. The helper `_keys` of `tests/unit/test_golden.py` had the same shape. Earlier tests had a handful of objects, so it never showed.
- **Fix**: both read every page with the paginator of boto3, as `golden.py` already does.
- **Prevention**: across the repository, every listing of S3, in the code and in the tests, now goes through the paginator (checked by hand: `golden.py`, `tests/integration/test_golden.py`, the two helpers).

<a id="e-114"></a>
### E-114 In CI, T43.16 did not find the options of Prefect: their help came in colour

Date: 2026-12-12 · Step: 7.2 (PR #74) · Severity: minor (a test only)

- **Symptom**: the job `tests (unit + coverage)` of PR #74 failed on T43.16 with `AssertionError: --param`; on this machine it passed.
- **Cause**: T43.16 reads `prefect deployment run --help` to check that every option the replay task is given exists. CI sets `FORCE_COLOR=1` for every job, so the help came with colour codes stuck to each option (`\x1b[36m--param`), and the search, which wants a space before the option, found none.
- **Fix**: the test runs the help without `FORCE_COLOR` and with `NO_COLOR=1`, and removes any colour code left before it searches.
- **Prevention**: reproduced on this machine with `FORCE_COLOR=1` before the fix, and passes with it. A test that reads the output of a command line reads it without colours.

<a id="e-115"></a>
### E-115 The watch of the build did not copy the lines it read to the log of GitHub

Date: 2026-12-13 · Step: 7.2 · Severity: minor (nothing broke; only what a person can see)

- **Symptom**: during the golden run 49078162656 (14.6 hours of build), the log of each watch job on GitHub showed nothing until the job ended. Which month the build was living could only be read in CloudWatch (`/credit-risk/build`) or after the end, in the step that writes the timings.
- **Cause**: `ci.aws watch` reads every new `build: ` line to measure how long the build has been quiet (T46.18), but kept them to itself. Its stdout is the state the workflow keeps (`done` or `running`), so nothing else reached the log.
- **Fix**: the watch writes each new line of the build to stderr, once and in order, which GitHub shows in the log of the job; stdout still holds only the state.
- **Prevention**: T46.18 now checks that the lines of the build reach stderr once each, that a line of Prefect does not, and that stdout stays empty while the build runs. It fails on the code before the fix.

<a id="e-116"></a>
### E-116 The version of uv was no longer one: Dependabot moved the image and `uv_build`, never the workflows

Date: 2026-12-14 · Step: 7.3 · Severity: minor (nothing broke; CI no longer tested with the uv that builds the images)

- **Symptom**: found while reviewing Dependabot for the final documentation. [D-066](decisions.md#d-066) keeps uv at one version in three places, but they had drifted apart: `UV_VERSION: "0.13.9"` in the ten workflows, `astral/uv:0.13.13` in the `Dockerfile` and `uv_build>=0.13.12` in `pyproject.toml`.
- **Cause**: Dependabot reads `FROM` lines (ecosystem docker) and `[build-system]` (ecosystem uv), so it moved the image and the backend in its weekly pull requests from 2026-11-30 on, each with a green CI. It does not read the `env` of a workflow, and no test compared the three places, so the rule of [D-066](decisions.md#d-066) depended on someone remembering it.
- **Fix**: one place for the version ([D-221](decisions.md#d-221)): `required-version = "==0.13.13"` in `[tool.uv]` of `pyproject.toml`, which `setup-uv` reads when it is given no version; `UV_VERSION` leaves every workflow; `uv_build>=0.13.13,<0.14`.
- **Prevention**: T37.2 holds the pin exact, the image and `uv_build` on it, and every workflow free of any other version or way of installing uv, with `setup-uv` after the checkout. uv itself refuses to run with another version, so the build of the image checks the `Dockerfile` with the real uv too. A Dependabot pull request that moves only the image now fails CI, and the fix is two lines.

<a id="e-117"></a>
### E-117 In CI, T37.2 failed inside the test image: the Dockerfile was not copied into it

Date: 2026-12-14 · Step: 7.3 (PR #79) · Severity: minor

- **Symptom**: the job `image (unit tests on the installed package)` of PR #79 failed: both tests of T37.2 raised `FileNotFoundError: /app/Dockerfile`. On the cloud machine they passed, because there the tests run from the repository.
- **Cause**: the family of [E-071](#e-071), [E-073](#e-073) and [E-200](#e-200): a new unit test reads a file of the repository that the build context and the test stage leave out.
- **Fix**: `.dockerignore` lets the `Dockerfile` in, and the test stage copies it, with a comment naming T37.2. It never reaches the images that are shipped.
- **Prevention**: the job `image` caught it before the merge, as designed ([D-174](decisions.md#d-174)). The rule of [E-073](#e-073) stands; this one was missed because the Dockerfile felt like part of the build rather than a file a test reads.

<a id="e-118"></a>
### E-118 The panel "Last month processed" of Grafana always showed No data: a stat panel shows numbers, and the month is text

Date: 2026-12-14 · Step: 7.3 (found in T47.3) · Severity: minor (only what a person can see)

- **Symptom**: in the demo from the photo, the dashboard "System" showed "No data" in "Last month processed", although the months had been loaded. It had been so since F6.
- **Cause**: the query returns the month as text (`to_char`), and a stat panel of Grafana shows only numeric fields unless it is told which field to show. T32.2 checks that every query runs and returns its columns, not that the panel shows them.
- **Fix**: the panel selects its field `month` and shows its value (`reduceOptions.fields`, `textMode` value).
- **Prevention**: T32.7 runs the query of every stat panel as the reader and, for each one that returns text, requires that the panel selects that column. It fails on the dashboard before the fix. The local rehearsal of a demo, checking every panel through the API of Grafana, is part of the audit that follows.

<a id="e-119"></a>
### E-119 In the first live month in AWS, ECS killed the worker and the clock in the middle of the month: their health checks asked a slow Prefect server

Date: 2026-12-14 · Step: 7.3 (T47.3, session 49247804153) · Severity: blocking (the live month of a demo never ends)

- **Symptom**: T47.2 passed (the photo restored in 17.6 minutes, the champions of 2018-10 served). In T47.3 the clock was advanced to 2018-11: publish 5 seconds, invest 6.6 minutes, then the monthly flow loaded in 77 seconds and monitored in 97, and after 6.5 minutes of the business task, at 09:50:50 UTC, Prefect received a termination signal. ECS had stopped the clock and the worker with "Task failed container health checks" (exit 137), and the month was cancelled.
- **Cause**: their health checks asked the Prefect server for their deployments, with 4 seconds of timeout, every 15 seconds, 10 failures in a row allowed: the server did not answer for about two and a half minutes, and ECS killed two containers that were working. Why the server was slow is not confirmed: its own CPU stayed under 27%, while the db.t4g.micro had no CPU credits left from the restore on and 80 to 100 MB of memory free; the metrics stop at 09:46, and the logs went with the session. The photo had never run on the micro.
- **Fix**: no health check asks another service ([D-222](decisions.md#d-222)): the worker and the clock write a file of their own once their deployments exist, and their health check reads only that. Demos from the photo have the database the photo was built on ([D-223](decisions.md#d-223)).
- **Prevention**: T42.12 refuses any health check of compose or ECS that names another service, a URL or a network call; T16.12, T16.10 and T17.8 check the file. A rerun of T47.3 in AWS confirms the fix.

<a id="e-120"></a>
### E-120 In AWS the panels of the API in Grafana were empty: on the micro database their queries hit the 30 second limit

Date: 2026-12-14 · Step: 7.3 (found in T47.3) · Severity: major (a dashboard that shows nothing in a demo)

- **Symptom**: in the same demo, the panels "Latency of the predictions" and "Answers by status" of the dashboard "API" showed "No data", although the API had answered every month of the photo.
- **Cause**: very likely the limit of 30 seconds of `grafana_reader` ([D-155](decisions.md#d-155)): the panels read `serving.requests`, which in the photo holds every request since 2014, on a micro with no CPU credits and little memory. On this machine, with the same images, every panel returned data through the API of Grafana. Not confirmed in AWS: the session was destroyed before it could be checked.
- **Fix**: a demo from the photo has the db.t4g.large ([D-223](decisions.md#d-223)); the limit of 30 seconds stays, since it is what keeps a slow panel from loading the database.
- **Prevention**: the rerun of T47.3 checks these panels in AWS; the local rehearsal of a demo in the audit checks every panel through the API of Grafana.
- **Correction (2026-12-20)**: the rerun of T47.3 showed the panels still empty on the db.t4g.large. The real cause was the time of the panels, ignored by the browser: [E-131](#e-131).

<a id="e-121"></a>
### E-121 After a rollback the investor would buy nothing until the next monthly flow: the pair had no buy rule and no threshold, and nothing alerted

Date: 2026-12-14 · Step: F7c (audit of the code, family "silent failures") · Severity: major (a month with no purchase and no alert, in a demo or in production)

- **Symptom**: none seen yet, since no rollback was ever run on a live system. Found by reading the code, then reproduced by T64.9 on the code before the fix: after `make rollback MODEL=pd`, the investor of the next month got answers for all 15 listings and bought 0 loans; no alert said why.
- **Cause**: two pieces that only the monthly flow kept in step with the champions. (1) The buy rule ([D-309](decisions.md#d-309)) is fitted for one pair of models, and the API uses it only for that pair (T18.10); `make rollback` moved the PD or the LGD and left the rule of the pair it replaced, so the API scored with no correction and no threshold. (2) The thresholds of the next month ([D-312](decisions.md#d-312)) are written at the end of the flow for the champions then; even with the right rule, the month the investor acts on next had no threshold for the pair now served. With no threshold no loan passes ([D-304](decisions.md#d-304)), and the API saw no error in that: before the first rule it is the normal state.
- **Fix**: `make rollback` now does what the end of the flow does for the new pair ([D-225](decisions.md#d-225)): it moves the champion back as before, makes the champion rule match the new pair (the rule already registered for it, [D-101](decisions.md#d-101), or else one fitted on the training set of the rule it replaces, as the flow would), records a `rolled_back` alert for the rule too, and writes the thresholds of the newest month with thresholds, the one the investor acts on next, for that pair. The API records an alert `no_threshold` (error) once per month and pair when it serves a month that has thresholds, but none for the pair and rule in use, or when the rule does not fit the pair: any other champion change outside the flow (an alias moved by hand) is no longer silent.
- **Prevention**: T64.9 runs two rollbacks after the clock story (one that needs a new rule, one that reuses the old) and checks the thresholds, the purchases of the next month and the alerts; T64.8 checks the alert of the API on the real store and Postgres. Both fail on the code before the fix. Family of [E-118](#e-118) and [E-119](#e-119): a path only a human would exercise, never run by a test.

<a id="e-122"></a>
### E-122 A hyperparameter search with NaN scores chose its value in silence, or stopped the month with an obscure error

Date: 2026-12-14 · Step: F7c (audit of the code, family "silent failures") · Severity: major (a champion candidate chosen at random, with no trace)

- **Symptom**: none seen in a run. [E-065](#e-065) had named it for the ridge and left it open: the grids of the logistic regression (PD) and of the ridge (LGD) take `max` over the scores of the inner validation, and a NaN is never greater nor smaller than anything, so a NaN in front kept that value of the grid whatever the others scored. The two LightGBM searches (Optuna) left a NaN trial out in silence, and with every trial NaN stopped the month with `No trials are completed yet`.
- **Cause**: a NaN score comes from the data, never from one value of a parameter: an inner validation with one class only (no AUC) or with rows that have no prediction ([E-065](#e-065)). Nothing checked for it.
- **Fix**: one function, `train.best`, chooses for the four searches: the best trial among those with a score, with a warning when some had none; with none it raises `SearchError`, naming the search. The monthly flow keeps the champion of that model for the month, records an alert `training_skipped` (error) and goes on; the next retraining month tries again ([D-226](decisions.md#d-226)). With no champion yet, the grade baseline becomes the champion, as when the first model does not beat it ([D-090](decisions.md#d-090)).
- **Prevention**: T7.6 (the choice, and each search on made-up data whose inner validation has one class or no prediction) and T16.13 (the month with a PD search that has no score: completed, champion kept, one alert; with no champion yet, the baseline made champion).

<a id="e-123"></a>
### E-123 Two advances of the clock could run at once and live the same month twice

Date: 2026-12-14 · Step: F7c (audit of the code, family "timing and races") · Severity: major (in a demo, a double click on Run)

- **Symptom**: none seen yet. Found by reading the code: nothing kept two runs of `advance`, or `advance` and `replay`, from running together. A double click on Run in Prefect, which is how a live month of a demo starts (T47.3), would do it.
- **Cause**: each advance reads the last month done and lives the next one; two at once read the same month and both publish it, invest (the check of a month already invested is not atomic) and train. In AWS the clock has 3 GB and a month of 2018 needs close to that, so the likely end is a clock killed for memory in the middle of the month; on a larger machine, purchases or promotions twice.
- **Fix**: each advance, the ones inside `replay` too, takes an advisory lock of Postgres when it starts and does not wait: if another advance holds it, it fails at once with "another advance is running" and does nothing ([D-227](decisions.md#d-227)). The lock belongs to the connection, so a process that dies frees it.
- **Prevention**: T17.10, in the clock story, with the lock held from another connection.

<a id="e-124"></a>
### E-124 The clock of a demo had 3 GB: a live month that retrains was killed for memory 7 seconds into its training set

Date: 2026-12-14 · Step: F7c (local rehearsal of a demo from the photo, family "local against AWS") · Severity: major (any retraining in a demo, by the calendar or by an alert, ends the same way)

- **Symptom**: in the rehearsal with the sizes of AWS, the month 2018-12 raised a `performance_drop` alert, which triggers a retraining ([D-165](decisions.md#d-165)). Seven seconds into the task `version` the clock passed its 3 GB and the kernel killed it (OOMKilled). Prefect marked the month Crashed and the clock stayed in 2018-11; nothing was lost or done twice.
- **Cause**: the clock runs the monthly flow in its own process, training included ([E-056](#e-056)). The photo was built with a clock of 4 vCPU and 8 GB ([D-205](decisions.md#d-205)), where the peak of 3.0 to 3.1 GB went unnoticed, sampled every 5 seconds. A demo kept 1 vCPU and 3 GB, and the only live month run in AWS (T47.3, 2018-11) does not retrain. Measured again with 8 GB, from the counter of the container itself: a peak of 3.7 GB, and 38 minutes for the PD with 4 vCPU (72 minutes for the whole month).
- **Fix**: the clock has 4 vCPU and 8 GB in every session ([D-229](decisions.md#d-229)); compose gives it the same 8 GB (T42.11).
- **Prevention**: T42.8 and T46.4 fix the size of the clock and of the services in both kinds of demo, T46.11 the quota a demo needs. A peak is read from the counter of the container, not from samples. The rehearsal of a demo includes a month that retrains.

<a id="e-125"></a>
### E-125 The reference of a new pair explained again some 500,000 past loans and threw the explanations away: 38 minutes of a live month on 1 vCPU

Date: 2026-12-14 · Step: F7c (local rehearsal of a demo from the photo, family "local against AWS") · Severity: major (a live month of a demo four times longer after any change of champion)

- **Symptom**: in the rehearsal, the month 2018-12 after a rollback spent 37.8 minutes in the task `monitor`, with the clock at 100% of its 1 vCPU; the month before, with no new pair, took 6 seconds there.
- **Cause**: the first month a pair of champions answers, `monitor` builds its reference ([D-142](decisions.md#d-142)): the listings of the 12 months before its cutoff, scored by the new pair. To score exactly as the API does, the reference called the API's own `score`, which also explains every loan (SHAP and the four reasons). The reference keeps only bins of the features, the PD, the LGD and the expected loss, so the explanations of some 500,000 past loans were computed and thrown away. The photo was built with a clock of 4 vCPU, where it went unnoticed.
- **Fix**: the reference uses the API's own `build_features` and `risk`, with no explanation ([D-228](decisions.md#d-228)). The loans of each month keep their explanations, given once by the API when they arrive.
- **Prevention**: T24.2 still checks that the reference scores each loan exactly as the API stored it. The rehearsal measures the month after a new pair again.

<a id="e-126"></a>
### E-126 A task whose process was killed left no trace: no failed row, no alert, 0 failed attempts in Grafana

Date: 2026-12-14 · Step: F7c (local rehearsal of a demo, family "silent failures") · Severity: major (the failure that ended T47.3 in AWS left nothing in the database)

- **Symptom**: after the clock was killed for memory in 2018-12 ([E-124](#e-124)), the panel "Failed attempts" showed 0 and no alert was recorded. Only "Last month processed", stuck in the month before, and Prefect, which marked the run Crashed, showed it. In AWS, T47.3 ended the same way ([E-119](#e-119)), and its logs were destroyed with the session.
- **Cause**: each task wrote its row of `ops.task_runs` when it ended, well or with an exception ([D-154](decisions.md#d-154)). A process killed by the kernel or by ECS runs no more code, so it wrote nothing.
- **Fix**: a task writes its row when it starts, as running, and says every minute that it is alive (`seen`). A running row silent for 5 minutes belongs to a process that died: Grafana counts it as failed at once, and the next task to start, of any flow, marks it failed with the error "the process died before the task ended" and records an alert `task_killed` of error, once per row ([D-230](decisions.md#d-230)). A panel shows the task running now.
- **Prevention**: T16.14 kills a real process in the middle of a task; T31.1 checks that a month leaves no row running; T30.4 keeps the kinds of alert of the code and of the database the same.

<a id="e-127"></a>
### E-127 The clock's own tasks, publish and invest, left no row and no alert when they failed

Date: 2026-12-14 · Step: F7c (local rehearsal of a demo, family "silent failures") · Severity: major (the investor is the longest task of a month that does not retrain: 6.6 minutes in AWS)

- **Symptom**: in the rehearsal, 2019-04 failed in the task `invest` ([E-128](#e-128)), and no alert and no row of `ops.task_runs` said so: only Prefect knew. The panel "Seconds per task" never showed the investor either.
- **Cause**: [D-154](decisions.md#d-154) recorded the tasks of the monthly flow only, and only the monthly flow had the hook that writes `flow_failed`. The flows of the clock, `advance` and `replay`, and their tasks `publish` and `invest`, came later ([D-107](decisions.md#d-107), [D-123](decisions.md#d-123)) and were left out.
- **Fix**: `publish` and `invest` are recorded like the others, with the beat of [D-230](decisions.md#d-230), under the flow `advance`; `advance` and `replay` write `flow_failed` when they fail, except for a refusal (another advance runs, [D-227](decisions.md#d-227); the world has ended, [D-231](decisions.md#d-231)) and when a flow inside them already alerted the same failure ([D-232](decisions.md#d-232)).
- **Prevention**: T17.7 (one alert per failure, the investor's too), T31.1 (the clock's tasks leave their rows), T17.10 and T17.11 (a refusal alerts nothing), T27.4 (no second alert for a failure of the monthly flow).

<a id="e-128"></a>
### E-128 Past the end of the source, the clock failed with a cryptic FileNotFoundError at every click

Date: 2026-12-14 · Step: F7c (local rehearsal of a demo, family "real data shapes") · Severity: minor (a demo from the photo, at its sixth click)

- **Symptom**: in the rehearsal, 2019-04 failed in the task `invest` with `FileNotFoundError: .../landing/2019-04/listings.csv.gz`; the clock stayed in 2019-03 and every later click failed the same way. Nothing said that the world had ended. Before that, 2019-01 to 2019-03 ran, but with no new loans the investor bought 0 of its K and the panel of the shortfall showed 100%.
- **Cause**: the clock had no last month. The source holds listings up to 2018-12 and outcomes up to its snapshot, 2019-03; past it `publish` wrote nothing and still ended well, and the investor found no file. The months 2019-01 to 2019-03 had never been run (the exam of the thresholds stopped in 2018-12).
- **Fix**: the world ends in its last month with new loans, read from the source (2018-12 for the real one). An advance past it, or a replay asked to reach past it, refuses at once with a clear message, before anything is published ([D-231](decisions.md#d-231)).
- **Prevention**: T17.11.

<a id="e-129"></a>
### E-129 Three bootstraps dropped a resample with no value in silence

Date: 2026-12-14 · Step: F7c (audit of the code, family "silent failures") · Severity: minor (latent: never happened)

- **Symptom**: none seen. Reading the code: the paired bootstrap and the interval of one metric (`credit_risk.compare`) and the interval of the corrections of the buy rule (`credit_risk.value`, [D-309](decisions.md#d-309)) took their percentiles with `np.nanpercentile`. A resample where the metric has no value (an AUC with no default, a share of nothing owed) was dropped without a word: the interval would rest on fewer resamples, and with all of them NaN it would be NaN, so every comparison would read "not better" and "not worse".
- **Cause**: `nanpercentile` was chosen as a safe default. The callers prevent the case by design (resamples keep the number of defaults, segments are merged up to 50 events, monitoring computes an AUC only with both outcomes, every real loan owes interest), so it hid nothing so far: the 3,655 metrics and intervals of the local rehearsal in MLflow (2014 to 2019) hold no NaN.
- **Fix**: one function, `compare.percentiles`, takes the percentiles of every bootstrap and raises `BootstrapError` naming the quantity and how many resamples gave no value. A month that met it would fail with its `flow_failed` alert instead of deciding on a thinner interval ([D-233](decisions.md#d-233)).
- **Prevention**: T9.5 (the three bootstraps with a real case each) and T9.6 (no module of the package calls a numpy function that drops NaN).

<a id="e-130"></a>
### E-130 In compose, a restarted worker or clock looked healthy before it served anything

Date: 2026-12-14 · Step: F7c (audit of the code, family "leftover state") · Severity: minor (local only)

- **Symptom**: none seen. Reading the code: the worker and the clock waited for the Prefect server first and deleted their ready file ([D-222](decisions.md#d-222)) only when they registered their deployments. In compose a container that Docker restarts (the clock killed by its memory limit, [E-124](#e-124)) keeps its `/tmp`, so the file of the earlier start made it healthy for as long as it waited.
- **Cause**: the file was deleted inside `register`, after the wait, and each of the two processes repeated the steps of its start. In ECS a restarted task is a new container with an empty `/tmp`, so it never happened there.
- **Fix**: one function, `flows.start_serving`, used by the worker and the clock: it deletes the file first of all, then waits for the server, builds and registers the deployments, which writes the file again ([D-234](decisions.md#d-234)).
- **Prevention**: T16.12 (a file left by an earlier start is gone before the wait).

<a id="e-131"></a>
### E-131 In AWS the two panels of the API showed "No data" again: the browser ignored their own time

Date: 2026-12-20 · Step: F7c (found in the demo session in AWS, T47.3) · Severity: major (a dashboard that shows nothing in a demo)

- **Symptom**: after the live month 2018-11, "Latency of the predictions" and "Answers by status" still showed "No data", while `serving.requests` held 2,242 rows of the last two days (read through Explore). With the time picker on "Last 7 days" they showed them.
- **Cause**: the panels had their own time (`timeFrom: 7d`) inside a dashboard of fixed time (2013 to 2019, [D-152](decisions.md#d-152)). Grafana 13.3.2 ignores the time of a panel when the time of the dashboard is fixed, so the page asked for 2013 to 2019. Reproduced locally with the same image and a real browser; with a relative time of the dashboard, the time of the panel is applied. The cause guessed in [E-120](#e-120) (a slow database) was wrong, and the check of every panel in the local rehearsal (F7c) sent the 7 days itself to the API of Grafana, so it could not see it.
- **Fix**: a dashboard of its own for the API, in real time ([D-236](decisions.md#d-236)).
- **Prevention**: T32.8 opens the five dashboards in a real browser and checks the time each page asks for and that the panels of the requests get the request of a moment ago; T32.9, no panel has a time of its own and each dashboard has one kind of time. Lesson: what a person sees is checked in a browser, not through the API behind it.

<a id="e-132"></a>
### E-132 The dashed lines of the alert thresholds were out of their axis, never seen

Date: 2026-12-20 · Step: F7c (found in the demo session in AWS) · Severity: minor

- **Symptom**: the row "Drift of the predictions (alerts above the dashed lines)" showed no dashed line: the largest PSI of 2014 to 2018 was 0.07 for the PD and 0.10 for the LGD, against thresholds 0.25 and 0.15.
- **Cause**: Grafana fits the axis to the data, and a threshold line out of the range is not drawn. The line of observed over expected at 1 showed only because its data went down to 1.01.
- **Fix**: soft axis ranges that include the thresholds ([D-237](decisions.md#d-237)).
- **Prevention**: T32.10, every drawn threshold inside its axis and equal to the alert threshold of `thresholds.toml`.

<a id="e-133"></a>
### E-133 In AWS the pages of runs and models of MLflow failed

Date: 2026-12-20 · Step: F7c (found in the demo session in AWS) · Severity: major (the interface of MLflow unusable in a demo; the system itself unaffected)

- **Symptom**: the list of runs of an experiment answered "Request error INTERNAL_ERROR" and the page of models "You do not have permission to access this resource". The API, the worker and the clock used MLflow as usual.
- **Cause**: MLflow 3.18 refuses with 403 every POST to its API whose `Origin` is neither localhost nor in `MLFLOW_SERVER_CORS_ALLOWED_ORIGINS`, and its pages search with POST. The browser came from the address of CloudFront. Locally it comes from localhost, allowed by default, so no test or rehearsal saw it; the clients of the system send no `Origin`.
- **Fix**: the task of MLflow in ECS allows the address of its CloudFront ([D-238](decisions.md#d-238)).
- **Prevention**: T42.15 (the value in Terraform, exactly that address) and T42.16 (our server, started as in ECS, answers that origin and refuses another).

<a id="e-134"></a>
### E-134 The images of main were not published after #90 and #91: new vulnerabilities blocked the gate, and nobody saw it

Date: 2026-12-20 · Step: F8 (found on the run of main after #91) · Severity: major (the fixes of #91 in the Grafana image never reached GHCR; the next `aws-up` would have run the images of 124aad5)

- **Symptom**: the job `publish (GHCR)` of main failed in its step Trivy after the merge of #90 (run 50611135643) and of #91 (run 50656040150). The pull requests were green, because Trivy runs only before a publication. The first failure went unnoticed for eight hours.
- **Cause**: 9 new HIGH findings in the Debian packages of the `serve` image (dpkg, glibc, sqlite three times, zstd, shadow), two of them because their exceptions expired that very day (2026-12-20). The step stops at the first image that fails, so the findings of `train` (krb5, and the Go of dbmate) and of the Grafana image (busybox, and the Go of Grafana and its plugin) were only seen by scanning them locally: 21 findings in all. The exceptions of the other entries expired on 2026-12-22, two days later, which would have blocked every publication again. [D-235](decisions.md#d-235) froze the versions but kept the gate blocking, without planning for the findings that keep appearing.
- **Fix**: [D-239](decisions.md#d-239). The base image moves to the newest digest of `python:3.12.16-slim-trixie`, which carries the fixes of glibc, zstd and shadow ([D-038](decisions.md#d-038): wait for the official image, which had been rebuilt). The findings left have no fix in Debian 13 or in any released dbmate (2.39.0) or Grafana (13.3.3), checked by scanning those images: each is listed in `.trivyignore.yaml` with its reason, and every entry expires on 2027-01-31. The two exceptions the new image no longer needs are removed. Before the pull request, locally: the three images pass the gate; every model of the rehearsal photo (106 PD, 87 LGD, 23 buy rules) gives the same PD, LGD and explanations bit for bit on 3,000 real listings in the old and the new `serve` image; and LightGBM and the logistic regression train to the same predictions bit for bit in the old and the new `train` image.
- **Prevention**: [D-240](decisions.md#d-240): the same gate runs on every pull request, after the images are built, and scans every image before it fails (T22.2). A failed run of main is still checked the day it fails, after every merge.

<a id="e-135"></a>
### E-135 The first file of the demo on real data was refused by its own closed list of fields

Date: 2026-12-20 · Step: F8 (8.2, before the pull request) · Severity: minor (nothing was written or published)

- **Symptom**: the first export of the demo on the photo of the second rehearsal checked the measurement, the labels, the directions and the cutoffs of 46 loans, and then refused to write the file: "fields outside the closed list: ['model']".
- **Cause**: the closed list of keys of the file (T69.13) was written by hand and lacked `model`, the key of the model investor in the summary of `result.json` that the page shows (it had `grade` only because a loan also has a grade).
- **Fix**: `model` added to the list. The unit test of a full file (T69.14) builds the same summary, so it would have caught it too; it was written in the same hour.
- **Prevention**: the check worked as meant: an unexpected key stops the export instead of reaching a public page. The export always runs on real data before its pull request.

<a id="e-136"></a>
### E-136 The map of the loans drew no dots: its links were made as HTML inside the SVG

Date: 2026-12-21 · Step: F8 (8.3, before the pull request) · Severity: minor (nothing was published)

- **Symptom**: on the first screenshot of the page of the loans, the map had its axes and no dot.
- **Cause**: each dot is a link to its loan; the helper that builds elements made the link `<a>` in the namespace of HTML, and an SVG does not draw what is inside an HTML element.
- **Fix**: the helper makes an element of SVG for a tag written `svg:a`.
- **Prevention**: T70.3 checks that the map has one drawn dot per loan, with its colour, size and link.

<a id="e-137"></a>
### E-137 The filters of the loans hid nothing: a rule of layout overrode `hidden`

Date: 2026-12-21 · Step: F8 (8.3, before the pull request) · Severity: minor (nothing was published)

- **Symptom**: pressing a filter changed the count shown, but every card stayed on the page.
- **Cause**: the cards are hidden with the attribute `hidden`, and the rule `display: flex` of a card weighs more than the browser's own rule for `hidden`.
- **Fix**: one rule of the site, `[hidden] { display: none !important; }`.
- **Prevention**: T70.3 counts the cards a visitor sees for each filter, after showing them all.

<a id="e-138"></a>
### E-138 The key of a figure of "How it works" was missing: lists inside lists were not drawn

Date: 2026-12-21 · Step: F8 (8.3, before the pull request) · Severity: minor (nothing was published)

- **Symptom**: on a screenshot, the key of the figure "Buy as they come" was empty.
- **Cause**: the key was a list of lists of elements; the helper flattened the children only one level, and wrote the inner lists as text.
- **Fix**: the helper flattens the children at any depth, for every page.
- **Prevention**: found on the screenshots taken at each page; the change in the helper removes the cause for all pages.

<a id="e-139"></a>
### E-139 Accessibility: white text on sage and on red had too little contrast, and the map hid its links from screen readers

Date: 2026-12-21 · Step: F8 (8.3, before the pull request) · Severity: minor (nothing was published)

- **Symptom**: the first run of T70.8 (axe-core) found serious faults on three pages: white on the sage of the grade (1.9:1), white on the red of a bad buy (4.0:1), red on the light pink of the table of the fair comparison, and a map of role `img` that held links.
- **Cause**: the colours were chosen by eye on the design canvas; nothing measured them. A drawing of role `img` tells screen readers it holds nothing to use, but its dots are links.
- **Fix**: dark ink on sage; the red is #bf4526 (5.1:1 on white); the map is a `group` with a label.
- **Prevention**: T70.8 runs axe-core on every page and on one loan of every kind (its colours change with the decisions), with a slider moved.

<a id="e-140"></a>
### E-140 On a phone two labels of the time lines went past the screen or were cut

Date: 2026-12-21 · Step: F8 (8.3, before the pull request) · Severity: minor (nothing was published)

- **Symptom**: at 390 pixels the first page was 429 pixels wide (the label of the clean test), and in "How it works" the label "to 2018" was cut.
- **Cause**: labels on one line, placed for the width of a laptop.
- **Fix**: the label of the test ends where the test ends; short labels and less padding on phones.
- **Prevention**: T70.9 opens every page at 390 and 1280 pixels and fails on a page wider than the screen or a text cut by its box.

<a id="e-141"></a>
### E-141 Every page asked for an icon that did not exist

Date: 2026-12-21 · Step: F8 (8.3, before the pull request) · Severity: minor (nothing was published)

- **Symptom**: the first run of T70.1 found a request answered 404 on every page.
- **Cause**: with no icon named, the browser asks for `/favicon.ico`.
- **Fix**: a small icon of the site, `assets/favicon.svg`, named in every page.
- **Prevention**: T70.1 fails on any failed request.

<a id="e-142"></a>
### E-142 The page of a loan could show two expected returns for the system: the API's answer and the measurement's rounded score

Date: 2026-12-21 · Step: F8 (8.3, before the pull request) · Severity: minor (nothing was published)

- **Symptom**: writing T70.4, 2 of the 300 loans showed one expected return in "Judged" and another, one tenth of a point away, beside the system's bar.
- **Cause**: the first comes from the API, the second from the measurement, which rounds scores to five decimals ([E-206](#e-206)); rounding to one decimal for the page can fall on either side.
- **Fix**: the page shows the API's answer everywhere. No decision changes: the closest loan to its bar is 0.0002 away, and the rounding moves at most 0.000005.
- **Prevention**: T70.4 compares every number of every loan with the file; T70.5 checks that the decision shown for the real loan is the measurement's.

<a id="e-143"></a>
### E-143 The weekly reproducibility check failed for two weeks: its reference still held the metrics the buy rule logged before the new rule

Date: 2026-12-21 · Step: F8 (found on main) · Severity: minor (no result changed; the check was blind for two weeks)

- **Symptom**: the scheduled workflow `reproducibility` failed on 2026-12-15 and again on 2026-12-21, both times in T38.5 on the run `buy rule pd v2 lgd v1`: the reference expected `net_return` with its interval, the system logged 42 other metrics. The first failure went unseen.
- **Cause**: the new buy rule ([D-309](decisions.md#d-309), F7b PR #60, 2026-12-10) logs the shares `a` and `c` by grade with their intervals instead of the old net return. Nothing in a pull request runs the real path up to T0, so the stale reference in `reports/reproducibility/t0.json` was only met by the weekly run, days later; the alternative (C) rejected in [D-176](decisions.md#d-176) had named exactly this risk for the weekly run alone. Everything else matched: the training set of T0, the champions and every metric of every PD and LGD run.
- **Fix**: the reference of the buy rule run holds the 42 metrics the run of 2026-12-21 logged; the rest of the file is unchanged.
- **Prevention**: [D-254](decisions.md#d-254): the real path up to T0 (T38.5) runs on every pull request and before publishing, with the file from the cache of Actions, so a change to what the system trains or logs fails in its own pull request; T38.6 guards that wiring.

<a id="e-144"></a>
### E-144 The secret scan of CI stopped #100: the name of a password looked like a password, and the check before the push had looked at nothing

Date: 2026-12-22 · Step: F8, step 8.5 · Severity: minor (no secret was written; the merge was blocked, as it should be)

- **Symptom**: the job `secrets` of #100 failed with four findings of the rule `hashicorp-tf-password` in `infra/system/services.tf`.
- **Cause**: two. (1) The key `password = "demo-password"` holds the name of the parameter where the password of the session is kept, not a password, and the rule cannot tell. (2) The work in progress was committed with the hooks off, and pre-commit was run later over that commit: its gitleaks reads only what is staged, so with nothing staged it passed without reading a line.
- **Fix**: the key is called `asks_for`. The commit was not merged, so the branch was written again as one commit without it, instead of adding an exception that would stay in the repository.
- **Prevention**: no commit with the hooks off. A commit already made is checked with `gitleaks git --log-opts="origin/main..HEAD"`, which reads the history as CI does.

<a id="e-145"></a>
### E-145 A vulnerability published overnight in LightGBM stopped the images of #100

Date: 2026-12-22 · Step: F8 (found on the run of main after #100) · Severity: minor (nothing published was unsafe for this system; the images of #100 waited for this fix)

- **Symptom**: the job `integration` of main (run 50949905207) passed its 186 tests and failed in its step Trivy: CVE-2026-92786, HIGH, in `serve` and `train`. The pull request had passed the same step half an hour before.
- **Cause**: the finding entered the database of Trivy between the two runs. LightGBM up to 4.7.0, the newest release, does not check the node numbers of a model file, so a crafted file can write out of bounds while a prediction is explained. There is no fixed version.
- **Fix**: an exception with its reason, until 2027-01-31, as for every finding with no fix ([D-029](decisions.md#d-029), [D-239](decisions.md#d-239)). The system loads only the models it trained, from its own registry, and those files are pickles, which already need that trust; no endpoint takes a model.
- **Prevention**: none for a finding published between two runs: the gate did its job ([D-240](decisions.md#d-240)). Every run of main is checked after the merge, which is how this one was found.

<a id="e-146"></a>
### E-146 Five more vulnerabilities with no fix stopped the images again, on the run after #101

Date: 2026-12-22 · Step: F8 (found on the run of main after #101) · Severity: minor (nothing published was unsafe for this system; the images of the step 8.5 waited)

- **Symptom**: the job `integration` of main (run 51010726498) passed its 186 tests and failed in its step Trivy, as after #100 ([E-145](#e-145)): CVE-2026-146838 (glibc, in `serve` and `train`), and in `train` CVE-2026-144713 (Kerberos libraries) and CVE-2026-111182, CVE-2026-111186 and CVE-2026-120506 (orjson, a dependency of Prefect; the last one CRITICAL). The pull request had passed the same step.
- **Cause**: the five entered the database of Trivy after the scan of the pull request, and none has a fixed version. The fix of [E-145](#e-145) was an exception for one finding; the cause was the rule itself, which also blocked on what cannot be fixed.
- **Fix**: the gate blocks only on findings with a fixed version ([D-265](decisions.md#d-265)). The 18 exceptions that the rule makes unnecessary are removed. Checked on the three images: 34 findings, 12 with a fix, all 12 with their exception.
- **Prevention**: T22.2 checks that the gate leaves out the findings with no fix and that the weekly scan still shows them.

<a id="e-147"></a>
### E-147 The registry of GitHub answered "unknown blob" again and the images of main were not published

Date: 2026-12-22 · Step: F8, step 8.6 (after PR #103) · Severity: minor (main had no images of its commit until the job ran again; nothing was published by halves)

- **Symptom**: after PR #103 merged, every job of CI on main passed, Trivy found nothing, and `publish (GHCR)` stopped at the first image: `publish: cannot push ghcr.io/juangarridogarcia/credit-risk-serve:sha-f18742c: unknown blob`.
- **Cause**: the same as in [E-108](#e-108): the registry lost a layer while it was being pushed. PR #103 changed only documents and pictures.
- **Fix**: the failed job was run again.
- **Prevention**: [D-267](decisions.md#d-267): the publisher repeats by itself a call to the registry that fails for a reason that passes, up to three times (T22.8). If the registry fails for longer than that, the job still stops and has to be run again by hand.

<a id="e-148"></a>
### E-148 The alerts reached the phone, but nobody could read them: Grafana's default text

Date: 2026-12-29 · Step: F8, step 8.5 (first session with the bot) · Severity: minor (every alert arrived, on time and once)

- **Symptom**: the four alerts of the session arrived within the minute, each as a long block: `**Firing**` with its asterisks, `Value: A=1, B=1`, every label with its technical name and two links of several lines.
- **Cause**: the contact point of Telegram had no `message`, so Grafana used its default text, written for engineers. The tests delivered to a webhook and read its labels, never the text a person reads.
- **Fix**: [D-268](decisions.md#d-268): a headline and one plain sentence, the same for both channels.
- **Prevention**: T32.4 compares the whole text that Grafana delivers, symbols that Telegram refuses included, and T32.11 checks that the bot sends that same text. How it looks on a phone is seen in the next session in AWS.

<a id="e-200"></a>
### E-200 In CI, T65.5 failed inside the test image: the dashboards were not copied into it

Date: 2026-12-10 · Step: F7b (PR #60) · Severity: minor

- **Symptom**: the job `image (unit tests on the installed package)` of PR #60 failed: T65.5 reads `grafana/dashboards/business.json`, and in the test image there was no such folder. In the cloud machine it passed, because there the tests run from the repository.
- **Cause**: the same family as [E-063](#e-063), [E-069](#e-069), [E-071](#e-071) and [E-073](#e-073): a new unit test reads a file of the repository that the test stage does not copy. T66.5 would have met the same with `reports/business_value/result.json` once the result exists.
- **Fix**: `.dockerignore` lets in `grafana/dashboards/` and `reports/business_value/` (kept in git by an empty `.gitkeep` until the result exists), and the test stage copies both, with a comment naming the tests that read them. They never reach the images that are shipped.
- **Prevention**: the job `image` caught it before the merge, as designed ([D-174](decisions.md#d-174)). The rule of [E-073](#e-073) stands: a new unit test that reads a file of the repository must add it to the test stage.

<a id="e-201"></a>
### E-201 With the database down the API answered 500 instead of 503: it reads the threshold of the month before saving

Date: 2026-12-10 · Step: F7b (PR #60) · Severity: major (a client would see an internal error instead of "try again later")

- **Symptom**: in CI, T18.6 (`test_with_postgres_down_nothing_is_predicted`) got 500 instead of 503.
- **Cause**: since [D-312](decisions.md#d-312) the API reads the threshold of the listing month from `serving.thresholds` while scoring, before saving. With no database that read raised `PoolTimeout`, which only the save step turned into a 503.
- **Fix**: the read of the threshold turns a lost database into the same 503 as the save, "nothing was predicted". Nothing is stored, as before.
- **Prevention**: T18.6 caught it. Any new read of the database on the path of a prediction must answer 503 when the database is down.

<a id="e-202"></a>
### E-202 The measurement left out loans with no known outcome before deciding the purchases, which changed what each investor bought

Date: 2026-12-10 · Step: F7b (PR #60) · Severity: major (it would have changed the result of the single measurement)

- **Symptom**: in CI, T66.6 failed with "the thresholds of the system do not give back what it bought".
- **Cause**: the measurement (and the monthly table, `monitoring/ladder.py`) built its set of loans only from those with a known outcome, and then bought in id order up to K inside that set. A loan bought that month but still without an outcome was missing, so the next loans in id order took its place: the investors bought loans they never bought.
- **Fix**: each investor decides on every eligible loan of the month, exactly as the system did; only then are the notes whose outcome is not known set aside, counted as idle money ([D-314](decisions.md#d-314)). The interval of the headline still comes from the bootstrap of the loans with a known outcome (0.1% are missing in the holdout).
- **Prevention**: the integrity check that raised it stays inside the measurement: the threshold of the system must give back exactly its purchases, or nothing is measured.

<a id="e-203"></a>
### E-203 The shortfall check failed on the golden photo: the volume of each month changes too much for the threshold of the month before

Date: 2026-12-13 · Step: F7b · Severity: major (it stopped the single measurement; no return was read)

- **Symptom**: the run 49169673521 of `business-value` restored the golden photo, matched the fingerprint of the rehearsal in all 57 months, and stopped at the check of [D-310](decisions.md#d-310): mean monthly shortfall of K 12.17% for the model, 8.09% for the grade and 10.38% for random, and a gap of 5.26% of money invested between model and grade (limits 5% and 2%). Nothing was measured and the run does not count (T67.1).
- **Cause**: the first guess, that the system bought K among loans of 36 and 60 months while the measurement counts 36 only, was wrong: every eligible loan of 2015 is of 36 months. The real cause is in the design of [D-304](decisions.md#d-304): the threshold is the K-th score of the month before, and the number of listings changes a lot from month to month (2015-02 had 16,023 scored loans against 23,632 in 2015-01). In a smaller month fewer than K loans reach the threshold. The check was designed for this and stopped the measurement; what failed is the size of the fallback fixed in advance (1.1 x K), which counting shows would not pass either.
- **Fix**: [D-317](decisions.md#d-317): the threshold aims at 1.4 x K and buying still stops at K, chosen from counts only (`reports/business_value/shortfall-diagnosis/`). The photo is not built again: the measurement recomputes the thresholds from the scores it keeps ([D-318](decisions.md#d-318)), and the system aims at 1.4 x K from 2018-12 ([D-319](decisions.md#d-319)).
- **Prevention**: the check stays first in the measurement and reads counts only. A failure of the check is studied from counts on the rehearsal's database (read-only) before anything else, as here. The rehearsal could have shown it before building in AWS: the counts of `counts.sql` need no outcome, so a future rule is checked on the rehearsal's database before the golden photo is built.

<a id="e-204"></a>
### E-204 The aim times K was rounded up after a floating point error: 1.1 x 50 gave the 56th best score, not the 55th

Date: 2026-12-13 · Step: F7b · Severity: minor (found while preparing [D-317](decisions.md#d-317); it never reached a measurement)

- **Symptom**: `math.ceil(1.1 * 50)` is 56: in floating point `1.1 * 50` is 55.00000000000001. For K up to 20,000 it happens with 925 values of K at 1.1 and never at 1.2, 1.3, 1.4 or 1.5. The system always aimed at 1.0, where it cannot happen; only the fallback of [D-310](decisions.md#d-310) would have been hit.
- **Cause**: `value.threshold` took `ceil(aim * k)` directly.
- **Fix**: the product is rounded to 9 decimal places before the ceiling.
- **Prevention**: T61.6 checks that the threshold of 1.1 x 50 on 100 scores is the 55th best.

<a id="e-205"></a>
### E-205 The files of the rehearsal did not give back the photo's thresholds bit for bit: models trained on other machines

Date: 2026-12-13 · Step: F7b · Severity: minor (it stopped the measurement before any outcome was read; the run does not count)

- **Symptom**: the run 49180740289 of `business-value`, after #75, restored the photo and matched the fingerprint in all 57 months, then stopped: "2015-02-01: the scores of the month before do not give back the threshold the system stored".
- **Cause**: 2015-02 is the first month whose pair changed, so its scores come from a file of the local rehearsal ([D-318](decisions.md#d-318)). The fingerprint compares floats rounded to 9 decimals, and there the pair, K, the eligible loans and the threshold are identical; so the difference is past the ninth decimal. The models of the photo were trained in AWS and those of the rehearsal on the cloud machine, and LightGBM can differ in the last digits from one CPU to another, as [D-316](decisions.md#d-316) already warned. The check of T66.8 asked for equality bit for bit between two machines, which cannot be promised. The months whose scores come from the photo itself were not affected.
- **Fix**: the check compares the threshold to 9 decimals, the precision at which the fingerprint declared the photo identical to the rehearsal, and the eligible count exactly. A guard stops the measurement when a loan of a month whose threshold came from a file is within 1e-9 of it, twice the most two values equal to 9 decimals can differ, so no purchase can change side (T66.12).
- **Prevention**: a check between two machines is written at the precision their agreement was shown at (the fingerprint), never bit for bit. The guard of the edge was replaced the next day by rounding every score to 5 decimals ([E-206](#e-206)).

<a id="e-206"></a>
### E-206 The guard of the edge stopped the measurement on the grade investor, whose score takes one value per sub-grade

Date: 2026-12-14 · Step: F7b · Severity: minor (it stopped the measurement before any outcome was read; the run does not count)

- **Symptom**: the run 49186363471, after #77, stopped: "loans on the edge of a threshold taken from a file: ['2015-02 grade', '2015-08 grade']".
- **Cause**: the score of the grade investor uses the PD and LGD of the grade only, so it takes about 37 values, one per sub-grade (1,733 loans share one value in 2015-01). Its threshold always sits on a value shared by hundreds of loans of the month. The guard ([E-205](#e-205)) did its job: a difference at the twelfth decimal between the file and the photo could have left a whole sub-grade out. It was designed with continuous scores in mind, like the model's.
- **Fix**: no decision of money turns on the ninth decimal. The measurement rounds every score and threshold of the three investors to 5 decimals and decides on them (`pair_change.DECIMALS`); the check against the photo compares to 5 decimals; the guard is removed. A sub-grade gets the same value in the file and in the photo, and its ties are bought (at or above the threshold) as the system does. A few model and random loans less than 0.00001 below a threshold now tie with it, the same rule for the three investors. What the system bought is still checked on the exact scores.
- **Prevention**: before writing a check on scores, look at how they are distributed: some are discrete.

<a id="e-207"></a>
### E-207 The check of the system's purchases looked at the 36 month loans only, and ran after the holdout's outcomes were read

Date: 2026-12-14 · Step: F7b · Severity: major (three official runs failed one after the other; this one after reading the holdout's outcomes in memory, though nothing was printed or written)

- **Symptom**: the run 49193232609, after #78, passed the fingerprint, the files, the shortfall check and the holdout, then failed in the months after it: "the thresholds of the system do not give back what it bought".
- **Cause**: two. (1) The system buys among every eligible loan of the month, of 36 and 60 months; the measurement looks only at the 36 month loans ([D-305](decisions.md#d-305)), and the check of the purchases used that set too. In 2015 every eligible loan was of 36 months, so it passed; from 2016 a 60 month loan bought takes a place of K, and the check bought a 36 month loan in its place. (2) The checks of the months after the holdout ran after the holdout's outcomes were read, so a failure there came late, and each failure cost a pull request, its CI and a run on GitHub.
- **Fix**: the purchases are checked on every eligible loan of both terms, as the system bought them; the investors still decide among the 36 month loans. Every check of every month (holdout and later) runs first, before any outcome (`checks`); `--checks-only` runs them alone and reads nothing. Before the next official run, `--checks-only` ran on the local rehearsal, whose decisions equal the photo's.
- **Prevention**: a single-use run gets a dry run of all its checks on the rehearsal first, the same code up to the point where it would read outcomes. T66.13 and T66.14.
