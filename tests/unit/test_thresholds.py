"""T64.1 and T64.3: the threshold of each month (D-304, D-312), on made-up listings."""

import inspect
import math
from datetime import date

import numpy as np
import polars as pl
import pytest

from credit_risk import thresholds, value
from credit_risk.api.scoring import Champions, cleaning_errors, frame_of, risk
from credit_risk.contracts import OUTCOME_ONLY_COLUMNS
from credit_risk.features import build_features
from credit_risk.value import month_index, random_scores
from tests.api_support import loan, rule, toy_models

MONTH = date(2015, 3, 1)


@pytest.fixture(scope="module")
def champions() -> Champions:
    pd_model, lgd_model = toy_models()
    return Champions(pd_model, lgd_model, "1", "1", rule(), "7")


def _listings(n: int) -> pl.DataFrame:
    items = [
        loan(i, MONTH, term=" 60 months" if i % 5 == 0 else " 36 months",
             int_rate=f"{6 + i % 20}.5", grade="ABCDEFG"[i % 7])
        for i in range(1, n + 1)
    ]  # fmt: skip
    typed, errors = cleaning_errors(frame_of(items))
    assert not any(errors)
    return typed


# T64.1
def test_the_threshold_of_a_month_is_the_k_th_score_of_the_eligible_month_before(
    champions: Champions,
) -> None:
    listings = _listings(43)
    scored = thresholds.scores(listings, champions, MONTH)
    features = build_features(listings)
    _, _, model = risk(champions, features)
    covered = ~np.isnan(model)
    assert covered.sum() < len(model), "the 60 month loans are not covered"
    # The three investors share the eligible set; each has its own score.
    for investor in thresholds.INVESTORS:
        assert (scored[investor].is_not_null().to_numpy() == covered).all(), investor
    assert scored["model"].drop_nulls().to_numpy() == pytest.approx(model[covered])
    grade = rule().grade_score(features)
    assert scored["grade"].drop_nulls().to_numpy() == pytest.approx(grade[covered])
    chance = random_scores(listings["id"].cast(pl.Int64), month_index(MONTH)).to_numpy()
    assert scored["random"].drop_nulls().to_numpy() == pytest.approx(chance[covered])

    assert thresholds.AIM == value.AIM == 1.4
    rows = {r.investor: r for r in thresholds.rows(date(2015, 4, 1), scored, 43, champions)}
    assert set(rows) == {"model", "grade", "random"}
    for investor, row in rows.items():
        assert (row.month, row.k, row.eligible) == (date(2015, 4, 1), 4, int(covered.sum()))
        assert (row.pd_version, row.lgd_version, row.rule_version) == ("1", "1", "7")
        best = sorted(scored[investor].drop_nulls().to_list(), reverse=True)
        # K = floor(43 / 10) = 4, and the threshold aims at 1.4 x K (D-317): the score of the
        # ceil(5.6) = 6th best, the same aim as the measurement's.
        assert row.threshold == best[5], investor
    # Fewer eligible loans than K: everything passes; K of 0: nothing does.
    few = thresholds.rows(date(2015, 4, 1), scored.head(2), 43, champions)
    assert all(r.threshold == -math.inf for r in few)
    none = thresholds.rows(date(2015, 4, 1), scored, 9, champions)
    assert all(r.threshold == math.inf and r.k == 0 for r in none)
    assert thresholds.next_month(date(2015, 12, 1)) == date(2016, 1, 1)


# T64.3
def test_the_thresholds_never_read_an_outcome(champions: Champions) -> None:
    source = inspect.getsource(thresholds)
    assert "outcomes" not in source
    for column in OUTCOME_ONLY_COLUMNS:
        assert column not in source, column
    # Listings alone, as delivered, are enough.
    listings = _listings(12)
    assert not set(OUTCOME_ONLY_COLUMNS) & set(listings.columns)
    assert thresholds.scores(listings, champions, MONTH).height == 12
