# The engineered features

Which new features the PD and the LGD were offered, how the experiment at T0 chose among them, and what it found. The candidates are computed in [`src/credit_risk/features.py`](../src/credit_risk/features.py) and the experiment is [`src/credit_risk/selection.py`](../src/credit_risk/selection.py). Decisions [D-159](decisions.md#d-159) to [D-164](decisions.md#d-164) in the [decision log](decisions.md); tests T35 in the [test catalogue](tests.md).

## 1. Why a closed list (D-159)

Until this experiment the models received the 30 listing features as they come ([D-063](decisions.md#d-063)), plus what the model learns inside (filling gaps, encoding, scaling). The exam 2014 to 2018 showed the PD under-predicting more and more, so it was worth asking whether ratios a credit analyst uses would help.

The candidates were written down before anything was measured, and each was chosen because it has a meaning a credit analyst can explain to someone who is not a data scientist. That is the reason an automatic search over every product and ratio of the 30 features was rejected: it would try thousands of combinations, some would win by chance, and a winner like "open accounts times the square of the FICO" explains nothing to the person who has to defend the model. A short list with a meaning keeps both the risk of chance winners and the explanation under control.

| Candidate | What it is | Why an analyst cares | Computed from |
|---|---|---|---|
| `instalment` | Monthly payment by the amortisation formula, in cents | The size of the monthly obligation | `loan_amnt`, `int_rate`, `term` |
| `payment_to_income` | Instalment over monthly income | How much of each month's income the loan takes | the above and `annual_inc` |
| `loan_to_income` | Amount over annual income | How large the loan is for the borrower | `loan_amnt`, `annual_inc` |
| `log_income` | Natural logarithm of the annual income | Income matters by proportion, not by euros: 10,000 more means more to a low income | `annual_inc` |
| `revolving_to_income` | Revolving balance over annual income | Card debt already carried, for the borrower's size | `revol_bal`, `annual_inc` |
| `dti_after_loan` | `dti` with this loan's instalment added, in % | The debt burden once this loan is paid every month | `dti`, `loan_amnt`, `int_rate`, `term`, `annual_inc` |
| `sub_grade_number` | Sub grade as a number, A1 = 1 to G5 = 35 | Lending Club's own risk ranking, in order instead of 35 unrelated categories | `sub_grade` |

Every source is one of the 30 features and visible at listing (T35.2). A ratio over an income that is missing, zero or negative is missing, never infinite (T35.1). The original `installment` column stays out (funded amount leak, F3): `instalment` is recomputed from the requested amount.

## 2. How the experiment chooses (D-160 to D-164)

1. **Selection on the training rows only ([D-160](decisions.md#d-160)).** Inside the training split, the last six listing months of each term are an inner validation, the same split the search of hyperparameters already uses ([D-073](decisions.md#d-073)). The real validation split is never seen while choosing (T35.4).
2. **Forward selection ([D-161](decisions.md#d-161)).** For the PD and for the LGD apart, with the whole procedure each time, search included. From today's features, every candidate left is added in turn.
3. **Entry rule ([D-162](decisions.md#d-162)).** A candidate passes a step if the 80% paired bootstrap interval of its improvement is above zero; among those that pass, the one with the largest improvement enters. It stops when none passes. 80% and not 95% because a step only proposes: the strict test comes next.
4. **Confirmation, once, on validation ([D-160](decisions.md#d-160)).** The procedure with everything chosen against today's procedure, on the real split, by the rule of every decision of the project ([D-075](decisions.md#d-075): the 95% interval of the improvement above zero). If nothing was chosen there is nothing to confirm (T35.5).
5. **Directions ([D-163](decisions.md#d-163)).** In the PD, six candidates keep a fixed direction, as the features of [D-080](decisions.md#d-080): payment to income, loan to income, revolving to income, DTI after the loan and sub grade number raise the risk; log income lowers it. The instalment has none (a large instalment can be a large income). The LGD has no directions (T35.6).
6. **Once, at T0 ([D-164](decisions.md#d-164)).** The experiment runs once on the training set at T0. What it accepts becomes `ENGINEERED` in `features.py`, part of the features of every model trained after, the same in training, in the API and in monitoring.

`make features` runs it on the database the exam leaves and writes [`reports/features/selection.json`](../reports/features/selection.json) and the tables of section 3. Running it again gives the same result, and the tables below are the ones it writes (T35.7).

## 3. What it found at T0

The AUC scores the PD (higher is better) and the RMSE the LGD (lower is better). "Without" and "With" are the scores of the procedure without and with the candidate, on the inner validation; "Low" and "High" bound the 80% interval of the improvement.

<!-- selection tables: generated by make features, do not edit -->
Training set at 2014-01; a step asks for its 80% interval above zero, the confirmation for 95%.

**PD** (auc, on the inner validation):

| Step | Candidate | Without | With | Low | High | Passes | Enters |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | instalment | 0.627054 | 0.626967 | -0.000286 | 0.000124 |  |  |
| 1 | payment_to_income | 0.627054 | 0.647112 | 0.00987 | 0.030647 | yes | yes |
| 1 | loan_to_income | 0.627054 | 0.629671 | -0.001533 | 0.006949 |  |  |
| 1 | log_income | 0.627054 | 0.636715 | 0.005543 | 0.013741 | yes |  |
| 1 | revolving_to_income | 0.627054 | 0.627611 | -0.001821 | 0.002923 |  |  |
| 1 | dti_after_loan | 0.627054 | 0.625723 | -0.003159 | 0.000561 |  |  |
| 1 | sub_grade_number | 0.627054 | 0.630954 | 0.002505 | 0.00519 | yes |  |
| 2 | instalment | 0.647112 | 0.629573 | -0.027002 | -0.008299 |  |  |
| 2 | loan_to_income | 0.647112 | 0.629909 | -0.026742 | -0.007952 |  |  |
| 2 | log_income | 0.647112 | 0.635508 | -0.020694 | -0.002705 |  |  |
| 2 | revolving_to_income | 0.647112 | 0.630872 | -0.025785 | -0.006902 |  |  |
| 2 | dti_after_loan | 0.647112 | 0.629533 | -0.027191 | -0.008398 |  |  |
| 2 | sub_grade_number | 0.647112 | 0.63387 | -0.022487 | -0.004011 |  |  |

Confirmation on validation of payment_to_income: 0.677272 without, 0.681902 with, improvement interval [-0.000221, 0.010418]: rejected.

**LGD** (rmse, on the inner validation):

| Step | Candidate | Without | With | Low | High | Passes | Enters |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | instalment | 0.25786 | 0.258015 | -0.000371 | 5.6e-05 |  |  |
| 1 | payment_to_income | 0.25786 | 0.257768 | -0.000472 | 0.000624 |  |  |
| 1 | loan_to_income | 0.25786 | 0.257735 | -0.000415 | 0.000632 |  |  |
| 1 | log_income | 0.25786 | 0.258542 | -0.001415 | 6.2e-05 |  |  |
| 1 | revolving_to_income | 0.25786 | 0.258887 | -0.001886 | -0.000174 |  |  |
| 1 | dti_after_loan | 0.25786 | 0.257718 | -5.5e-05 | 0.000339 |  |  |
| 1 | sub_grade_number | 0.25786 | 0.25805 | -0.000333 | -6.4e-05 |  |  |

Nothing was chosen, so there is nothing to confirm.
<!-- end of the selection tables -->

## 4. What it means

**Nothing enters: the features stay the 30 of [D-063](decisions.md#d-063), and `ENGINEERED` stays empty.** The models, the monitoring and the thresholds are unchanged, so neither the threshold study nor the exam needs to run again ([D-164](decisions.md#d-164)).

- **PD.** Three candidates passed the first step: payment to income, log income and sub grade number. Payment to income improved most (AUC 0.627 to 0.647 on the inner validation) and entered. With it in, every other candidate made the score worse, so the selection stopped. On validation, the procedure with payment to income scored 0.682 against 0.677 without it; the 95% interval of the improvement, [-0.0002, +0.0104], touches zero, so by the rule of every decision ([D-075](decisions.md#d-075)) it is not a clear improvement and is rejected. It came close: a larger validation set (more matured loans, at a later retraining) might accept it, which would be a new experiment and a new decision ([D-164](decisions.md#d-164)).
- **Why the second step fell so much.** At each trial the procedure chooses between the logistic regression and LightGBM ([D-067](decisions.md#d-067)). With payment to income added, LightGBM was clearly better (0.647, against 0.630 for the logistic) and was chosen; with any second candidate on top LightGBM was still ahead (0.631 to 0.641) but no longer clearly, so the logistic was kept, around 0.630. The step measures the whole procedure, choice of model included, as decided ([D-161](decisions.md#d-161)), so a change of model weighs as much as the feature.
- **LGD.** No candidate passed the first step: no interval of improvement of the RMSE was above zero. The ratios add nothing the ridge regression does not already draw from the grade, the interest rate and the income.
- **Cost.** The whole experiment took 6 minutes on the training set at T0.
