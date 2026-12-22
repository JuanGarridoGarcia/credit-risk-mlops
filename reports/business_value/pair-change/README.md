# Scores of the month before, with the pair of the month (D-318)

The threshold of a month comes from the scores of the month before, as the champion pair
that served the month gives them ([D-304](../../../docs/decisions.md#d-304)). When that pair also served the month before,
the golden photo keeps those scores in `monitoring.business_scores`. In the 19 months
below the pair changed, and the system kept only the threshold, so the single measurement
reads the scores from these files.

They were taken on 2026-12-13 on the local rehearsal 2, whose decisions are identical to
the photo's in all 57 months ([D-316](../../../docs/decisions.md#d-316)), with `pair_change_lists.py` run in the published
train image `sha-44330f7` (the code that built the photo), in a read-only transaction. The
module `credit_risk.simulator.pair_change` does the same and is what the tests use.

Each file `scores-<month before>-pair-of-<month>.parquet` holds the id of every loan listed
in the month before and its three scores (model, grade, random), null where the pair does
not cover the loan. No outcome, no return. `summary.json` gives, for each month and
investor, the pair, K, the eligible loans and the threshold the system stored.

Before writing and after reading back, each file gave back, at the aim the system used (K),
exactly the stored threshold and the eligible count of every investor. The measurement
checks it again on the photo before using them, to 5 decimals because the photo's models
were trained in AWS and differ near the twelfth (T66.8, T66.9, [E-205](../../../docs/errors.md#e-205)), and decides on
scores rounded to 5 decimals (T66.12, [E-206](../../../docs/errors.md#e-206)). T66.11 checks the files.

Months: 2015-02, 2015-08, 2015-11, 2016-02, 2016-04, 2016-08, 2016-11, 2017-01, 2017-03,
2017-04, 2017-06, 2017-07, 2017-08, 2017-10, 2018-02, 2018-05, 2018-07, 2018-08, 2018-09.
