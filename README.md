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
<a href="https://juangarridogarcia.github.io/credit-risk-mlops/"><img src="docs/images/text/button-demo.png" height="44" alt="Open the live demo"></a>&nbsp;
<a href="#deployed-not-just-trained"><img src="docs/images/text/button-architecture.png" height="44" alt="Architecture"></a>&nbsp;
<a href="#does-it-earn-more"><img src="docs/images/text/button-results.png" height="44" alt="Results"></a>&nbsp;
<a href="#run-it-yourself"><img src="docs/images/text/button-run.png" height="44" alt="Run it"></a>&nbsp;
<a href="docs/technical.md"><img src="docs/images/text/button-technical.png" height="44" alt="Technical document"></a>
</p>

<a id="the-whole-system"></a>

### <picture><source media="(max-width: 600px)" srcset="docs/images/text/0-video-phone.png"><img src="docs/images/text/0-video.png" alt="The whole system in three minutes. How it decides on a real loan, lives a month in AWS, trains its own models and watches itself. And, at the end, whether it earns more."></picture>

https://github.com/user-attachments/assets/05ec06ca-9733-46fe-a720-13d781a59ec7

<a id="expert-led-ai-built"></a>

### <picture><source media="(max-width: 600px)" srcset="docs/images/text/1-expert-led-phone.png"><img src="docs/images/text/1-expert-led.png" alt="Expert-led, AI-built"></picture>

<img src="docs/images/author.png" alt="I made the decisions. I orchestrated the AI agents that wrote the code. Nothing taken on trust. I led this project as its technical expert, from the first design to the cloud. Juan Garrido García, Data Scientist, PhD.">

<a id="deployed-not-just-trained"></a>

### <picture><source media="(max-width: 600px)" srcset="docs/images/text/2-deployed-phone.png"><img src="docs/images/text/2-deployed.png" alt="Deployed, not just trained. A model in a notebook helps nobody. This one is a service: it answers through an API, runs in the cloud, and is watched, retrained and rolled back like any other piece of software in production."></picture>

<img src="docs/images/architecture.png" alt="Architecture in three parts. CI/CD: pull request, quality gates in GitHub Actions, Docker images and Terraform. AWS: CloudFront and a load balancer in front of the API, the MLflow registry, Grafana, Prefect, the training worker and the clock on ECS Fargate, with RDS PostgreSQL, S3, Secrets Manager and a kill switch. The MLOps loop: new loans, validate, score, decide, monitor, retrain, challenge and deploy.">

<a href="docs/technical.md#third-pull-request-versioned-images-in-a-registry"><picture><source media="(max-width: 600px)" srcset="docs/images/text/2-path-phone.png"><img src="docs/images/text/2-path.png" alt="From a pull request to the cloud, one path. The images that pass the tests are the ones published and deployed, never built again."></picture></a>
<a href="docs/technical.md#step-72-cloud-and-infrastructure-as-code-the-system"><picture><source media="(max-width: 600px)" srcset="docs/images/text/2-click-phone.png"><img src="docs/images/text/2-click.png" alt="One click up, one click down. Terraform creates the whole system in AWS and destroys it, and a kill switch turns it off if nobody does."></picture></a>
<a href="docs/technical.md#7-f5-deployment"><picture><source media="(max-width: 600px)" srcset="docs/images/text/2-live-phone.png"><img src="docs/images/text/2-live.png" alt="New models go live by themselves. A challenger that wins is promoted and the API swaps to it without a restart. One command brings the old one back."></picture></a>
<a href="docs/technical.md#step-72-cloud-and-infrastructure-as-code-the-base-of-the-account"><picture><source media="(max-width: 600px)" srcset="docs/images/text/2-keys-phone.png"><img src="docs/images/text/2-keys.png" alt="No access keys, anywhere. GitHub enters AWS with OpenID Connect, and each service holds only the permissions it needs."></picture></a>
<a href="#run-it-yourself"><picture><source media="(max-width: 600px)" srcset="docs/images/text/2-laptop-phone.png"><img src="docs/images/text/2-laptop.png" alt="Same code on a laptop. The whole system also starts on your computer with docker compose, with no AWS account."></picture></a>

<a id="see-it-decide"></a>

### <picture><source media="(max-width: 600px)" srcset="docs/images/text/3-decide-phone.png"><img src="docs/images/text/3-decide.png" alt="See it decide. Lending Club was a US website where anyone could lend money to other people, loan by loan. The system plays the investor: it estimates the risk of every loan, decides whether to buy it, and learns from what happens next. Move a slider and the models answer again."></picture>

