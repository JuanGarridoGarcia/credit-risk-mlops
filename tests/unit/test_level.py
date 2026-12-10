"""T36.1 to T36.5: the level of the PD corrected with the first year of the recent cohorts
and the retraining started by the outcome alerts (step 6.3, D-165 to D-172). Approved by
Juan on 2026-11-28.

The factor and its window are pure functions; the level version and its promotion run
on an MLflow store of their own (the one of ``test_flows.py``), with the factor given;
the trigger runs the monthly flow with every task replaced by one that only says it ran.
"""

import math
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import mlflow
import numpy as np
import polars as pl
import pytest
from mlflow import MlflowClient
from prefect import task
from prefect.testing.utilities import prefect_test_harness
from scipy.stats import rankdata
from sklearn.metrics import roc_auc_score

from credit_risk import card, flows, level, pipeline, registry
from credit_risk.api.champions import Registry
from credit_risk.features import build_features
from credit_risk.model import PDModel, Prepare
from credit_risk.monitoring.outcomes import FirstYear
from credit_risk.snapshot import FEATURES, SPLIT, content_hash
from tests.synthetic import CUTOFF, training_set
from tests.unit.test_flows import COMMIT, TRIALS, local_mlflow  # noqa: F401 (a fixture)

pytestmark = pytest.mark.filterwarnings(
    "ignore:The ``noload`` loader strategy is deprecated:sqlalchemy.exc.SADeprecationWarning"
)

#: Share of the defaults that come in the first year, by grade (D-143).
SHARES = FirstYear({(36, "A"): 0.3, (36, "B"): 0.4}, {36: 0.35})


def _model() -> PDModel:
    """A PD by hand: the higher the rate, the higher the risk."""
    train = pl.DataFrame({"int_rate": [6.0, 12.0, 18.0, 25.0]})
    prepare = Prepare("linear", features=("int_rate",)).fit(train)
    estimator = SimpleNamespace(coef_=np.array([[0.8]]), intercept_=np.array([-2.0]))
    return PDModel("by hand", prepare, estimator, (36,), platt=(1.0, 0.0))


def _loans(n: int, seed: int) -> pl.DataFrame:
    rng = np.random.default_rng(seed)
    return pl.DataFrame(
        {
            "int_rate": rng.uniform(6, 25, n),
            "term": [36] * n,
            "grade": rng.choice(["A", "B"], n).tolist(),
        }
    )


def _with_defaults(loans: pl.DataFrame, k: int, seed: int) -> pl.DataFrame:
    """``k`` of the loans stopped paying in their first year, chosen at random."""
    early = np.zeros(loans.height, dtype=bool)
    early[np.random.default_rng(seed).choice(loans.height, k, replace=False)] = True
    return loans.with_columns(pl.Series("early", early))


def _weights(loans: pl.DataFrame) -> np.ndarray:
    return np.array([SHARES.share(36, g) for g in loans["grade"]], dtype=np.float64)


def _expected(model: PDModel, loans: pl.DataFrame) -> float:
    return float(np.sum(_weights(loans) * model.predict_pd(loans).to_numpy()))


# T36.1
def test_the_factor_matches_the_first_year_defaults_and_keeps_the_ranking() -> None:
    model, loans = _model(), _loans(20_000, seed=1)
    before = _expected(model, loans)
    k = round(1.2 * before)
    loans = _with_defaults(loans, k, seed=2)

    found = level.measure(model, loans, SHARES)

    assert (found.loans, found.defaults) == (20_000, k)
    assert found.expected == pytest.approx(before)
    assert found.ratio == pytest.approx(1.2, rel=1e-3)
    assert found.applies
    assert found.low > 1
    assert found.factor == found.estimate > 1
    fixed = level.corrected(model, found.factor)
    # The corrected model expects exactly the defaults observed.
    assert _expected(fixed, loans) == pytest.approx(k, rel=1e-9)
    pd_before, pd_after = model.predict_pd(loans).to_numpy(), fixed.predict_pd(loans).to_numpy()
    assert np.all((pd_after > 0) & (pd_after < 1))
    assert np.all(pd_after > pd_before)
    assert np.array_equal(rankdata(pd_before), rankdata(pd_after)), "the same order"
    y = loans["early"].to_numpy()
    assert roc_auc_score(y, pd_after) == pytest.approx(roc_auc_score(y, pd_before), abs=1e-12)
    # On the odds: the intercept of Platt moves by log c; two factors multiply.
    assert fixed.platt[0] == 1.0
    assert fixed.platt[1] == pytest.approx(math.log(found.factor))
    twice = level.corrected(fixed, 1.5)
    assert twice.params["level"] == pytest.approx(1.5 * found.factor)
    assert twice.platt[1] == pytest.approx(math.log(1.5 * found.factor))


