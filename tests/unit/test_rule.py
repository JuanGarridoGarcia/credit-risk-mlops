"""T63: the buy rule of F7b (D-303, D-309, D-313), by hand and on made-up loans.

The table of ``a`` and ``c`` is checked against sums done by hand; the grade baseline is
fitted on the made-up training set of ``tests/synthetic.py``.
"""

import math
from typing import Any

import numpy as np
import polars as pl
import pytest

from credit_risk import buy_rule
from credit_risk.business import expected_return, scheduled_interest
from credit_risk.features import build_features
from credit_risk.snapshot import LABEL
from credit_risk.value import Corrections, Share, corrected_return, estimate
from tests.api_support import grade_models
from tests.synthetic import training_set


def _loan(
    id_: int, grade: str, label: int | None, rate: float, funded: float, rec: float
) -> dict[str, Any]:
    return {
        "id": id_, "term": 36, "grade": grade, "int_rate": rate, "label": label,
        "funded_amnt": funded, "total_rec_int": rec,
    }  # fmt: skip


def _owed(rate: float, funded: float) -> float:
    return funded * float(scheduled_interest(np.array([rate]), np.array([36]))[0])


def _evaluation(frame: pl.DataFrame, seed: int = 3) -> pl.DataFrame:
    """Made-up outcomes of the loans of a training set: interest collected and funded."""
    rng = np.random.default_rng(seed)
    owed = frame["loan_amnt"].to_numpy() * scheduled_interest(
        frame["int_rate"].to_numpy(), frame["term"].to_numpy()
    )
    paid = np.where(frame[LABEL].to_numpy() == 1, rng.uniform(0.1, 0.5), rng.uniform(0.7, 1.0))
    return pl.DataFrame(
        {"id": frame["id"], "funded_amnt": frame["loan_amnt"], "total_rec_int": owed * paid}
    )


# T63.1
def test_a_and_c_are_ratios_of_sums_by_term_and_grade_with_f_and_g_together() -> None:
    loans = pl.DataFrame(
        [
            _loan(1, "A", 0, 7.0, 10_000, 1_000),
            _loan(2, "A", 0, 8.0, 5_000, 700),
            _loan(3, "A", 1, 7.5, 8_000, 300),
            _loan(4, "F", 0, 25.0, 4_000, 2_000),
            _loan(5, "G", 0, 28.0, 6_000, 1_500),
            _loan(6, "G", 1, 27.0, 3_000, 200),
            _loan(7, "A", None, 7.0, 9_000, 50),  # still open: left out
        ]
    )
    table = estimate(loans, seed=1, resamples=200)
    a_a = (1_000 + 700) / (_owed(7.0, 10_000) + _owed(8.0, 5_000))
    c_a = 300 / _owed(7.5, 8_000)
    a_fg = (2_000 + 1_500) / (_owed(25.0, 4_000) + _owed(28.0, 6_000))
    c_fg = 200 / _owed(27.0, 3_000)
    assert table.paid[(36, "A")].value == pytest.approx(a_a, rel=1e-12)
    assert table.defaulted[(36, "A")].value == pytest.approx(c_a, rel=1e-12)
    assert table.paid[(36, "FG")].value == pytest.approx(a_fg, rel=1e-12)
    assert table.defaulted[(36, "FG")].value == pytest.approx(c_fg, rel=1e-12)
    assert set(table.paid) == {(36, "A"), (36, "FG")}
    assert table.shares(36, "F") == table.shares(36, "G")
    assert (table.paid[(36, "A")].loans, table.paid[(36, "FG")].loans) == (2, 2)
    # A grade the table never saw takes the value of its whole term.
    whole = (1_000 + 700 + 2_000 + 1_500) / sum(
        _owed(r, f) for r, f in ((7.0, 10_000), (8.0, 5_000), (25.0, 4_000), (28.0, 6_000))
    )
    assert table.shares(36, "C")[0] == pytest.approx(whole, rel=1e-12)


# T63.2
def test_the_rule_reads_only_the_loans_of_its_training_set() -> None:
    frame = training_set(n=1_500, seed=5)
    evaluation = _evaluation(frame)
    fitted = buy_rule.fit(frame, evaluation, (36,), resamples=50)
    # Outcomes of loans outside the training set, extreme on purpose, change nothing.
    strangers = pl.DataFrame(
        {"id": [10_001, 10_002], "funded_amnt": [1.0, 1.0], "total_rec_int": [1e9, 1e9]}
    )
    again = buy_rule.fit(frame, pl.concat([evaluation, strangers]), (36,), resamples=50)
    assert again.corrections == fitted.corrections
    used = buy_rule.correction_loans(frame, pl.concat([evaluation, strangers]))
    assert set(used["id"].to_list()) <= set(frame["id"].to_list())