<a href="https://juangarridogarcia.github.io/credit-risk-mlops/try.html"><img src="docs/images/demo-what-if.gif" alt="Moving the yearly income and the credit score of a real loan: the chance of default, the loss and the decision change."></a>

<p align="center">
<a href="https://juangarridogarcia.github.io/credit-risk-mlops/how.html"><img src="docs/images/text/3-how.png" width="32.6%" alt="How it works"></a>
<a href="https://juangarridogarcia.github.io/credit-risk-mlops/loans.html"><img src="docs/images/text/3-loans.png" width="32.6%" alt="The loans"></a>
<a href="https://juangarridogarcia.github.io/credit-risk-mlops/loan.html?id=40198337"><img src="docs/images/text/3-loan.png" width="32.6%" alt="One loan, step by step"></a>
</p>

<a href="https://www.linkedin.com/in/juan-garrido-garc%C3%ADa-phd/"><picture><source media="(max-width: 600px)" srcset="docs/images/text/3-full-phone.png"><img src="docs/images/text/3-full.png" alt="See the whole system live. The public demo is precomputed by the real system. The full one, with its training runs, registry, dashboards and alerts, opens in AWS on request."></picture></a>

<a id="does-it-earn-more"></a>

### <picture><source media="(max-width: 600px)" srcset="docs/images/text/4-earn-phone.png"><img src="docs/images/text/4-earn.png" alt="Does it earn more? Yes. The rival is the grade Lending Club shows every investor for free."></picture>

<picture><source media="(max-width: 600px)" srcset="docs/images/text/4-investors-phone.png"><img src="docs/images/text/4-investors.png" alt="Two investors. Investor 1 goes by the grade: Lending Club sorts its loans from A to G, and with the same grade, the same risk for everyone, so this investor takes the loan that pays more. Investor 2 goes by the system: the models look at the person behind the grade, and each loan has to pay enough for its own risk. An example with two real loans, both grade C. Loan A pays 12.69%, the system sees a risk of 8.9%, investor 2 buys it and 25 $ earned 4.75 $. Loan B pays 14.65%, the system sees a risk of 22.7%, investor 1 buys it and 25 $ lost 20.46 $. By the grade, both have a risk of 14.3%. One example proves nothing, so both invested the same money, every month, in thousands of loans the system had never seen."></picture>

<img src="docs/images/result.png" alt="Yearly return from February to October 2015: 4.82% buying what the system picks, 3.93% buying by the grade of Lending Club.">

<a href="docs/business_value.md"><picture><source media="(max-width: 600px)" srcset="docs/images/text/4-rules-phone.png"><img src="docs/images/text/4-rules.png" alt="Rules first, result after. The period and what counts as winning were written down before looking, and the test was run once. Returns are not adjusted for risk."></picture></a>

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

### <picture><source media="(max-width: 600px)" srcset="docs/images/text/5-watch-phone.png"><img src="docs/images/text/5-watch.png" alt="It watches itself. Models get old. The system notices, says so and trains the next one."></picture>

<a href="docs/validation_rules.md"><picture><source media="(max-width: 600px)" srcset="docs/images/text/5-data-phone.png"><img src="docs/images/text/5-data.png" alt="Data. Every delivery is checked against a contract before it touches a model."></picture></a>
<a href="docs/thresholds.md"><picture><source media="(max-width: 600px)" srcset="docs/images/text/5-drift-phone.png"><img src="docs/images/text/5-drift.png" alt="Drift and outcomes. Dashboards follow the inputs, the predictions and the loans that end, and alerts reach a phone."></picture></a>
<a href="docs/technical.md#step-63-retraining-on-alerts-and-the-level-of-the-pd"><picture><source media="(max-width: 600px)" srcset="docs/images/text/5-retrain-phone.png"><img src="docs/images/text/5-retrain.png" alt="Retraining. Every quarter, or sooner when real outcomes show the champion is missing."></picture></a>
<a href="docs/model_cards/pd_t0.md"><picture><source media="(max-width: 600px)" srcset="docs/images/text/5-reasons-phone.png"><img src="docs/images/text/5-reasons.png" alt="Reasons. Each prediction is stored with what moved it, and each model with its card."></picture></a>

<a id="run-it-yourself"></a>

### <picture><source media="(max-width: 600px)" srcset="docs/images/text/6-run-phone.png"><img src="docs/images/text/6-run.png" alt="Run it yourself, no AWS needed. The whole system runs on your own computer, with no AWS account and no access keys. With uv, Docker and make, these commands start it with made-up loans that the project writes itself, so no data has to be downloaded. The real ones are just below."></picture>

