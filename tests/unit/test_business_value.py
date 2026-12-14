"""T66.4 and T66.5: the single measurement is written once, and the README says what it
found, or that it is pending (D-305, D-311). T66.8, T66.10 and T66.11: the thresholds at
1.4 x K the measurement recomputes, the aim of the photo and the files of the months whose
pair changed (D-317, D-318), approved by Juan on 2026-12-13; T66.12, the guard of the edge
(E-205), approved the same day."""

import json
from datetime import date
from pathlib import Path

import numpy as np
import polars as pl
import pytest

from credit_risk import value
from credit_risk.contracts import OUTCOME_ONLY_COLUMNS
from credit_risk.simulator import business_value as bv
from credit_risk.simulator import pair_change

RESULT = {
    "schema": 1,
    "status": "measured",
    "verdict": "no evidence of improvement",
    "window": ["2015-02-01", "2015-10-01"],
    "headline": {"difference": 0.004, "low": -0.003, "high": 0.011, "dollars": 400.0,
                 "reference": 100_000.0, "months_won": 5, "months": 9},
    "investors": {
        name: {"name": name, "notes": 100 + i, "invested": 25.0 * (100 + i),
               "annual_return": 0.05 + 0.01 * i, "dollars": 5_000.0 + 1_000 * i}
        for i, name in enumerate(("random", "grade", "model", "oracle"))
    },
    "share_of_ceiling": 0.4,
    "ratio": float("nan"),
}  # fmt: skip


# T66.4
def test_the_result_is_written_once_and_never_overwritten(tmp_path: Path) -> None:
    path = tmp_path / "result.json"
    bv.write(RESULT, path)
    written = json.loads(path.read_text())
    assert written["ratio"] is None, "JSON has no NaN"
    assert written["headline"] == RESULT["headline"]
    with pytest.raises(bv.AlreadyMeasuredError, match="runs once"):
        bv.write({**RESULT, "verdict": "wins"}, path)
    assert json.loads(path.read_text())["verdict"] == RESULT["verdict"]


# T66.5
def test_the_readme_says_pending_until_the_result_exists_then_its_numbers(
    tmp_path: Path,
) -> None:
    readme = Path("README.md").read_text()
    # The repository as it is: the README block is exactly what the result file gives.
    assert bv.published(readme) == bv.readme_block(bv.read_result())
    if bv.read_result() is None:
        assert "pending" in bv.published(readme)
    # With a result, every number comes from it.
    copy = tmp_path / "README.md"
    copy.write_text(readme)
    bv.update_readme(RESULT, copy)
    block = bv.published(copy.read_text())
    assert "pending" not in block
    for text in ("no evidence of improvement", "+0.40 points", "-0.30 to +1.10", "+400 dollars",
                 "100,000", "5 of 9", "| grade | 101 | +6.00% | 6,000 |",
                 "| model | 102 | +7.00% | 7,000 |", "not adjusted for risk"):  # fmt: skip
        assert text in block, text
    # Only model against grade: the reference investors live in the documents (D-320).
    assert not {"random", "oracle", "ceiling"} & set(block.lower().replace("|", " ").split())
    assert copy.read_text().replace(block, "") == readme.replace(bv.published(readme), "")


def _kept(scores: pl.DataFrame, k: int, aim: float) -> dict[str, tuple[float, int, int]]:
    """What a system built at ``aim`` stored, from ``scores``."""
    out = {}
    for name in ("model", "grade", "random"):
        values = scores[name].drop_nulls().to_numpy()
        out[name] = (value.threshold(values, k, aim), k, len(values))
    return out


# T66.8
def test_the_thresholds_are_recomputed_at_the_aim_only_from_scores_that_give_back_the_system(
) -> None:  # fmt: skip
    rng = np.random.default_rng(0)
    m1, m2 = date(2015, 2, 1), date(2015, 3, 1)
    before = {
        m: pl.DataFrame({"id": np.arange(40), "model": rng.normal(0, 1, 40),
                         "grade": rng.normal(0, 1, 40), "random": rng.uniform(0, 1, 40)})
        for m in (m1, m2)
    }  # fmt: skip
    before[m2] = before[m2].with_columns(pl.when(pl.col("id") < 3).then(None)
                                         .otherwise(pl.col("random")).alias("random"))  # fmt: skip
    k = {m1: 10, m2: 7}
    kept = {m: _kept(before[m], k[m], 1.0) for m in (m1, m2)}
    cut = bv.remeasured(before, kept, photo=1.0)
    assert value.AIM == 1.4
    for m in (m1, m2):
        for name in ("model", "grade", "random"):
            values = before[m][name].drop_nulls().round(5).to_numpy()
            assert cut[name][m] == value.threshold(values, k[m], 1.4), (m, name)
            assert cut[name][m] < kept[m][name][0], "aimed lower than the K-th best"
    # A system built at 1.4 is checked at 1.4, and gives the same thresholds.
    assert bv.remeasured(before, {m: _kept(before[m], k[m], 1.4) for m in (m1, m2)},
                         photo=1.4) == cut  # fmt: skip
    # Compared to 5 decimals (E-205, E-206): the models of the photo and of the rehearsal
    # were trained on other machines. The 7th decimal passes, the 4th does not.
    assert pair_change.DECIMALS == 5
    close = {**kept, m2: {**kept[m2], "grade": (kept[m2]["grade"][0] + 1e-7, 7, 40)}}
    assert bv.remeasured(before, close, photo=1.0) == cut
    wrong = {**kept, m2: {**kept[m2], "grade": (kept[m2]["grade"][0] + 1e-4, 7, 40)}}
    with pytest.raises(pair_change.PairChangeError, match="give back"):
        bv.remeasured(before, wrong, photo=1.0)
    fewer = {**kept, m1: {**kept[m1], "model": (kept[m1]["model"][0], 10, 41)}}
    with pytest.raises(pair_change.PairChangeError):
        bv.remeasured(before, fewer, photo=1.0)
    with pytest.raises(pair_change.PairChangeError):
        bv.remeasured(before, kept, photo=1.4)


