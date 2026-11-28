"""T35.1 to T35.6 and T35.8: the engineered candidates (D-159) and the experiment that chooses among
them at T0 (D-160 to D-164). Approved by Juan on 2026-11-28."""

import json
import math
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import polars as pl
import pytest
from sklearn.linear_model import LogisticRegression

from credit_risk import selection
from credit_risk.compare import paired_bootstrap
from credit_risk.features import (
    CANDIDATE_SOURCES,
    CANDIDATES,
    DTI_AFTER_LOAN,
    FEATURES,
    INSTALMENT,
    LOAN_TO_INCOME,
    LOG_INCOME,
    PAYMENT_TO_INCOME,
    REVOLVING_TO_INCOME,
    SUB_GRADE_NUMBER,
    with_candidates,
)
from credit_risk.model import CANDIDATE_DIRECTIONS, DIRECTIONS, MONOTONE, monotone_constraints
from credit_risk.snapshot import LABEL, SPLIT
from credit_risk.train import _wrong_signs, fit_lightgbm, fit_logistic, prepare_frame
from tests.synthetic import CUTOFF, training_set

ROOT = Path(__file__).resolve().parents[2]
#: The synthetic cutoff 2014-01 moved back by the six months of the inner validation.
INNER_CUTOFF = date(2013, 7, 1)


def _rows(**columns: list[Any]) -> pl.DataFrame:
    base: dict[str, Any] = {
        "loan_amnt": 10_000.0,
        "int_rate": 12.0,
        "term": 36,
        "annual_inc": 60_000.0,
        "revol_bal": 6_000.0,
        "dti": 12.5,
        "sub_grade": "B3",
    }
    n = len(next(iter(columns.values()))) if columns else 1
    data = {k: columns.get(k, [v] * n) for k, v in base.items()}
    return pl.DataFrame(data, schema_overrides={"term": pl.Int16})


# T35.1
def test_each_candidate_is_computed_as_written() -> None:
    found = with_candidates(_rows()).row(0, named=True)
    # The amortisation formula: 10,000 at 12% a year over 36 months, in cents.
    assert found[INSTALMENT] == 332.14
    assert found[PAYMENT_TO_INCOME] == pytest.approx(332.14 / 5_000)
    assert found[LOAN_TO_INCOME] == pytest.approx(10_000 / 60_000)
    assert found[LOG_INCOME] == pytest.approx(math.log(60_000))
    assert found[REVOLVING_TO_INCOME] == pytest.approx(0.1)
    assert found[DTI_AFTER_LOAN] == pytest.approx(12.5 + 100 * 332.14 / 5_000)
    assert found[SUB_GRADE_NUMBER] == 8
    grades = with_candidates(_rows(sub_grade=["A1", "A5", "B1", "G5", "H1", None]))
    assert grades[SUB_GRADE_NUMBER].to_list() == [1, 5, 6, 35, None, None]
    free = with_candidates(_rows(int_rate=[0.0]))
    assert free[INSTALMENT][0] == round(10_000 / 36, 2)
    # No income: every ratio over it is missing, never infinite; the rest still computed.
    poor = with_candidates(_rows(annual_inc=[0.0, None, -5.0]))
    for name in (PAYMENT_TO_INCOME, LOAN_TO_INCOME, LOG_INCOME, REVOLVING_TO_INCOME):
        assert poor[name].to_list() == [None, None, None], name
    assert poor[DTI_AFTER_LOAN].to_list() == [None, None, None]
    assert poor[INSTALMENT].null_count() == 0
    numbers = poor.select(c for c in CANDIDATES if c != SUB_GRADE_NUMBER).to_numpy()
    assert not np.isinf(numbers.astype(float)).any()


# T35.2
def test_the_candidates_read_only_what_is_visible_at_listing() -> None:
    dictionary = pl.read_csv(ROOT / "reports/data_audit/data_dictionary.csv")
    visible = set(dictionary.filter(pl.col("available_at_listing") == "yes")["column"])
    assert set(CANDIDATE_SOURCES) == set(CANDIDATES)
    for name, sources in CANDIDATE_SOURCES.items():
        assert set(sources) <= visible, name
        # Each source is one of the 30 features, so the candidate needs nothing more.
        assert set(sources) <= set(FEATURES), name
    frame = with_candidates(
        training_set(200, seed=3).select(
            *CANDIDATE_SOURCES[DTI_AFTER_LOAN], "revol_bal", "sub_grade", "id"
        )
    )
    month = with_candidates(frame.drop(*CANDIDATES)).sort("id")
    alone = pl.concat([with_candidates(frame.drop(*CANDIDATES).slice(i, 1)) for i in range(200)])
    assert month.equals(alone.sort("id"))
    assert month.equals(frame.sort("id"))


