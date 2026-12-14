"""T7.3 and T7.4: the inner split for tuning, and the same seed giving the same result;
T7.6: a search with NaN scores (D-226), approved by Juan on 2026-12-14."""

from datetime import date

import numpy as np
import polars as pl
import pytest

from credit_risk import lgd
from credit_risk.lgd import lgd_rows
from credit_risk.snapshot import LABEL, SPLIT
from credit_risk.train import (
    LIGHTGBM_TRIALS,
    LOGISTIC_GRID,
    SearchError,
    best,
    inner_split,
    prepare_frame,
    search_lightgbm,
    search_logistic,
    train_pd,
)
from tests.synthetic import CUTOFF, training_set

T = date(2014, 1, 1)


def _loans(term: int, months_before: list[int]) -> pl.DataFrame:
    issue = [
        date((T.year * 12 + T.month - 1 - m) // 12, (T.year * 12 + T.month - 1 - m) % 12 + 1, 1)
        for m in months_before
    ]
    return pl.DataFrame(
        {
            "id": list(range(len(issue))),
            "term": [term] * len(issue),
            "issue_d": issue,
            "months": months_before,
        }
    )


# T7.3
@pytest.mark.parametrize(
    ("term", "inner_months", "edges"),
    [
        # 36 months: training listings are 48 or more months before T (D-069); the inner
        # validation is 48 to 53, the inner training 54 and more.
        (36, range(48, 54), (53, 54)),
        (60, range(72, 78), (77, 78)),
    ],
)
def test_the_inner_split_is_the_last_six_training_months_of_each_term(
    term: int, inner_months: range, edges: tuple[int, int]
) -> None:
    months = list(range(inner_months.start, inner_months.stop + 6))
    inner_train, inner_validation = inner_split(_loans(term, months), T)
    assert sorted(inner_validation["months"].to_list()) == list(inner_months)
    assert min(inner_train["months"].to_list()) == inner_months.stop
    last_inner, first_train = edges
    assert last_inner in inner_validation["months"].to_list()
    assert first_train in inner_train["months"].to_list()


def test_the_search_never_sees_a_validation_loan() -> None:
    frame = prepare_frame(training_set(seed=2))
    seen: set[int] = set()
    train_pd(frame, CUTOFF, trials=5, seen=lambda ids: seen.update(ids.to_list()))
    validation = set(frame.filter(pl.col(SPLIT) == "validation")["id"].to_list())
    training = set(frame.filter(pl.col(SPLIT) == "train")["id"].to_list())
    assert seen, "the search recorded nothing"
    assert seen.isdisjoint(validation)
    assert seen <= training


# T7.4
def test_the_same_seed_gives_the_same_model() -> None:
    frame = prepare_frame(training_set(seed=3))
    first = train_pd(frame, CUTOFF, seed=7)
    second = train_pd(frame, CUTOFF, seed=7)
    for name in ("logistic", "lightgbm"):
        assert first.searches[name].params == second.searches[name].params
    validation = frame.filter(pl.col(SPLIT) == "validation")
    for a, b in (
        (first.logistic, second.logistic),
        (first.lightgbm, second.lightgbm),
        (first.chosen, second.chosen),
    ):
        assert np.array_equal(
            a.predict_pd(validation).to_numpy(), b.predict_pd(validation).to_numpy()
        )
    # The budget is counted in trials (D-074).
    assert len(first.searches["logistic"].trials) == len(LOGISTIC_GRID) == 20
    assert len(first.searches["lightgbm"].trials) == LIGHTGBM_TRIALS == 50


# T7.6
def test_a_search_keeps_the_best_trial_with_a_score_and_stops_when_none_has_one(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    # A few trials with NaN: the best of the others, with a warning (D-226).
    trials = [({"C": 1.0}, float("nan")), ({"C": 2.0}, 0.61), ({"C": 3.0}, 0.65)]
    with caplog.at_level("WARNING"):
        assert best(trials, "a search") == ({"C": 3.0}, 0.65)
    assert "1 of 3 trials scored NaN" in caplog.text
    # The PD on made-up data whose inner validation has no default (one class): no AUC
    # exists for any value, so both searches stop and name themselves.
    frame = prepare_frame(training_set(seed=4))
    train = frame.filter(pl.col(SPLIT) == "train")
    inner_train, inner_validation = inner_split(train, CUTOFF)
    one_class = inner_validation.with_columns(
        pl.lit(0).cast(inner_validation[LABEL].dtype).alias(LABEL)
    )
    with pytest.raises(SearchError, match="PD logistic search: all 20 trials scored NaN"):
        search_logistic(inner_train, one_class)
    with pytest.raises(SearchError, match="PD LightGBM search: all 3 trials scored NaN"):
        search_lightgbm(inner_train, one_class, seed=0, trials=3)
    # The whole training stops with the same error, which the flow handles (T16.13).
    rows = frame.with_columns(
        pl.when(pl.col("id").is_in(inner_validation["id"].to_list()))
        .then(pl.lit(0).cast(frame[LABEL].dtype))
        .otherwise(pl.col(LABEL))
        .alias(LABEL)
    )
    with pytest.raises(SearchError):
        train_pd(rows, CUTOFF, trials=3)

    # The LGD: every error NaN (rows with no prediction, as in E-065).
    lgd_frame = lgd_rows(frame.filter(pl.col(SPLIT) == "train"))
    lgd_train, lgd_validation = inner_split(lgd_frame, CUTOFF)
    monkeypatch.setattr(lgd, "_rmse", lambda *_args: float("nan"))
    with pytest.raises(SearchError, match="LGD ridge search: all"):
        lgd.search_ridge(lgd_train, lgd_validation, (36,))
    with pytest.raises(SearchError, match="LGD LightGBM search: all 3 trials"):
        lgd.search_lightgbm(lgd_train, lgd_validation, seed=0, terms=(36,), trials=3)