# T66.10
def test_the_aim_of_the_photo_is_1_4_once_built_with_d_317_and_k_before() -> None:
    assert bv.RULE_COMMIT == "78ee6c9f8f2ec4310868f7fb5ac911b83559d05a"
    assert bv.AIM_COMMIT == "34e1eed8a40065c898c74f18dd4520ff575e2af8"  # D-317

    def contains(old: str, new: str) -> bool:
        return old == bv.AIM_COMMIT and new == "abc1234"

    assert bv.photo_aim("abc1234", contains) == value.AIM
    assert bv.photo_aim("44330f7", contains) == 1.0  # the golden photo of 2026-12-13
    with pytest.raises(bv.NotBuiltWithRuleError, match="not a commit"):
        bv.photo_aim("main; rm -rf /", contains)


# T66.11
def test_the_files_of_the_months_whose_pair_changed_hold_decisions_that_give_back_the_system(
) -> None:  # fmt: skip
    lists = pair_change.LISTS
    summary = json.loads((lists / pair_change.SUMMARY).read_text())
    files = sorted(p.name for p in lists.glob("*.parquet"))
    months = sorted({e["month"] for e in summary})
    assert len(months) == len(files) == 19
    assert all(bv.WINDOW[0].isoformat() <= m <= "2018-10-01" for m in months)
    assert months[:2] == ["2015-02-01", "2015-08-01"]
    for month in months:
        entries = [e for e in summary if e["month"] == month]
        assert sorted(e["investor"] for e in entries) == ["grade", "model", "random"]
        pair = {tuple(e["pair"]) for e in entries}
        assert len(pair) == 1, month
        frame = pair_change.read(date.fromisoformat(month), pair.pop(), lists)
        assert frame.columns == ["id", "model", "grade", "random"]
        assert not set(frame.columns) & set(OUTCOME_ONLY_COLUMNS)  # the id is the join key
        kept = {e["investor"]: (e["stored"], e["k"], e["eligible"]) for e in entries}
        assert pair_change.gives_back(frame, kept, 1.0), month


# T66.12
def test_the_measurement_decides_on_scores_rounded_to_5_decimals() -> None:
    m, v = date(2015, 3, 1), 0.07237
    # The month before, as a file of the rehearsal gives it: the value of a sub-grade off by
    # 1e-10 from the photo's (E-206). K = 2, so the threshold is the 3rd best (1.4 x 2).
    before = {m: pl.DataFrame({
        "id": [1, 2, 3, 4, 5], "model": [0.5, 0.4, 0.3, 0.2, 0.1],
        "grade": [v + 1e-10] * 3 + [0.01, 0.02], "random": [0.9, 0.8, 0.7, 0.6, 0.5],
    })}  # fmt: skip
    cut = bv.remeasured(before, {m: _kept(before[m], 2, 1.0)}, photo=1.0)
    assert (cut["model"][m], cut["grade"][m], cut["random"][m]) == (0.3, v, 0.7)
    # The month, with the photo's exact scores (what the system bought is checked in T66.13).
    loans = pl.DataFrame({
        "issue_d": [m] * 4, "id": [10, 11, 12, 13],
        "model": [0.3 - 3e-6, 0.25, 0.5, 0.29], "grade": [v, v - 1e-10, 0.01, 0.02],
        "random": [0.1, 0.2, 0.69999, 0.95], "bought": [True, False, True, False],
    })  # fmt: skip
    bought = bv.decide(loans, cut, {m: 2})
    assert bought["grade"] == [10, 11]  # the sub-grade of the cut, whatever its 10th decimal
    assert bought["model"] == [10, 12]  # 3e-6 below the threshold ties with it, and is bought
    assert bought["random"] == [13]  # 1e-5 below still does not pass