def test_a_factor_within_the_noise_is_one_and_fewer_defaults_lower_the_pd() -> None:
    model, loans = _model(), _loans(20_000, seed=3)
    expected = _expected(model, loans)

    as_expected = level.measure(model, _with_defaults(loans, round(expected), 4), SHARES)
    assert as_expected.low < 1 < as_expected.high
    assert not as_expected.applies
    assert as_expected.factor == 1.0

    fewer = level.measure(model, _with_defaults(loans, round(0.7 * expected), 5), SHARES)
    assert fewer.applies
    assert fewer.high < 1
    assert fewer.factor == fewer.estimate < 1
    lowered = level.corrected(model, fewer.factor).predict_pd(loans).to_numpy()
    assert np.all(lowered < model.predict_pd(loans).to_numpy())

    # A term the model does not cover, or a grade with no known share, is left out.
    other = pl.DataFrame({"int_rate": [10.0, 20.0], "term": [60, 36], "grade": ["A", "Z"],
                          "early": [True, True]})  # fmt: skip
    shares = FirstYear({(36, "A"): 0.3}, {})
    assert level.measure(model, other, shares) == level.EMPTY
    with pytest.raises(ValueError, match="positive"):
        level.corrected(model, 0.0)


# T36.2 (the window; the outcomes known at the month and the scoring again are in
# tests/integration/test_level.py, because they live in the query)
def test_the_window_is_the_six_newest_cohorts_with_a_known_first_year() -> None:
    assert level.window(date(2016, 6, 1)) == tuple(
        date(y, m, 1) for y, m in [(2014, 8), (2014, 9), (2014, 10), (2014, 11), (2014, 12),
                                   (2015, 1)]
    )  # fmt: skip
    assert level.window(date(2016, 1, 1))[-1] == date(2014, 8, 1), "M - 17"
    assert level.window(date(2016, 1, 1))[0] == date(2014, 3, 1), "M - 22"


# ---------------------------------------------------------------- in the registry

PREFIX = "t36-"
NAME = f"{PREFIX}pd"
FIRST = date(2014, 2, 1)
SECOND = date(2014, 3, 1)
CLEAR = level.Fit(9_000, 600, 450.0, 600 / 450, 1.36, 1.24, 1.49)
NOISE = level.Fit(9_000, 460, 450.0, 460 / 450, 1.02, 0.93, 1.12)


@dataclass
class Story:
    listings: pl.DataFrame
    first: str
    rejected: registry.Verdict
    levelled: level.Update
    again: level.Update
    versions: list[str]
    calm: level.Update
    after_calm: list[str]


def _versions() -> list[str]:
    return sorted((v.version for v in MlflowClient().search_model_versions(f"name='{NAME}'")),
                  key=int)  # fmt: skip


@pytest.fixture(scope="module")
def story(local_mlflow: Path) -> Story:  # noqa: F811 (the fixture imported above)
    """A first champion; a challenger no better, rejected; the level of the champion with a
    factor clear of the noise, twice in the same month; then a month within the noise."""
    listings = training_set(seed=36)
    version = content_hash({FEATURES: listings})
    first = pipeline.retrain_pd(listings, CUTOFF, version, prefix=PREFIX, trials=TRIALS)
    assert registry.champion(NAME) == first.version
    # A copy of the champion: not better beyond the noise, so the usual rules reject it.
    mlflow.set_experiment(NAME)
    with mlflow.start_run(run_name="copy of the champion") as run:
        mlflow.set_tag("model", "copy")
    source = registry.log_model(run.info.run_id, registry.load(NAME, first.version))
    copy = registry.register(NAME, run.info.run_id, source)
    rejected = registry.promote(NAME, copy, listings.filter(pl.col(SPLIT) == "validation"),
                                target="pd", resamples=200)  # fmt: skip

    fits = {FIRST: CLEAR, SECOND: NOISE}
    patch = pytest.MonkeyPatch()
    patch.setattr(level, "fit_of", lambda _conn, _name, _version, period: fits[period])

    def validation_of(training_set: str) -> pl.DataFrame:
        assert training_set == version, "the validation of the base version's training set"
        return listings.filter(pl.col(SPLIT) == "validation")

    try:
        levelled = level.update(None, NAME, FIRST, validation_of, commit=COMMIT)
        versions = _versions()
        again = level.update(None, NAME, FIRST, validation_of, commit=COMMIT)
        registry.rollback(NAME)
        calm = level.update(None, NAME, SECOND, validation_of, commit=COMMIT)
    finally:
        patch.undo()
    return Story(listings, first.version, rejected, levelled, again, versions, calm, _versions())


