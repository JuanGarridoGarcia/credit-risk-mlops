# Why the shortfall check failed on the golden photo (E-203, D-317)

On 2026-12-13 the workflow `business-value` (run 49169673521) restored the golden photo
v49078162656 (commit 44330f7, 2018-10). Its fingerprint was identical to the local
rehearsal over all 57 months, and then the check of the shortfall of K ([D-310](../../../docs/decisions.md#d-310)) failed, so
no return was computed and nothing was written:

| | Model | Grade | Random | Limit |
|---|---|---|---|---|
| Mean monthly shortfall of K, 2015-02 to 2015-10 | 12.17% | 8.09% | 10.38% | 5% |
| Gap of money invested, model against grade | 5.26% | | | 2% |

Everything here reads counts only: no outcome and no return. The queries ran read-only
on the database of the local rehearsal, which took the same decisions as the photo.

- `counts.sql` and `counts.csv`: for each month of the window and each term, the loans
  scored, those at or above each investor's threshold and K. Every eligible loan of 2015 is
  of 36 months, so the 60 month loans are not the cause. The shortfall comes from the
  months with fewer listings than the month before: the threshold is the K-th score of the
  month before, so in a smaller month fewer than K loans reach it.
- `aims.sql` and `aims.csv`: the same counts with the threshold aimed at 1.0 to 2.0 times
  K, a replica in SQL of `value.threshold`. It is exact in 7 of the 9 months. In 2015-02
  and 2015-08 the champion pair changed, and the replica scores the month before with the
  old pair, so at aim 1.0 it does not give back the stored threshold.
- `pair_change_months.py` and `pair_change_months.json`: those two months done exactly, as
  the system's task does (the month before scored again with the pair that served the
  month). At aim 1.0 it gives back the stored threshold.

With the 7 exact months of `aims.csv` and the 2 of `pair_change_months.json` (aim 1.0
gives back the failed run):

| Aim | Model | Grade | Random | Gap | Check |
|---|---|---|---|---|---|
| 1.0 | 12.17% | 8.09% | 10.38% | 5.26% | Fails |
| 1.1 | 7.97% | 4.19% | 6.50% | 4.55% | Fails |
| 1.2 | 5.40% | 2.14% | 3.60% | 4.24% | Fails |
| 1.3 | 3.61% | 2.14% | 1.40% | 1.92% | Passes |
| 1.4 | 2.24% | 1.52% | 0.53% | 0.83% | Passes, under half of both limits |
| 1.5 | 1.45% | 1.47% | 0.00% | 0.02% | Passes |

The fallback fixed in advance (1.1 x K, [D-310](../../../docs/decisions.md#d-310)) would not have passed. The aim chosen is 1.4 x K:
the smallest aim on a grid of 0.1 that passes at half of both limits ([D-317](../../../docs/decisions.md#d-317)). The photo is
not built again: the measurement recomputes the thresholds from the scores it keeps ([D-318](../../../docs/decisions.md#d-318)). The rows of
1.1 were computed before the fix of [E-204](../../../docs/errors.md#e-204), so they may be one note off in some months;
this does not change the verdict.
