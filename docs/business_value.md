# Business value: how much the models earn against not using them

Phase F7b, between F7 (cloud) and F8 (public demo). Designed on 2026-12-10 ([D-300](decisions.md#d-300) to [D-311](decisions.md#d-311)). This file is the **pre-registration** of the measurement: the investors, the buy rule, the window, the uncertainty and the criterion for "the model wins" are fixed here, merged into main with a date, **before** the result is computed. The result will be reported as measured, whatever it is.

## Contents

1. [Why this phase](#1-why-this-phase)
2. [The question and the four investors](#2-the-question-and-the-four-investors)
3. [The unit: dollars and annual return](#3-the-unit-dollars-and-annual-return)
4. [Same money for everyone](#4-same-money-for-everyone)
5. [The new buy rule](#5-the-new-buy-rule)
6. [Where it is measured, once](#6-where-it-is-measured-once)
7. [Uncertainty and the criterion to win](#7-uncertainty-and-the-criterion-to-win)
8. [Where it is shown](#8-where-it-is-shown)
9. [Plan and order with F7](#9-plan-and-order-with-f7)
10. [Known limits](#10-known-limits)
11. [Details decided for the implementation](#11-details-decided-for-the-implementation)
12. [Result](#12-result)

## 1. Why this phase

The project shows a full engineering system, but a recruiter or a business reader asks one thing first: how much money does the model make compared with not using it?

F3 measured it ([D-096](decisions.md#d-096), test T15.7) and the answer was no: on the loans listed from 2014-02 to 2015-01, with a cap of 10%, our investor earned +8.46% and the one using the grade alone +8.95% ([D-097](decisions.md#d-097)). The PD ranks better (AUC 0.677 against 0.636), so the loss came from the buy rule, not from the model:

- The rule bought every loan above a minimum chosen on validation. Our investor chose a higher minimum, bought fewer notes, and the money left idle counted as zero.
- The expected return of [D-084](decisions.md#d-084), `(1 - PD) x scheduled interest - PD x LGD`, assumes that a loan that defaults paid no interest before and that a loan that pays runs to the end (no prepayments). Both make risky loans look better than they are, which pushes the rule towards the loans that default most. The notes our investor bought did default more (18.6% against 17.7%).

This phase redesigns the measurement and the rule, and measures them on loans that nobody has looked at.

## 2. The question and the four investors

[D-300](decisions.md#d-300). The value of a model is always a difference between two investors with the same money and the same rules. Four investors are measured, a ladder:

| Investor | How it scores a loan | Role |
|---|---|---|
| Random | A random number, seeded | No model at all: "what if I don't use a model" |
| Grade | The grade baseline PD and LGD ([D-004](decisions.md#d-004), [D-005](decisions.md#d-005)) with the same formula as ours | A simple public rule: the price Lending Club itself set |
| Model | Our champion PD and LGD of each month | The system |
| Oracle | The realised return of each loan, known after the fact | Ceiling only, never a rival |

The **headline** is model against grade, the demanding claim. Model against random is context ("against not using a model"). The share of the ceiling captured is `(model - random) / (oracle - random)`.

## 3. The unit: dollars and annual return

[D-301](decisions.md#d-301). The F3 figure was the total return over the life of the loans, about three years, not per year, and a reader takes it as annual. Two numbers replace it:

- **Headline in dollars on a reference portfolio of 100,000 $**: "with 100,000 $, the model earns X $ a year more than the grade rule", that is 100,000 x (annual return of the model - annual return of the grade).
- **Annual return** of each portfolio, an internal rate of return (IRR) of its monthly cash flows, annualised: `(1 + monthly IRR)^12 - 1`. It is comparable with a deposit or an index and rewards getting money back earlier.

The data has no month-by-month payment history, only the totals received and the date of the last payment, so the cash flows of each note are **reconstructed**: minus 25 $ in the month of issue; the scheduled instalment (amortisation from `int_rate` and `term`) every month from the next one up to `last_pymnt_d`, scaled so that the total matches what the note received; recoveries, which have no date, in the estimated charge-off month (`last_pymnt_d` + 5, data audit section 4.2). A loan paid off in its month of issue (0.66% of the resolved loans) is paid in the next month, the first a monthly calendar allows ([E-109](errors.md#e-109)). The approximation is tested by hand on known cases (a loan paid on schedule, one prepaid, one defaulted with recoveries).

The data is from Lending Club, in the United States: the unit is the dollar.

## 4. Same money for everyone

[D-302](decisions.md#d-302) (supersedes the "idle money" part of [D-085](decisions.md#d-085)). Every investor buys **K notes of 25 $ each month**, K being 10% of the loans listed the month before (as in [D-085](decisions.md#d-085)). Each investor buys the K it scores best, so the four have the same money working and the only difference is which loans they choose. A month with fewer eligible loans than K leaves the rest idle, at zero, for every investor alike. Only loans covered by the champion ([D-070](decisions.md#d-070)) are eligible, the same set for the four.

Why not let idle money earn the risk-free rate: the result would mix the choice of loans with how much of the money each investor decides to invest (its appetite for risk), and say little about the model. How much to invest is a portfolio question, outside this metric.

## 5. The new buy rule

### 5.1 The score

[D-303](decisions.md#d-303) (supersedes the formula of [D-084](decisions.md#d-084)). Loans are ranked by a **corrected expected return**: the same idea as [D-084](decisions.md#d-084) (risk against price, using PD, LGD and the interest rate), with two corrections estimated **only on the training data of each champion**:

- a loan that defaults paid instalments, so interest, before defaulting;
- a loan that pays is often prepaid, so it pays less interest than scheduled.

The grade investor uses the same formula and the same corrections with its own PD and LGD, so the comparison stays fair. The exact form of the corrections is in section 11 ([D-309](decisions.md#d-309)). Ranking by the PD alone is reported as a diagnostic ("does it rank risk better?"), not as a buy rule: it ignores the price.

### 5.2 Filling K each month

[D-304](decisions.md#d-304) (supersedes the minimum chosen on validation of [D-084](decisions.md#d-084) and [D-120](decisions.md#d-120); keeps the listing order of [D-085](decisions.md#d-085)). Each loan is still decided when it is listed ([D-008](decisions.md#d-008)), as the API and the simulated investor do. The threshold of a month is the score that, **in the month before**, would have let exactly K loans through. In the month, loans whose score reaches the threshold are bought in listing order (the order of their ids, since the data has only the month of issue) until K.

- The four investors use the same mechanism. The oracle is the exception: as a ceiling it takes the K best of the month directly.
- Some months an investor buys fewer than K (the rest is idle at zero) or fills K before the month ends. The deviation from K is measured for every investor every month. Its limits and the fallback are fixed in section 11 ([D-310](decisions.md#d-310)), checked before any result is read.
- Rejected: buying the K best at the end of the month (exact K, but unrealistic, since loans were funded within days, and it would not measure the deployed system); using one rule for the metric and another for the system (the published number would not be the system's).

## 6. Where it is measured, once

[D-305](decisions.md#d-305). A rule designed after seeing a result and measured on the same loans gives an optimistic number. The F3 year (2014-02 to 2015-01) is where the failure was seen, and this whole design comes from it, so it is no longer a test.

- **Headline: loans listed from 2015-02 to 2015-10**, 36-month loans, final outcomes. 2015-10 is the last month that is matured at the snapshot of March 2019 by the rule of the project (term + 5 months, [D-040](decisions.md#d-040)). About 200,000 loans (to confirm with the data). Each month is decided by the champion the system had that month, with its retrainings, as in the replay. Everything (rule, its parameters, the tests, the criterion of section 7) is frozen and merged before the measurement, which runs **once**.
- **Secondary: 2015-11 to 2018**, labelled "observed so far". Those loans are not finished at the snapshot and defaults show up first, so this curve shows the trend in Grafana and in the demo, never the headline.
- The F3 year appears only as context, "old rule against new rule", marked as already seen.

Choosing this window is not looking ahead. The simulated investor decides each month with what was known then; we, the evaluators, look back from 2019 as in any backtest. The window would be a trick if it were chosen for its results; it is chosen by a fixed criterion (every matured 36-month loan after the F3 year) before any result exists.

## 7. Uncertainty and the criterion to win

[D-306](decisions.md#d-306). Two traps: loans of the same month share its economy, so treating them as independent makes intervals too narrow; and many comparisons make one of them look good by chance.

- **Interval**: paired bootstrap, 1,000 seeded resamples of the listed loans **within each month**; in each resample the purchases of every investor are made again (the thresholds and K, fixed before the month, stay) and the difference of annual return model minus grade is computed. 95% percentile interval.
- **Month by month**: in how many of the 9 months the model's purchases earn more than the grade's (a sign test).
- **The model wins** only if both hold: the 95% interval of the annual difference against the grade is above zero, **and** the model wins at least 5 of the 9 months. Otherwise the result is "no evidence of improvement", reported as such.
- Everything else (random, oracle, caps of 5% and 20%, PD-only ranking, the secondary curve) is descriptive and never counts as a win.

## 8. Where it is shown

[D-307](decisions.md#d-307). The number is computed once by the pipeline and stored in one place (an MLflow run and a table in the database); everything else reads it from there, so it is the same everywhere.

- **README**: the headline in dollars, model against grade only, and a link to this file; the random investor and the oracle are shown here, in section 12 ([D-320](decisions.md#d-320)). A test checks that the README matches the stored result.
- **Grafana**, a "Business" panel: the ladder month by month, the money accumulated by each investor, and the 2015-11 to 2018 curve marked "observed so far".
- **F8 demo**: the public page shows the ladder and the headline from the same source. Its look is decided in F8.

## 9. Plan and order with F7

[D-308](decisions.md#d-308). Phase **F7b Business value**, in four pull requests:

| PR | Content |
|---|---|
| 0 | This design (pre-registration), with pull request 1 in the same pull request |
| 1 | The metric and the ladder in `credit_risk.value`: dollars and IRR, the four investors and the monthly threshold, the shortfall of K, the bootstrap and the criterion (tests T60 to T62) |
| 2 | The new rule in the system: corrected expected return estimated at each training, the monthly threshold, the API, the simulated investor, the buy rule in MLflow |
| 3 | The single measurement on 2015-02 to 2015-10, the README, the Grafana panel |

Order with F7: the golden photo of 2014 to 2018-10 ([D-199](decisions.md#d-199) to [D-206](decisions.md#d-206)) holds the purchases of the rule in force. F7 does not build it until PR 2 is merged, so it is built once, in AWS, with the new rule. That build replays 2015 with the new rule, so it is part of the single measurement: PR 2 and the criterion must be merged before. F7 keeps working on what does not depend on the rule.

Numbering of this phase: decisions from [D-300](decisions.md#d-300), errors from [E-200](errors.md#e-200), tests from T60, so as not to clash with F7. Every test is approved before it is written.

## 10. Known limits

- **The window is not fully unseen.** In F6 the Grafana dashboards showed the realised return by cohort of the old rule's purchases up to 2015-06 (from 12.4% to 5.9%, [thresholds.md](thresholds.md)). The new rule and the comparison of model and grade on this window have never been computed.
- **One shot, nine months.** About 200,000 loans, but nine months of one economy. The secondary curve shows later years, with incomplete outcomes.
- **Reconstructed cash flows.** The IRR rests on an approximation of the payment calendar (section 3).
- **36-month loans only** in the headline: 60-month loans of 2015 are not matured at the snapshot.
- **No reinvestment.** Money returned by a note is not reinvested; the IRR measures the notes bought, not a fund.

## 11. Details decided for the implementation

Decided on 2026-12-10, after the nine above:

- [D-309](decisions.md#d-309), the score: `expected return = I x [(1 - PD) x a + PD x c] - PD x LGD`, with `I` the scheduled interest, `a` the share of it collected on average by loans that paid (prepayments cut it) and `c` the share collected by loans that defaulted, before defaulting. `a` and `c` by grade and term, F and G together, estimated on the closed loans of each champion's training set and stored with the buy rule. [D-084](decisions.md#d-084) was the case `a = 1`, `c = 0`.
- [D-310](decisions.md#d-310), the shortfall of K: the mean monthly shortfall of each investor at most 5%, and the money invested by model and grade within 2%. If either fails, nothing is measured. Both checks use scores and counts only, never returns. The fallback fixed here, an aim of 1.1 x K, was replaced by [D-317](decisions.md#d-317) after the check failed on the golden photo.
- [D-311](decisions.md#d-311), where the result lives: a table `monitoring.business` filled by the monthly flow (purchases, money, return observed so far and shortfall, by cohort and investor) for Grafana; a single command `make business-value` for the final measurement with the final outcomes, writing an MLflow run and `reports/business_value/result.json`, versioned in the repository, which the README and the F8 demo read (a test checks they match).

- [D-312](decisions.md#d-312), who computes the threshold: a task at the end of every monthly flow writes the threshold of the next month for the model, the grade and the random investor to `serving.thresholds`, by month, pair and rule; the API reads it for the listing month.
- [D-313](decisions.md#d-313), the investor by grade: each buy rule fits its own grade baseline on the same training set as its `a` and `c`.
- [D-314](decisions.md#d-314), what Grafana shows: only the cohorts matured at the date of the system and the shortfall of K; the headline only in the README and the F8 demo, from `result.json`.
- [D-315](decisions.md#d-315), where the single measurement runs: a workflow of GitHub, `business-value`, by hand and once, restores the system's database of the photo of 2018-10 on its runner with the read-only role and measures there; only `result.json` and the log leave the runner, and `result.json` in the repository is the single source (its MLflow is thrown away). The photo reaches 2018-10, so the curve observed so far ends there.
- [D-316](decisions.md#d-316), the check before measuring: the decisions of the photo, month by month and with no outcome, must equal those of the local rehearsal of 2014-01 to 2018-10; otherwise nothing is measured and the owner is told.
- [D-317](decisions.md#d-317), the aim of the threshold (2026-12-13): the first run on the golden photo stopped at the check of [D-310](decisions.md#d-310) (12.17%, 8.09% and 10.38% of shortfall, a gap of 5.26%; [E-203](errors.md#e-203)), because the volume changes from one month to the next. Counting, with no return, what each aim would have given showed that 1.1 x K fails too. The threshold of every investor now aims at 1.4 x K, the smallest aim on a grid of 0.1 that passes at half of both limits, and buying still stops at K.
- [D-318](decisions.md#d-318), the photo is not built again: the measurement recomputes the thresholds of the model, grade and random investors at 1.4 x K from the scores the photo keeps (from a file of the rehearsal in the 19 months whose pair changed), after checking that they give back what the system stored. The model investor is no longer what the system bought; that is checked separately.
- [D-319](decisions.md#d-319), the system aims at 1.4 x K from 2018-12; the history of the photo stays at K.

Two smaller points of the implementation: the expected return the API serves uses the table of the rule loaded even when that rule belongs to another pair (the table depends only on the training set; only the threshold needs the very pair), and with no rule at all it is that of [D-084](decisions.md#d-084). A loan whose outcome has not arrived when its cohort matures is left out of every investor, its note counted as idle.

The tests of the workflow, T67, were approved on 2026-12-10 before being written, and those of the fingerprint, T68, on 2026-12-12. The changes to T61.6 and T64.1 for [D-317](decisions.md#d-317), and T66.1, T66.2 and T66.8 to T66.11 for [D-318](decisions.md#d-318), were approved on 2026-12-13.

The tests of pull request 2, T63 to T66, and the changes to T16.8, T17.6, T18.1, T18.10, T18.15, T19.1, T21.1, T31.1, T32.1, T32.2 and T36.5 were approved on 2026-12-10 before being written.

The tests of pull request 1, T60 to T62, were approved on 2026-12-10 before being written ([tests.md](tests.md)).

## 12. Result

The single measurement ran on 2026-12-14 ([run 49238507434](https://github.com/JuanGarridoGarcia/credit-risk-mlops/actions/runs/49238507434)) on the golden photo v49078162656 (commit 44330f7), whose fingerprint was identical to the rehearsal's over 57 months. Every check passed before any outcome was read: the shortfall of K (model 2.24%, grade 1.52%, random 0.53%, invested gap 0.83%) and the thresholds recomputed at 1.4 x K ([D-317](decisions.md#d-317), [D-318](decisions.md#d-318)). The file is [`reports/business_value/result.json`](../reports/business_value/result.json).

**Headline (pre-registered, [D-306](decisions.md#d-306))**: the model wins against the grade. +0.88 points of annual return (95% bootstrap interval +0.63 to +1.13), +883 dollars a year on 100,000, 9 of 9 months won. 2015-02 to 2015-10, 203,933 eligible loans of 36 months, 21 of them still running at the snapshot.

| Investor | Notes | Invested (dollars) | Annual return | Dollars a year on 100,000 |
|---|---|---|---|---|
| Oracle (ceiling) | 29,056 | 726,400 | +18.05% | 18,053 |
| Random | 28,888 | 722,200 | +5.16% | 5,162 |
| Our model | 28,327 | 708,175 | +4.82% | 4,818 |
| Grade | 28,564 | 714,100 | +3.93% | 3,934 |

**The random investor earned more than both.** It is not luck: with thousands of notes a month, buying at random gives almost exactly the average loan of the market. Both rules buy the loans they judge safest, with lower interest rates; in 2015 the average loan paid more in extra interest than it lost in extra defaults. So the random investor carries more risk of default per note, and the returns here are not adjusted for risk. The share of the ceiling captured, measured from the random investor, is -2.7%.

The project does not look for the best buying strategy: it measures what the model adds over the usual rule, buying by grade, with the same money and the same number of notes ([D-320](decisions.md#d-320)). The random investor and the oracle stay in the result file and here, as reference, and leave the README.

**The months after the holdout** (2015-11 to 2018-10, in the file under `later`): most of their loans were still running at the snapshot (from about 2016-03, thousands a month), so their returns only count the loans already closed, early defaults and prepayments above all. They are kept as recorded and not read as a result.