<!-- e2e:start -->
```bash
make install
make synthetic
make build
make up
make replay TO=2012-04
```
<!-- e2e:end -->

<picture><source media="(max-width: 600px)" srcset="docs/images/text/6-open-phone.png"><img src="docs/images/text/6-open.png" alt="Once it is running, everything opens in your browser, on your own computer:"></picture>

<p align="center">
<a href="http://localhost:8000/docs"><img src="docs/images/text/6-api.png" width="24.3%" alt="API at localhost:8000/docs"></a>
<a href="http://localhost:5000"><img src="docs/images/text/6-mlflow.png" width="24.3%" alt="MLflow at localhost:5000"></a>
<a href="http://localhost:4200"><img src="docs/images/text/6-prefect.png" width="24.3%" alt="Prefect at localhost:4200"></a>
<a href="http://localhost:3000"><img src="docs/images/text/6-grafana.png" width="24.3%" alt="Grafana at localhost:3000 (user admin)"></a>
</p>

<details>
<summary>With the real loans of Lending Club, up to the first trained models</summary>

`make data` downloads the public file from Kaggle, with a free token in `KAGGLE_API_TOKEN`. A clean machine follows these commands, and the ones above, on every pull request, and checks here that every metric comes out the same.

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

<a href="https://www.linkedin.com/in/juan-garrido-garc%C3%ADa-phd/"><picture><source media="(max-width: 600px)" srcset="docs/images/text/6-aws-phone.png"><img src="docs/images/text/6-aws.png" alt="And the one in AWS? It is private and off most of the time. A live session opens it, with the training runs, the registry, the dashboards and the alerts. Ask for a live session."></picture></a>
<a href="docs/running.md"><picture><source media="(max-width: 600px)" srcset="docs/images/text/6-all-phone.png"><img src="docs/images/text/6-all.png" alt="Every command. What to install, the real file, the published images, the phone alerts and how AWS is set up."></picture></a>

<a id="honest-limits"></a>

### <picture><source media="(max-width: 600px)" srcset="docs/images/text/7-limits-phone.png"><img src="docs/images/text/7-limits.png" alt="Honest limits. It lives the past. Lending Club no longer sells notes, so the system goes through its public file month by month, and never sees a month before its time. The outcomes are real, but nobody traded on these answers. The cloud is on demand, not always on."></picture>

<a href="docs/overview.md#limits-in-full"><picture><source media="(max-width: 600px)" srcset="docs/images/text/7-all-phone.png"><img src="docs/images/text/7-all.png" alt="Every limit, in full. Money, models, fairness and cloud: what each one leaves out, and why."></picture></a>

<a id="read-more"></a>

### <picture><source media="(max-width: 600px)" srcset="docs/images/text/8-more-phone.png"><img src="docs/images/text/8-more.png" alt="Read more"></picture>

<a href="docs/overview.md"><picture><source media="(max-width: 600px)" srcset="docs/images/text/8-one-phone.png"><img src="docs/images/text/8-one.png" alt="The project in one read. The question, the parts, the main decisions and the map of the repository."></picture></a>
<a href="docs/technical.md"><picture><source media="(max-width: 600px)" srcset="docs/images/text/8-tech-phone.png"><img src="docs/images/text/8-tech.png" alt="Technical document. What was built, how, and which numbers came out, step by step."></picture></a>
<a href="docs/decisions.md"><picture><source media="(max-width: 600px)" srcset="docs/images/text/8-dec-phone.png"><img src="docs/images/text/8-dec.png" alt="Decision log. Every design decision, with the options turned down and why."></picture></a>
<a href="docs/errors.md"><picture><source media="(max-width: 600px)" srcset="docs/images/text/8-err-phone.png"><img src="docs/images/text/8-err.png" alt="Error log. Every error, its cause and what keeps it from coming back."></picture></a>
<a href="docs/tests.md"><picture><source media="(max-width: 600px)" srcset="docs/images/text/8-test-phone.png"><img src="docs/images/text/8-test.png" alt="Test catalogue. What each test proves."></picture></a>
<a href="https://github.com/JuanGarridoGarcia/A-Deep-Dive-into-Expected-Loss-through-Credit-Scoring-Industry-Standard-Machine-Learning"><picture><source media="(max-width: 600px)" srcset="docs/images/text/8-res-phone.png"><img src="docs/images/text/8-res.png" alt="The research behind it. A deep dive into expected loss: which model, and why."></picture></a>