# T63.3
def test_with_a_one_and_c_zero_the_score_is_that_of_d084() -> None:
    pd_ = np.array([0.1, 0.25])
    lgd = np.array([0.6, 0.8])
    interest = np.array([0.2, 0.3])
    d084 = expected_return(pd_, lgd, interest)
    assert corrected_return(pd_, lgd, interest, np.ones(2), np.zeros(2)) == pytest.approx(d084)
    # By hand: 0.9 x 0.2 - 0.1 x 0.6 = 0.12, and with a = 0.9, c = 0.3:
    # 0.2 x (0.9 x 0.9 + 0.1 x 0.3) - 0.06 = 0.108.
    assert d084[0] == pytest.approx(0.12)
    assert corrected_return(pd_[:1], lgd[:1], interest[:1], np.array([0.9]), np.array([0.3]))[
        0
    ] == pytest.approx(0.108)
    # An empty table is D-084 too.
    empty = Corrections({}, {}, {}, {})
    assert empty.shares(36, "B") == (1.0, 0.0)


# T63.4
def test_the_grade_baseline_depends_only_on_the_grade() -> None:
    grade_pd, grade_lgd = grade_models()
    frame = build_features(training_set(n=800, seed=9))
    pd_ = grade_pd.predict_pd(frame).to_numpy()
    lgd = grade_lgd.predict_lgd(frame).to_numpy()
    by_grade = pl.DataFrame({"grade": frame["grade"], "pd": pd_, "lgd": lgd}).group_by("grade")
    for _, group in by_grade:
        assert group["pd"].n_unique() == 1
        assert group["lgd"].n_unique() == 1
    # And it does tell the grades apart: a worse grade has a higher PD.
    means = dict(
        pl.DataFrame({"grade": frame["grade"], "pd": pd_}).group_by("grade").mean().iter_rows()
    )
    assert means["A"] < means["D"] < means["G"]


# T63.5
def test_the_grade_investor_is_scored_by_the_same_table_and_function() -> None:
    grade_pd, grade_lgd = grade_models()
    table = Corrections(
        {(36, "A"): Share(0.9, 0.89, 0.91, 10), (36, "C"): Share(0.8, 0.79, 0.81, 10)},
        {(36, "A"): Share(0.3, 0.29, 0.31, 10)},
        {36: Share(0.85, 0.84, 0.86, 30)},
        {36: Share(0.25, 0.24, 0.26, 30)},
    )
    rule = buy_rule.BuyRule(table, grade_pd, grade_lgd, "1", "1", "made-up")
    frame = build_features(training_set(n=300, seed=11))
    pd_ = grade_pd.predict_pd(frame).to_numpy().astype(np.float64)
    lgd = grade_lgd.predict_lgd(frame).to_numpy().astype(np.float64)
    assert rule.grade_score(frame) == pytest.approx(rule.score(pd_, lgd, frame))
    shares = [
        table.shares(int(t), str(g)) for t, g in zip(frame["term"], frame["grade"], strict=True)
    ]
    interest = scheduled_interest(frame["int_rate"].to_numpy(), frame["term"].to_numpy())
    by_hand = corrected_return(
        pd_, lgd, interest, np.array([s[0] for s in shares]), np.array([s[1] for s in shares])
    )
    assert rule.grade_score(frame) == pytest.approx(by_hand)


# T63.6
def test_every_cell_is_logged_with_its_loans_and_95_percent_interval() -> None:
    frame = training_set(n=1_500, seed=5)
    fitted = buy_rule.fit(frame, _evaluation(frame), (36,), resamples=200)
    metrics = buy_rule._metrics(fitted.corrections)
    counts = buy_rule._counts(fitted.corrections)
    for (term, cell), share in fitted.corrections.paid.items():
        interval = metrics[f"a.{term}.{cell}"]
        assert interval.low <= interval.value <= interval.high
        assert interval.high - interval.low > 0
        assert counts[f"loans.a.{term}.{cell}"] == share.loans > 0
    for (term, cell), share in fitted.corrections.defaulted.items():
        assert f"c.{term}.{cell}" in metrics
        assert counts[f"loans.c.{term}.{cell}"] == share.loans
    assert {"a.36.all", "c.36.all"} <= set(metrics)
    assert not any(math.isnan(m.value) for m in metrics.values())
    assert "FG" in {cell for _, cell in fitted.corrections.paid}