# T36.3
def test_the_level_version_is_its_base_with_the_factor_and_rolls_back(story: Story) -> None:
    done = story.levelled
    assert done.version is not None
    base = registry.load(NAME, story.first)
    found = registry.load(NAME, done.version)
    rows = build_features(story.listings.head(500))
    expected = level.corrected(base, CLEAR.factor).predict_pd(rows).to_numpy()
    assert np.allclose(found.predict_pd(rows).to_numpy(), expected, rtol=0, atol=1e-15)
    # The API loads it as it loads any version.
    assert isinstance(Registry(PREFIX).load("pd", done.version), PDModel)

    tags = MlflowClient().get_model_version(NAME, done.version).tags
    assert tags[level.BASE] == story.first
    assert tags[level.PERIOD] == "2014-02"
    assert tags[registry.ROLE] == "level"
    run = MlflowClient().get_run(str(MlflowClient().get_model_version(NAME, done.version).run_id))
    assert float(run.data.tags["level.factor"]) == pytest.approx(CLEAR.factor, abs=1e-6)
    assert float(run.data.tags["level.low"]) == pytest.approx(CLEAR.low, abs=1e-6)
    assert float(run.data.tags["level.high"]) == pytest.approx(CLEAR.high, abs=1e-6)
    evidence = mlflow.artifacts.load_dict(f"{run.info.artifact_uri}/{registry.EVIDENCE}")
    assert evidence["level"]["cohorts"] == [f"{c:%Y-%m}" for c in level.window(FIRST)]
    assert evidence["level"]["base_version"] == story.first
    assert evidence["level"]["factor"] == pytest.approx(CLEAR.factor)
    text = mlflow.artifacts.load_text(f"{run.info.artifact_uri}/{card.CARD_FILE}")
    assert f"A level version (D-171): version {story.first} with its odds" in text
    assert f"multiplied by {CLEAR.factor:.4f}" in text
    assert "Outcome: promoted." in text

    # Rollback goes back to the version it corrects.
    assert registry.champion(NAME) == story.first, "rolled back in the story"


# T36.4
def test_the_champion_after_the_usual_rules_gets_its_factor_only_out_of_the_noise(
    story: Story,
) -> None:
    assert not story.rejected.passed, "a challenger no better is not promoted"
    done = story.levelled
    assert done.base == story.first, "the factor goes to the champion the rules left"
    assert done.fit == CLEAR
    assert done.promoted
    tags = (
        MlflowClient()
        .get_run(str(MlflowClient().get_model_version(NAME, str(done.version)).run_id))
        .data.tags
    )
    assert tags[registry.DECISION] == "promoted"
    assert tags[registry.AGAINST] == story.first
    # The same month again: the same version, nothing registered twice (D-101).
    assert story.again.version == done.version
    assert story.again.promoted
    assert _versions() == story.after_calm
    assert story.versions == story.after_calm, "nothing registered after the first level"
    # Within the noise: no version, the champion as it was.
    assert story.calm.base == story.first
    assert story.calm.fit == NOISE
    assert story.calm.version is None
    assert not story.calm.promoted


# ---------------------------------------------------------------- the trigger


class _Connection:
    """Answers the query of the alerts of the month with the kinds asked for and seeded."""

    def __init__(self, seeded: set[str]) -> None:
        self.seeded = seeded
        self.asked: list[Any] = []

    def execute(self, _query: str, params: tuple[date, list[str]]) -> Any:
        self.asked.append(params)
        kinds = sorted(self.seeded & set(params[1]))
        return SimpleNamespace(fetchall=lambda: [(k,) for k in kinds])


