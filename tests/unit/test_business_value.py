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
                 "100,000", "5 of 9", "| model | 102 | +7.00% |", "40%"):  # fmt: skip
        assert text in block, text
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
            values = before[m][name].drop_nulls().to_numpy()
            assert cut[name][m] == value.threshold(values, k[m], 1.4), (m, name)
            assert cut[name][m] < kept[m][name][0], "aimed lower than the K-th best"
    # A system built at 1.4 is checked at 1.4, and gives the same thresholds.
    assert bv.remeasured(before, {m: _kept(before[m], k[m], 1.4) for m in (m1, m2)},
                         photo=1.4) == cut  # fmt: skip
    # Compared to 9 decimals, as the fingerprint (E-205): the models of the photo and of the
    # rehearsal were trained on other machines. The 12th decimal passes, the 8th does not.
    assert pair_change.DECIMALS == 9
    close = {**kept, m2: {**kept[m2], "grade": (kept[m2]["grade"][0] + 1e-12, 7, 40)}}
    assert bv.remeasured(before, close, photo=1.0) == cut
    wrong = {**kept, m2: {**kept[m2], "grade": (kept[m2]["grade"][0] + 1e-8, 7, 40)}}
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
def test_a_loan_on_the_edge_of_a_threshold_taken_from_a_file_stops_the_measurement() -> None:
    assert pair_change.EDGE == 1e-9
    m1, m2 = date(2015, 2, 1), date(2015, 3, 1)
    cut = {name: {m1: 0.1, m2: 0.2} for name in ("model", "grade", "random")}
    cut["random"] = {m1: 0.5, m2: 0.5}

    def loans(model_in_m2: float) -> pl.DataFrame:
        return pl.DataFrame({
            "issue_d": [m1, m1, m2, m2], "id": [1, 2, 3, 4],
            "model": [0.1 + 1e-10, 0.3, model_in_m2, 0.4],
            "grade": [0.05, 0.3, 0.2 + 2e-9, None], "random": [0.2, 0.9, 0.3, 0.7],
        })  # fmt: skip

    # m1 is on the edge, but its threshold came from the photo itself: exact, not checked.
    bv.off_the_edge(loans(0.25), cut, [m2])
    # 2e-9 away is off the edge; 5e-10 away, in a month taken from a file, stops it.
    bv.off_the_edge(loans(0.2 + 2e-9), cut, [m2])
    with pytest.raises(pair_change.PairChangeError, match="2015-03 model"):
        bv.off_the_edge(loans(0.2 - 5e-10), cut, [m2])
    with pytest.raises(pair_change.PairChangeError, match="2015-02 model"):
        bv.off_the_edge(loans(0.25), cut, [m1, m2])
    # An infinite threshold (everything or nothing passes) has no edge.
    infinite = {name: {m2: float("inf")} for name in ("model", "grade", "random")}
    bv.off_the_edge(loans(0.2), infinite, [m2])
