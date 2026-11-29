"""T36.2, T36.6 and T36.7: the window of the level read from Postgres, and the monthly flow
retraining out of turn on an outcome alert (step 6.3, D-165 to D-172). Approved by Juan on
2026-11-28.

T36.2 writes a few loans straight into ``clean`` and ``serving``, as the tests of the
monitoring do. T36.6 and T36.7 run the flow as ``test_flows.py`` does: a database and
model names of their own and the small made-up source. The made-up loans of 2010 are
still running in 2012, so the recent cohorts the factor reads are written by the test:
loans the champion would have scored, a quarter of them stopped paying in their first
year, far more than it expects.
"""

import asyncio
import json
import os
import uuid
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import mlflow
import numpy as np
import polars as pl
import psycopg
import pytest
from mlflow import MlflowClient
from psycopg import Connection as PgConnection
from psycopg.rows import dict_row

from credit_risk import flows, level, registry
from credit_risk.features import FEATURES, build_features
from credit_risk.flows import Paths
from credit_risk.model import PDModel, Prepare
from credit_risk.monitoring import store
from credit_risk.monitoring.outcomes import FirstYear
from credit_risk.settings import Settings
from credit_risk.simulator.synthetic import CUTOFF

from .conftest import database_url, dbmate
from .test_flows import ENVIRONMENT, _publish, _remove_models, _task_runs
from .test_monitoring import _loan, _predict, mdb  # noqa: F401 (a fixture)

pytestmark = pytest.mark.integration

TRIALS = 3

# ---------------------------------------------------------------- T36.2

AT = date(2011, 6, 1)  # the window: 2009-08 to 2010-01


def _with_features(conn: PgConnection, prediction_id: int, int_rate: float) -> None:
    conn.execute(
        "UPDATE serving.predictions SET features = features || %s::jsonb WHERE prediction_id = %s",
        (json.dumps({"int_rate": int_rate}), prediction_id),
    )


def _hand_model() -> PDModel:
    prepare = Prepare("linear", features=("int_rate",)).fit(
        pl.DataFrame({"int_rate": [6.0, 12.0, 18.0, 25.0]})
    )
    estimator = SimpleNamespace(coef_=np.array([[0.8]]), intercept_=np.array([-2.0]))
    return PDModel("by hand", prepare, estimator, (36,))