# T36.5
@pytest.mark.parametrize(
    ("seeded", "champion_fit", "fires", "measured"),
    [
        ({"early_warning"}, CLEAR, True, True),
        ({"performance_drop", "prediction_drift"}, CLEAR, True, True),
        ({"early_warning"}, NOISE, False, True),
        ({"prediction_drift"}, CLEAR, False, False),
        (set(), CLEAR, False, False),
    ],
    ids=["warning-clear", "drop-clear", "warning-noise", "drift-alone", "nothing"],
)
def test_an_outcome_alert_retrains_only_if_the_champion_also_misses(
    monkeypatch: pytest.MonkeyPatch,
    seeded: set[str],
    champion_fit: level.Fit,
    fires: bool,
    measured: bool,
) -> None:
    measures: list[tuple[str, str, date]] = []

    def fit_of(_conn: Any, name: str, version: str, period: date) -> level.Fit:
        measures.append((name, version, period))
        return champion_fit

    monkeypatch.setattr(level, "fit_of", fit_of)
    monkeypatch.setattr(registry, "champion", lambda _name: "7")
    conn = _Connection(seeded)
    month = date(2016, 2, 1)

    found = level.trigger(conn, month, "p-")

    assert conn.asked == [(month, list(level.TRIGGERS))]
    assert found.alerts == tuple(sorted(seeded & set(level.TRIGGERS)))
    assert found.fires is fires
    assert measures == ([("p-pd", "7", month)] if measured else [])


@dataclass(frozen=True)
class _Done:
    covered_terms: tuple[int, ...] = (36,)
    changed: bool = False


def _fake_tasks(monkeypatch: pytest.MonkeyPatch, fires: bool) -> list[str]:
    """Replace every task of the monthly flow by one that only says it ran."""
    ran: list[str] = []

    @task(name="load")
    def load(period: str, paths: Any) -> int:
        ran.append("load")
        return 1

    @task(name="monitor")
    def monitor(period: str, prefix: str) -> dict[str, Any]:
        ran.append("monitor")
        return {}

    @task(name="trigger")
    def trigger(period: str, prefix: str) -> dict[str, Any]:
        ran.append("trigger")
        return {"alerts": ["early_warning"], "champion": "1", "fit": None, "fires": fires}

    @task(name="version")
    def version(period: str, paths: Any) -> str:
        ran.append("version")
        return "v"

    @task(name="train-pd")
    def train_pd(period: str, version: str, paths: Any, prefix: str, trials: int) -> _Done:
        ran.append("train-pd")
        return _Done()

    @task(name="level")
    def level_(period: str, paths: Any, prefix: str) -> _Done:
        ran.append("level")
        return _Done()

    @task(name="train-lgd")
    def train_lgd(
        period: str, version: str, terms: Any, paths: Any, prefix: str, trials: int
    ) -> _Done:
        ran.append("train-lgd")
        return _Done()

    @task(name="buy-rule")
    def buy_rule(period: str, version: str, paths: Any, prefix: str) -> bool:
        ran.append("buy-rule")
        return False

    @task(name="reference")
    def reference(period: str, prefix: str) -> bool:
        ran.append("reference")
        return False

    @task(name="business")
    def business(period: str, prefix: str) -> dict[str, Any]:
        ran.append("business")
        return {}

    @task(name="thresholds")
    def thresholds(period: str, prefix: str) -> int:
        ran.append("thresholds")
        return 3

    for attribute, fake in {
        "load_task": load, "monitor_task": monitor, "trigger_task": trigger,
        "version_task": version, "train_pd_task": train_pd, "level_task": level_,
        "train_lgd_task": train_lgd, "buy_rule_task": buy_rule, "reference_task": reference,
        "business_task": business, "thresholds_task": thresholds,
    }.items():  # fmt: skip
        monkeypatch.setattr(flows, attribute, fake)
    return ran


TRAINING = ["version", "train-pd", "level", "train-lgd", "buy-rule", "reference"]


def test_the_flow_retrains_out_of_turn_once_and_a_quarter_month_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with prefect_test_harness():
        fired = _fake_tasks(monkeypatch, fires=True)
        summary = flows.monthly("2014-02")
        assert fired == ["load", "monitor", "business", "trigger", *TRAINING, "thresholds"]
        assert summary["retrained"]
        assert summary["triggered"]["fires"]

        quiet = _fake_tasks(monkeypatch, fires=False)
        summary = flows.monthly("2014-02")
        assert quiet == ["load", "monitor", "business", "trigger", "thresholds"], (
            "the alert is kept, nothing retrains"
        )
        assert not summary["retrained"]

        # A quarter month retrains by the calendar; the trigger is not even asked.
        quarter = _fake_tasks(monkeypatch, fires=True)
        summary = flows.monthly("2014-04")
        assert quarter == ["load", "monitor", "business", *TRAINING, "thresholds"]
        assert summary["retrained"]
        assert summary["triggered"] is None