def _made_up(n: int = 20_000, seed: int = 7) -> pl.DataFrame:
    """A label driven by ``x`` and by ``signal``; ``copy`` is a noisier copy of the signal
    and ``noise`` carries nothing."""
    rng = np.random.default_rng(seed)
    x = rng.normal(size=n)
    signal = rng.normal(size=n)
    p = 1 / (1 + np.exp(-(-1.5 + 0.8 * x + 0.6 * signal)))
    return pl.DataFrame(
        {
            "x": x,
            "signal": signal,
            "copy": signal + rng.normal(0, 0.5, n),
            "noise": rng.normal(size=n),
            "label": (rng.random(n) < p).astype(float),
            SPLIT: np.where(np.arange(n) < n // 2, "train", "validation"),
        }
    )


def _logistic_on(frame: pl.DataFrame) -> selection.Evaluate:
    train = frame.filter(pl.col(SPLIT) == "train")
    rows = frame.filter(pl.col(SPLIT) == "validation")

    def evaluate(features: tuple[str, ...]) -> tuple[np.ndarray, np.ndarray]:
        model = LogisticRegression().fit(train.select(features).to_numpy(), train["label"])
        return rows["label"].to_numpy(), model.predict_proba(rows.select(features).to_numpy())[:, 1]

    return evaluate


# T35.3
def test_forward_selection_takes_the_signal_and_leaves_its_copy_and_the_noise() -> None:
    evaluate = _logistic_on(_made_up())
    steps, chosen = selection.forward(("noise", "copy", "signal"), ("x",), evaluate, "auc")
    assert chosen == ("signal",)
    assert [s.added for s in steps] == ["signal", None]
    first, last = steps
    assert [t.candidate for t in first.trials] == ["noise", "copy", "signal"]
    by_name = {t.candidate: t for t in first.trials}
    assert by_name["signal"].passed, "it carries the signal"
    assert by_name["copy"].passed, "it carries the signal too, with more noise"
    assert not by_name["noise"].passed
    assert by_name["signal"].new > by_name["copy"].new
    # Once the signal is in, neither its copy nor the noise passes: the selection stops.
    assert [t.candidate for t in last.trials] == ["noise", "copy"]
    assert not any(t.passed for t in last.trials)
    for step in steps:
        for t in step.trials:
            assert t.low <= t.high
            assert t.passed == (t.low > 0)
    # The interval of a step is the 80% one (D-162), narrower than the 95% of D-075.
    y, base = evaluate(("x",))
    _, with_signal = evaluate(("x", "signal"))
    wide = paired_bootstrap(y, with_signal, base, "auc")
    assert wide.low < by_name["signal"].low
    assert by_name["signal"].high < wide.high


def _burdened(n: int = 6_000, seed: int = 11) -> pl.DataFrame:
    """The synthetic training set with a new label: the interest rate and the FICO, plus
    a jump in risk for the 30% of loans with the heaviest payment to income. No linear
    mix of the 30 features draws that jump, so the selection chooses the payment to
    income and the confirmation on validation really runs."""
    frame = prepare_frame(training_set(n, seed=seed))
    pti = with_candidates(frame, (PAYMENT_TO_INCOME,))[PAYMENT_TO_INCOME].to_numpy()
    heavy = pti > np.nanquantile(pti, 0.7)
    logit = (
        -1.5
        + 0.12 * (frame["int_rate"].to_numpy() - 16)
        - 0.01 * (frame["fico"].to_numpy() - 740)
        + 2.5 * heavy
    )
    rng = np.random.default_rng(0)
    label = (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(np.int16)
    return frame.with_columns(pl.Series(LABEL, label))


# T35.4
def test_the_selection_sees_only_training_rows_and_validation_only_confirms(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    frame = _burdened()
    train_ids = set(frame.filter(pl.col(SPLIT) == "train")["id"].to_list())
    inner, inner_cutoff = selection.inner_frame(frame, CUTOFF)
    assert set(inner["id"].to_list()) == train_ids
    assert inner_cutoff == INNER_CUTOFF, "six months back: the inner validation"
    seen: set[int] = set()
    confirmed: list[str] = []
    original = selection.confirm

    def spy(target: str, *args: Any, **kwargs: Any) -> selection.Confirmation:
        confirmed.append(target)
        return original(target, *args, **kwargs)

    monkeypatch.setattr(selection, "confirm", spy)
    found = selection.run(
        frame,
        CUTOFF,
        trials=3,
        candidates=(LOG_INCOME, PAYMENT_TO_INCOME),
        seen=lambda ids: seen.update(ids.to_list()),
    )
    assert seen, "the selection fitted and scored something"
    assert seen <= train_ids, "no validation row reached the selection"
    assert found["pd"].chosen == (PAYMENT_TO_INCOME,), "the label is driven by it"
    assert found["pd"].confirmation is not None
    assert found["pd"].accepted == (PAYMENT_TO_INCOME,)
    assert confirmed == [t for t, o in found.items() if o.chosen]
    assert "pd" in confirmed
    for o in found.values():
        assert (o.confirmation is None) == (not o.chosen)


def _fixed(predictions: dict[tuple[str, ...], np.ndarray], y: np.ndarray) -> selection.Evaluate:
    def evaluate(features: tuple[str, ...]) -> tuple[np.ndarray, np.ndarray]:
        return y, predictions[features]

    return evaluate


# T35.5
def test_the_confirmation_accepts_only_a_clear_improvement_on_validation() -> None:
    rng = np.random.default_rng(5)
    y = (rng.random(4_000) < 0.2).astype(float)
    weak = np.clip(0.2 + 0.05 * (y - 0.2) + rng.normal(0, 0.1, y.size), 0, 1)
    strong = np.clip(0.2 + 0.4 * (y - 0.2) + rng.normal(0, 0.1, y.size), 0, 1)
    new = (*FEATURES, LOG_INCOME)
    better = selection.confirm("pd", _fixed({FEATURES: weak, new: strong}, y), (LOG_INCOME,))
    assert better.accepted
    assert better.low > 0
    assert better.features == (LOG_INCOME,)
    same = selection.confirm("pd", _fixed({FEATURES: weak, new: weak}, y), (LOG_INCOME,))
    assert not same.accepted
    assert same.low <= 0 <= same.high
    assert selection.Outcome("pd", "auc", (), (LOG_INCOME,), same).accepted == ()
    assert selection.Outcome("pd", "auc", (), (LOG_INCOME,), better).accepted == (LOG_INCOME,)

    # Nothing chosen: no confirmation, validation is never asked for.
    asked: list[tuple[str, ...]] = []

    def on_split(features: tuple[str, ...]) -> tuple[np.ndarray, np.ndarray]:
        asked.append(features)
        return y, weak

    nothing = {(*FEATURES, LOG_INCOME): weak, FEATURES: weak}
    found = selection.outcome("pd", _fixed(nothing, y), on_split, (LOG_INCOME,))
    assert found.chosen == ()
    assert found.confirmation is None
    assert found.accepted == ()
    assert asked == []


# T35.6
def test_the_new_features_of_the_pd_keep_their_directions() -> None:
    assert CANDIDATE_DIRECTIONS == {
        PAYMENT_TO_INCOME: 1,
        LOAN_TO_INCOME: 1,
        LOG_INCOME: -1,
        REVOLVING_TO_INCOME: 1,
        DTI_AFTER_LOAN: 1,
        SUB_GRADE_NUMBER: 1,
    }
    assert INSTALMENT not in DIRECTIONS
    assert {k: DIRECTIONS[k] for k in MONOTONE} == MONOTONE
    frame = with_candidates(prepare_frame(training_set(6_000, seed=2)))
    train = frame.filter(pl.col(SPLIT) == "train")
    features = (*FEATURES, *CANDIDATES)
    for c in (0.01, 1.0, 100.0):
        prepare, estimator, _ = fit_logistic(train, c, features)
        assert _wrong_signs(prepare, estimator) == {}, c
    prepare, estimator = fit_lightgbm(train, {}, seed=0, n_estimators=20, features=features)
    by_name = dict(zip(prepare.names, estimator.get_params()["monotone_constraints"], strict=True))
    assert estimator.get_params()["monotone_constraints"] == monotone_constraints(prepare)
    for name, sign in CANDIDATE_DIRECTIONS.items():
        assert by_name[name] == sign, name
    assert by_name[INSTALMENT] == 0


def _result() -> dict[str, Any]:
    """A result made by hand: the PD chooses one candidate and confirms it, the LGD
    chooses nothing."""
    up = selection.Trial(LOG_INCOME, 0.62, 0.64, 0.01, 0.03, True)
    flat = selection.Trial(PAYMENT_TO_INCOME, 0.62, 0.61, -0.02, 0.0, False)
    after = selection.Trial(PAYMENT_TO_INCOME, 0.64, 0.635, -0.01, 0.001, False)
    pd_steps = (selection.Step(LOG_INCOME, (up, flat)), selection.Step(None, (after,)))
    confirmed = selection.Confirmation((LOG_INCOME,), 0.677, 0.69, 0.002, 0.02, True)
    worse = selection.Trial(LOG_INCOME, 0.25, 0.26, -0.02, -0.005, False)
    found = {
        "pd": selection.Outcome("pd", "auc", pd_steps, (LOG_INCOME,), confirmed),
        "lgd": selection.Outcome("lgd", "rmse", (selection.Step(None, (worse,)),), (), None),
    }
    return selection.report(found, date(2014, 1, 1))


# T35.8
def test_the_result_is_published_as_found_and_only_between_the_markers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    result = _result()
    assert result["cutoff"] == "2014-01"
    assert result["pd"]["accepted"] == [LOG_INCOME]
    assert result["lgd"]["accepted"] == []
    assert result["lgd"]["confirmation"] is None
    text = selection.tables(result)
    rows = [
        line for line in text.splitlines() if line.startswith("| 1 ") or line.startswith("| 2 ")
    ]
    assert len(rows) == 4, "one row per trial"
    assert f"| 1 | {LOG_INCOME} | 0.62 | 0.64 | 0.01 | 0.03 | yes | yes |" in rows
    assert "0.677 without, 0.69 with" in text
    assert "accepted" in text
    assert "Nothing was chosen, so there is nothing to confirm." in text

    # Publishing changes only what lies between the markers.
    head, tail = "# Title\n\nBefore.\n\n", "\n\nAfter.\n"
    document = f"{head}{selection.BEGIN}\nold tables\n{selection.END}{tail}"
    published = selection.publish(document, result)
    assert published.startswith(head + selection.BEGIN)
    assert published.endswith(selection.END + tail)
    assert selection.published(published) == text
    assert selection.publish(published, result) == published

    # The command line, on a copy of the real document, with the reading at T0 replaced.
    asked: list[int] = []

    def reading(trials: int) -> dict[str, Any]:
        asked.append(trials)
        return result

    monkeypatch.setattr(selection, "from_database", reading)
    (tmp_path / "docs").mkdir()
    real = (ROOT / selection.DOCUMENT).read_text()
    (tmp_path / selection.DOCUMENT).write_text(real)
    selection.main(["--root", str(tmp_path), "--trials", "3"])
    assert asked == [3]
    assert json.loads((tmp_path / selection.REPORT).read_text()) == result
    written = (tmp_path / selection.DOCUMENT).read_text()
    assert selection.published(written) == text
    assert written.split(selection.BEGIN)[0] == real.split(selection.BEGIN)[0]
    assert written.split(selection.END)[1] == real.split(selection.END)[1]

    # A trial or a confirmation scored on other rows is refused.
    y = np.array([0.0, 1.0, 0.0, 1.0])
    shifted: dict[tuple[str, ...], np.ndarray] = {("x",): np.array([0.2, 0.8, 0.3, 0.7])}

    def other_rows(features: tuple[str, ...]) -> tuple[np.ndarray, np.ndarray]:
        p = shifted.get(features, np.array([0.1, 0.9, 0.2, 0.6]))
        return (y if features == ("x",) else y[::-1]), p

    with pytest.raises(ValueError, match="same rows"):
        selection.forward(("signal",), ("x",), other_rows, "auc")
    with pytest.raises(ValueError, match="same rows"):
        selection.confirm("pd", lambda f: (y if f == FEATURES else y[::-1], y), (LOG_INCOME,))