# T36.2
def test_the_window_reads_its_six_cohorts_with_only_what_is_known_at_the_month(
    mdb: PgConnection,  # noqa: F811 (the fixture imported above)
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    jan, aug = date(2010, 1, 1), date(2009, 8, 1)
    # Outside the window, before and after: never read.
    _loan(mdb, 1, date(2009, 7, 1), status="Charged Off", delivered=date(2010, 1, 1),
          last_paid=date(2009, 9, 1))  # fmt: skip
    _loan(mdb, 6, date(2010, 2, 1))
    # Stopped paying in its first year, known at the month: early.
    _loan(mdb, 2, aug, status="Charged Off", delivered=date(2010, 5, 1),
          last_paid=date(2010, 3, 1))  # fmt: skip
    # The same, but delivered after the month: not known yet, so not early.
    _loan(mdb, 3, jan, status="Charged Off", delivered=date(2011, 7, 1),
          last_paid=date(2010, 6, 1))  # fmt: skip
    # Stopped paying after its first year: not early.
    _loan(mdb, 4, jan, status="Charged Off", delivered=date(2011, 5, 1),
          last_paid=date(2011, 3, 1))  # fmt: skip
    _loan(mdb, 5, jan)
    _loan(mdb, 7, jan)
    rates = {1: 10.0, 2: 12.0, 3: 14.0, 4: 16.0, 5: 18.0, 6: 20.0, 7: 22.0}
    listed = {1: date(2009, 7, 1), 2: aug, 3: jan, 4: jan, 5: jan, 6: date(2010, 2, 1), 7: jan}
    # The API's PD is stored as 0.9 for every loan: the factor must not read it.
    for loan, rate in rates.items():
        _with_features(mdb, _predict(mdb, loan, listed[loan], 0.9), rate)
    # A loan scored again by a later version: its first prediction counts.
    _with_features(mdb, _predict(mdb, 7, jan, 0.9, version="2"), 5.0)

    found = store.window_loans(mdb, level.window(AT), AT)

    assert sorted(found["id"].to_list()) == [2, 3, 4, 5, 7]
    early = dict(zip(found["id"].to_list(), found["early"].to_list(), strict=True))
    assert early == {2: True, 3: False, 4: False, 5: False, 7: False}
    assert found.filter(pl.col("id") == 7)["int_rate"].item() == 22.0
    assert found.columns[: len(FEATURES) + 1] == ["id", *FEATURES]

    # The factor scores those loans again with the model it corrects (D-169).
    model = _hand_model()
    shares = FirstYear({}, {36: 0.4})
    monkeypatch.setattr(registry, "load", lambda _name, _version: model)
    monkeypatch.setattr(store, "first_year_shares", lambda _conn, _at: shares)
    fit = level.fit_of(mdb, "x-pd", "1", AT)
    again = model.predict_pd(found).to_numpy()
    assert fit.loans == 5
    assert fit.defaults == 1
    assert fit.expected == pytest.approx(float(np.sum(0.4 * again)))
    assert fit.expected != pytest.approx(5 * 0.4 * 0.9)


# ---------------------------------------------------------------- T36.6, T36.7

TRIGGERED = date(2012, 2, 1)  # out of the quarterly cadence; its window is 2010-04 to 09
FAILED = date(2012, 3, 1)
#: Made-up loans of the window, numbered far from the source's.
FIRST_ID = 9_000_000
PER_COHORT = 80


@dataclass
class Scenario:
    paths: Paths
    prefix: str
    conninfo: str
    folder: Path
    champion: str
    state: Any = None
    alerts: list[dict[str, Any]] | None = None


def _window_loans(conn: Any, scenario: Scenario, training_set: str, lgd: str) -> int:
    """Loans of the window as the API would have stored them, with their outcomes: a
    quarter of the cohorts 2010-04 to 08 stopped paying in their first year. The cohort
    2010-09, the one the early warning of 2012-02 reads, has no defaults, so that only
    the alert the test writes can start the retraining."""
    listings = flows._features(training_set, scenario.paths)
    rows = build_features(listings).select(FEATURES).head(PER_COHORT).to_dicts()
    load_id = conn.execute(
        "SELECT max(load_id) FROM ops.ingest_log WHERE stream = 'outcomes' AND layer = 'clean'"
    ).fetchone()[0]
    loan_id, defaults = FIRST_ID, 0
    for cohort in level.window(TRIGGERED):
        for k, features in enumerate(rows):
            loan_id += 1
            request = uuid.uuid4()
            conn.execute(
                "INSERT INTO serving.requests (request_id, endpoint, status, latency_ms,"
                " api_version) VALUES (%s, '/predict', 200, 1, 'test')",
                (request,),
            )
            conn.execute(
                """
                INSERT INTO serving.predictions
                    (request_id, loan_id, listed, pd_version, lgd_version, api_version,
                     covered, pd, lgd, ead, expected_loss, el_rate, contributions,
                     features, request)
                VALUES (%s, %s, %s, %s, %s, 'test', true, 0.1, 0.8, 10000, 800, 0.08, '{}',
                        %s, '{}')
                """,
                (request, loan_id, cohort, scenario.champion, lgd, json.dumps(features)),
            )
            if cohort < date(2010, 9, 1) and k % 4 == 0:
                defaults += 1
                conn.execute(
                    "INSERT INTO clean.outcomes (period, load_id, id, loan_status,"
                    " last_pymnt_d, funded_amnt) VALUES ('2012-01-01', %s, %s, 'Charged Off',"
                    " %s, 10000)",
                    (load_id, loan_id, store.add_months(cohort, 3)),
                )
    return defaults


def _seed_alert(conn: Any, period: date, kind: str) -> None:
    conn.execute(
        "INSERT INTO ops.alerts (kind, severity, period, message, details)"
        " VALUES (%s, 'warning', %s, 'seeded by the test', %s)",
        (kind, period, json.dumps({"signal": f"seeded {kind}"})),
    )


@pytest.fixture(scope="module")
def scenario(settings: Settings, tmp_path_factory: pytest.TempPathFactory) -> Iterator[Scenario]:
    """Champions at 2012-01; then 2012-02 with an early warning written in ``ops.alerts``
    and the loans of its window."""
    folder = tmp_path_factory.mktemp("level")
    _publish(folder / "source.csv.gz", folder / "landing", TRIGGERED)
    paths = Paths(
        landing=str(folder / "landing"),
        reports=str(folder / "validation"),
        training_sets=str(folder / "training_sets"),
    )
    name = f"test_level_{uuid.uuid4().hex[:8]}"
    prefix = f"test-level-{uuid.uuid4().hex[:8]}-"
    with psycopg.connect(settings.postgres_conninfo(), autocommit=True) as admin:
        admin.execute(f'CREATE DATABASE "{name}"')
    previous = {k: os.environ.get(k) for k in ENVIRONMENT}
    mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", "http://localhost:5000"))
    try:
        dbmate(database_url(settings, name), "up")
        for key in ("API_URL", "API_ADMIN_KEY"):
            os.environ.pop(key, None)
        os.environ["POSTGRES_DB"] = name
        os.environ["CREDIT_RISK_COMMIT"] = "a" * 40
        conninfo = settings.postgres_conninfo().replace(
            f"dbname={settings.postgres_db}", f"dbname={name}"
        )
        first = flows.monthly(f"{CUTOFF:%Y-%m}", paths, prefix, TRIALS)
        champion = registry.champion(f"{prefix}pd")
        assert champion is not None
        found = Scenario(paths, prefix, conninfo, folder, champion)
        with psycopg.connect(conninfo, autocommit=True) as conn:
            lgd = registry.champion(f"{prefix}lgd")
            assert _window_loans(conn, found, first["training_set"], str(lgd)) > 0
            _seed_alert(conn, TRIGGERED, "early_warning")
        found.state = flows.monthly(f"{TRIGGERED:%Y-%m}", paths, prefix, TRIALS, return_state=True)
        with psycopg.connect(conninfo, row_factory=dict_row) as conn:
            found.alerts = conn.execute("SELECT * FROM ops.alerts ORDER BY alert_id").fetchall()
        yield found
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        _remove_models(prefix)
        with psycopg.connect(settings.postgres_conninfo(), autocommit=True) as admin:
            admin.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')


# T36.6
def test_an_outcome_alert_retrains_out_of_turn_and_corrects_the_level(
    scenario: Scenario,
) -> None:
    assert scenario.state.is_completed(), scenario.state.message
    summary = scenario.state.result()
    assert summary["retrained"]
    assert summary["triggered"]["alerts"] == ["early_warning"]
    assert summary["triggered"]["champion"] == scenario.champion
    assert summary["triggered"]["fires"]
    assert summary["triggered"]["fit"]["low"] > 1, "the champion misses the first year too"

    tasks = asyncio.run(_task_runs(summary["flow_run"]))
    for name in ("load", "monitor", "trigger", "version", "train-pd", "level", "train-lgd",
                 "buy-rule", "reference"):  # fmt: skip
        assert [t.state.is_completed() for t in tasks[name]] == [True], name

    # The usual rules first; the champion they leave gets its factor (D-171).
    done = summary["level"]
    name = f"{scenario.prefix}pd"
    assert done.base in {scenario.champion, summary["pd"].version}
    assert done.version is not None
    assert done.promoted
    assert done.changed
    assert done.factor > 1
    assert registry.champion(name) == done.version
    tags = MlflowClient().get_model_version(name, done.version).tags
    assert tags[level.BASE] == done.base
    assert tags[level.PERIOD] == "2012-02"
    run = MlflowClient().get_run(str(MlflowClient().get_model_version(name, done.version).run_id))
    assert run.data.tags[registry.DECISION] == "promoted"
    evidence = mlflow.artifacts.load_dict(f"{run.info.artifact_uri}/{registry.EVIDENCE}")
    assert evidence["level"]["cohorts"] == [f"{c:%Y-%m}" for c in level.window(TRIGGERED)]

    # The decision is in the alerts, as every promotion is.
    assert scenario.alerts is not None
    promoted = [
        a
        for a in scenario.alerts
        if a["kind"] == "promoted" and a["model"] == name and a["version"] == done.version
    ]
    assert len(promoted) == 1
    assert promoted[0]["period"] == TRIGGERED
    assert promoted[0]["previous"] == done.base


# T36.7
def test_a_month_that_fails_validation_does_not_retrain_even_with_alerts(
    scenario: Scenario, tmp_path: Path
) -> None:
    _publish(tmp_path / "source_bad.csv.gz", Path(scenario.paths.landing), FAILED,
             bad=(FAILED, "grade", "Z"))  # fmt: skip
    with psycopg.connect(scenario.conninfo, autocommit=True) as conn:
        _seed_alert(conn, FAILED, "early_warning")
        _seed_alert(conn, FAILED, "performance_drop")
    name = f"{scenario.prefix}pd"
    versions = sorted(v.version for v in MlflowClient().search_model_versions(f"name='{name}'"))
    champion = registry.champion(name)

    state = flows.monthly(
        f"{FAILED:%Y-%m}", scenario.paths, scenario.prefix, TRIALS, return_state=True
    )

    assert state.is_failed()
    tasks = asyncio.run(_task_runs(state.state_details.flow_run_id))
    assert list(tasks) == ["load"]
    after = sorted(v.version for v in MlflowClient().search_model_versions(f"name='{name}'"))
    assert after == versions
    assert registry.champion(name) == champion
