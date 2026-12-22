"""T17.4 to T17.8: the simulated clock (D-107), the retraining cadence (D-106) and the
alerts table (D-108) against the services of docker compose, approved by Juan on
2026-11-24; T21.2 to T21.5: the simulated investor inside the clock (D-123 to D-129),
approved by Juan on 2026-11-25; T24.1 to T24.3, T27.2, T27.4 and T27.5: the monitoring of
each month inside the clock (D-138 to D-146), and T31.1, T31.2: the run of every task in
``ops.task_runs`` (D-154), approved by Juan on 2026-11-26; T33.5 and T33.6: the study of
the thresholds (D-150) and its command line on the history the story leaves (D-157),
approved by Juan on 2026-11-26; T64.2, T64.6, T64.7 and T65.2 to T65.4: the thresholds of
each month and the business value inside the clock (D-311 to D-314), approved by Juan on
2026-12-10; T66.1 to T66.3 and T66.6: the single measurement of the business value on the
made-up system the story leaves, approved by Juan on 2026-12-10; T64.9: a rollback after the
story writes the thresholds of the next month for the pair it leaves (D-225, E-121),
and T17.10: one advance at a time (D-227), approved by Juan on 2026-12-14.

As in ``test_flows.py``, the flows run in this process on a database of their own and model
names of their own, with the small made-up source of ``credit_risk.simulator.synthetic``;
the API runs in a process of its own on the same database and model names. The clock starts
at 2012-01 (its first retraining month) and the source goes up to 2012-06. One story runs
once for the module: advances of 2012-01 and 02, one on a broken delivery of 2012-03, 03
again, one of 04 with the API out of reach, 04 again; each test checks one part of it.
"""

import asyncio
import csv
import gzip
import json
import os
import shutil
import uuid
from collections.abc import Iterator
from contextlib import ExitStack
from dataclasses import dataclass, field, replace
from datetime import date, datetime
from pathlib import Path
from typing import Any

import httpx
import mlflow
import polars as pl
import psycopg
import pytest
from mlflow import MlflowClient
from playwright.sync_api import Page, Request, sync_playwright
from prefect.client.orchestration import get_client
from psycopg.rows import dict_row

from credit_risk import alerts, business, buy_rule, flows, registry, thresholds, value
from credit_risk.api.demo import GUARANTEED
from credit_risk.api.scoring import Champions
from credit_risk.contracts import LISTING_COLUMNS, LISTINGS, delivery_path
from credit_risk.flows import Paths
from credit_risk.ingest import read_delivery
from credit_risk.monitoring import calibrate, ladder
from credit_risk.monitoring import store as monitoring
from credit_risk.settings import Settings
from credit_risk.simulator import business_value, clock, demo_file, pair_change, replayer
from credit_risk.simulator.clock import World
from credit_risk.simulator.publish import load_prepared
from credit_risk.simulator.rows import month_text
from credit_risk.simulator.synthetic import write_source
from tests.api_support import ADMIN_KEY, PREDICT_KEY
from tests.calibrate_support import ASKED, months_found, spied_study
from tests.investor_support import check_month
from tests.web.conftest import dollars, pct

from .api_process import api_process, free_port
from .conftest import REPO_ROOT, database_url, dbmate, ready
from .test_flows import ENVIRONMENT, _remove_models, _task_runs

pytestmark = pytest.mark.integration

TRIALS = 3
START = "2012-01"
UNTIL = date(2012, 6, 1)
BAD_MONTH = date(2012, 3, 1)
#: Small batches (a month of the made-up source has about 15 listings), so that each
#: month takes several requests; the API's limit is 1,000.
SMALL_BATCH = 4
INVESTED = [date(2012, m, 1) for m in range(2, 7)]


@dataclass
class Story:
    """What the clock did, step by step, and where."""

    paths: Paths
    prefix: str
    conninfo: str
    good: World
    clocks: list[date | None] = field(default_factory=list)
    summaries: dict[str, dict[str, Any]] = field(default_factory=dict)
    failed: Any = None
    #: The advance of 2012-04 with the API out of reach, and the clock after it.
    down: Any = None
    down_clock: date | None = None


def _world(folder: Path, name: str, bad: tuple[date, str, str] | None = None) -> World:
    source = folder / f"{name}.csv.gz"
    sha = write_source(source, until=UNTIL, bad=bad)
    return World(source=str(source), source_sha256=sha, cache=str(folder / f"cache_{name}"))


def _advance(story: Story, world: World | None = None, **kwargs: Any) -> Any:
    return clock.advance(world or story.good, story.paths, START, story.prefix, TRIALS, **kwargs)


@pytest.fixture(scope="module")
def story(settings: Settings, tmp_path_factory: pytest.TempPathFactory) -> Iterator[Story]:
    """An empty clock advanced: 2012-01, 02, a failed 03, 03 again, a failed 04, 04."""
    folder = tmp_path_factory.mktemp("clock")
    name = f"test_clock_{uuid.uuid4().hex[:8]}"
    prefix = f"test-clock-{uuid.uuid4().hex[:8]}-"
    with psycopg.connect(settings.postgres_conninfo(), autocommit=True) as admin:
        admin.execute(f'CREATE DATABASE "{name}"')
    previous = {k: os.environ.get(k) for k in (*ENVIRONMENT, "API_PREDICT_KEY")}
    mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", "http://localhost:5000"))
    patch = pytest.MonkeyPatch()
    servers = ExitStack()
    try:
        dbmate(database_url(settings, name), "up")
        os.environ["POSTGRES_DB"] = name
        os.environ["CREDIT_RISK_COMMIT"] = "e" * 40
        url = servers.enter_context(api_process(name, prefix, ready=False))
        # The API of this story, not the one of compose; the flow tells it of new
        # champions (D-111) and the investor buys through it (D-124).
        os.environ.update(API_URL=url, API_ADMIN_KEY=ADMIN_KEY, API_PREDICT_KEY=PREDICT_KEY)
        patch.setattr(replayer, "BATCH", SMALL_BATCH)
        story = Story(
            paths=Paths(
                landing=str(folder / "landing"),
                reports=str(folder / "validation"),
                training_sets=str(folder / "training_sets"),
            ),
            prefix=prefix,
            conninfo=settings.postgres_conninfo().replace(
                f"dbname={settings.postgres_db}", f"dbname={name}"
            ),
            good=_world(folder, "good"),
        )
        bad = _world(folder, "bad", bad=(BAD_MONTH, "grade", "Z"))
        story.clocks.append(clock.now())
        for _ in range(2):
            summary = _advance(story)
            story.summaries[summary["period"]] = summary
            story.clocks.append(clock.now())
        story.failed = _advance(story, bad, return_state=True)
        story.clocks.append(clock.now())
        summary = _advance(story)
        story.summaries[summary["period"]] = summary
        story.clocks.append(clock.now())
        # 2012-04 with the API out of reach: the investor tries 1 + 3 times (no waits
        # here) and the clock stays (D-125); then 2012-04 again with the API back.
        os.environ["API_URL"] = f"http://127.0.0.1:{free_port()}"
        patch.setattr(
            clock, "invest_task", replayer.invest_task.with_options(retry_delay_seconds=0)
        )
        story.down = _advance(story, return_state=True)
        story.down_clock = clock.now()
        os.environ["API_URL"] = url
        patch.setattr(clock, "invest_task", replayer.invest_task)
        summary = _advance(story)
        story.summaries[summary["period"]] = summary
        story.clocks.append(clock.now())
        yield story
    finally:
        servers.close()
        patch.undo()
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        _remove_models(prefix)
        _remove_toy(f"{prefix}toy")
        with psycopg.connect(settings.postgres_conninfo(), autocommit=True) as admin:
            admin.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')


def _remove_toy(name: str) -> None:
    client = MlflowClient()
    if client.search_registered_models(f"name='{name}'"):
        client.delete_registered_model(name)


def _alerts(story: Story) -> list[dict[str, Any]]:
    with psycopg.connect(story.conninfo, row_factory=dict_row) as conn:
        return conn.execute("SELECT * FROM ops.alerts ORDER BY alert_id").fetchall()


def _month(text: str) -> date:
    return date.fromisoformat(f"{text}-01")


# T17.4
def test_advance_moves_one_month_at_a_time_from_an_empty_clock(story: Story) -> None:
    assert story.clocks[:3] == [None, _month("2012-01"), _month("2012-02")]
    assert list(story.summaries) == ["2012-01", "2012-02", "2012-03", "2012-04"]
    # The first advance delivers the history; each later one, its own month only.
    landing = sorted(p.name for p in Path(story.paths.landing).iterdir())
    assert landing[0] == "2007-06"
    assert landing[-1] == "2012-04", "nothing published beyond the clock"
    assert story.summaries["2012-01"]["months_loaded"] == 56  # 2007-06 to 2012-01
    assert story.summaries["2012-02"]["months_loaded"] == 57
    with psycopg.connect(story.conninfo) as conn:
        loaded = conn.execute(
            "SELECT count(DISTINCT period) FROM clean.listings WHERE period > '2012-01-01'"
        ).fetchone()
    assert loaded == (3,), "02, 03 and 04 each loaded, none skipped"


# T17.5
def test_a_failed_advance_leaves_the_clock_and_the_next_one_repeats_the_month(
    story: Story,
) -> None:
    assert story.failed.is_failed()
    assert story.clocks[3] == _month("2012-02"), "the clock did not move"
    assert story.clocks[4] == _month("2012-03"), "the same month again, with the fix"
    assert story.clocks[5] == _month("2012-04")
    with psycopg.connect(story.conninfo) as conn:
        grades = conn.execute(
            "SELECT count(*) FROM clean.listings WHERE period = %s AND grade = 'Z'",
            (BAD_MONTH,),
        ).fetchone()
    assert grades == (0,)


# T17.6
def test_only_the_cadence_months_retrain(story: Story) -> None:
    expected = {"2012-01": True, "2012-02": False, "2012-03": False, "2012-04": True}
    for period, retrained in expected.items():
        summary = story.summaries[period]
        assert summary["retrained"] is retrained, period
        tasks = asyncio.run(_task_runs(summary["flow_run"]))
        names = ["load", "monitor", "business", "thresholds"]  # every month (D-311, D-312)
        if period not in ("2012-01", "2012-04"):
            names.append("trigger")  # out of the cadence the trigger is asked (D-165)
        if retrained:
            names += ["version", "train-pd", "level", "train-lgd", "buy-rule", "reference"]
            # The API is told only when a champion changed (D-111).
            if summary["pd"].changed or summary["lgd"].changed or summary["buy_rule_moved"]:
                names.append("reload")
        assert sorted(tasks) == sorted(names), period
        assert all(t.state.is_completed() for runs in tasks.values() for t in runs)
    assert story.summaries["2012-04"]["training_set"] != story.summaries["2012-01"]["training_set"]


# T27.2
def test_monitor_runs_every_month_after_load_and_before_training(story: Story) -> None:
    for period in ("2012-01", "2012-04"):
        tasks = asyncio.run(_task_runs(story.summaries[period]["flow_run"]))
        order = [
            name
            for name, _ in sorted(
                ((n, r[0].start_time) for n, r in tasks.items()), key=lambda item: item[1]
            )
        ]
        # The business value of the month comes right after the monitoring (D-311).
        assert order[:4] == ["load", "monitor", "business", "version"], (period, order)
    # T0 has no predictions yet (the investor starts the month after): noted, not failed.
    first = story.summaries["2012-01"]["monitoring"]
    assert first["drift"] == 0
    assert first["notes"] == ["no predictions for the loans listed in 2012-01: no drift"]


# T27.5
def test_every_month_with_predictions_keeps_its_drift(story: Story) -> None:
    with psycopg.connect(story.conninfo) as conn:
        found: dict[date, int] = dict(
            conn.execute(
                "SELECT period, count(*) FROM monitoring.drift GROUP BY period ORDER BY period"
            ).fetchall()
        )
        pairs = conn.execute(
            "SELECT listed, count(DISTINCT (pd_version, lgd_version)) FROM serving.predictions"
            " GROUP BY listed"
        ).fetchall()
    per_month = len(monitoring.SUBJECTS)  # 30 features and 3 predictions
    for listed, n_pairs in pairs:
        if listed <= date(2012, 4, 1):
            assert found[listed] == per_month * n_pairs, listed
    assert date(2012, 1, 1) not in found
    assert set(found) >= {date(2012, m, 1) for m in (2, 3, 4)}


# T24.1
def test_each_pair_of_champions_has_the_reference_of_the_12_months_before_its_cutoff(
    story: Story,
) -> None:
    with psycopg.connect(story.conninfo) as conn:
        references = conn.execute(
            "SELECT pd_version, lgd_version, min(cutoff), max(cutoff), min(first_month),"
            " max(last_month), count(*) FROM monitoring.reference"
            " GROUP BY pd_version, lgd_version"
        ).fetchall()
        used = set(conn.execute("SELECT DISTINCT pd_version, lgd_version FROM serving.predictions"))
        found = {(r[0], r[1]): r[2:] for r in references}
        current = monitoring.current_pair(story.prefix)
        assert current is not None
        # The pair in service and every pair that answered have one; none is deleted.
        assert used | {current} <= set(found)
        for pair, (low, high, first, last, rows) in found.items():
            at = monitoring.pair_cutoff(conn, pair, story.prefix)
            assert low == high == at, pair
            assert (first, last) == (monitoring.add_months(at, -12), monitoring.add_months(at, -1))
            assert rows == len(monitoring.SUBJECTS)
    # The first champions were trained at T0 (2012-01): their reference is 2011.
    first_pair = sorted(found, key=lambda p: found[p][0])[0]
    assert found[first_pair][:2] == (date(2012, 1, 1), date(2012, 1, 1))
    assert found[first_pair][2:4] == (date(2011, 1, 1), date(2011, 12, 1))


# T24.2
def test_the_reference_scores_a_loan_exactly_as_the_api_did(story: Story) -> None:
    month = date(2012, 2, 1)
    with psycopg.connect(story.conninfo) as conn:
        answered = conn.execute(
            "SELECT loan_id, pd_version, lgd_version, pd, lgd, el_rate"
            " FROM serving.predictions WHERE listed = %s AND covered ORDER BY loan_id",
            (month,),
        ).fetchall()
        assert answered
        pair = (answered[0][1], answered[0][2])
        frame = monitoring.scored_reference(
            conn, monitoring._champions(pair, story.prefix), [month]
        )
    ours = {
        r["loan_id"]: (r["pd"], r["lgd"], r["el_rate"])
        for r in frame.filter(pl.col("pd").is_not_null()).iter_rows(named=True)
    }
    assert ours == {loan: (pd_, lgd, el) for loan, _, _, pd_, lgd, el in answered}


# T24.3
def test_building_a_reference_writes_nothing_to_the_predictions(story: Story) -> None:
    client = MlflowClient()
    pd_versions = [v.version for v in client.search_model_versions(f"name='{story.prefix}pd'")]
    lgd_versions = [v.version for v in client.search_model_versions(f"name='{story.prefix}lgd'")]
    with psycopg.connect(story.conninfo, autocommit=True) as conn:
        pair = next(
            (p, q)
            for p in pd_versions
            for q in lgd_versions
            if not monitoring.has_reference(conn, (p, q))
        )
        tables = ("serving.predictions", "serving.requests", "serving.purchases")
        before = [conn.execute(f"SELECT count(*) FROM {t}").fetchone() for t in tables]  # noqa: S608
        assert monitoring.ensure_reference(conn, pair, story.prefix)
        assert not monitoring.ensure_reference(conn, pair, story.prefix), "built once"
        after = [conn.execute(f"SELECT count(*) FROM {t}").fetchone() for t in tables]  # noqa: S608
        assert monitoring.has_reference(conn, pair)
    assert after == before


def _recorded_runs(story: Story) -> list[dict[str, Any]]:
    with psycopg.connect(story.conninfo, row_factory=dict_row) as conn:
        return conn.execute("SELECT * FROM ops.task_runs ORDER BY task_run_id").fetchall()


# T31.1
def test_every_task_of_a_month_leaves_its_run(story: Story) -> None:
    runs = _recorded_runs(story)
    for period, summary in story.summaries.items():
        month = _month(period)
        done = {r["task"] for r in runs if r["period"] == month and r["state"] == "completed"}
        # Every month: the clock's own tasks (D-232) and the system's (D-311, D-312).
        expected = {"publish", "invest", "load", "monitor", "business", "thresholds"}
        if summary["triggered"] is not None:
            expected.add("trigger")  # out of the cadence (D-165)
        if summary["retrained"]:
            expected |= {"version", "train-pd", "level", "train-lgd", "buy-rule", "reference"}
            if summary["api_reloaded"] is not None:
                expected.add("reload")
        assert done == expected, period
    # The investor with the API out of reach (2012-04): every attempt left its failed row.
    down = [r for r in runs if r["task"] == "invest" and r["state"] == "failed"]
    assert len(down) == 1 + replayer.RETRIES
    assert {r["period"] for r in down} == {date(2012, 4, 1)}
    assert all("Connection refused" in r["error"] for r in down)
    for run in runs:
        assert run["flow"] == ("advance" if run["task"] in {"publish", "invest"} else "monthly")
        assert run["seconds"] >= 0
        assert run["attempt"] >= 1
        assert run["flow_run"]
        assert run["started"] is not None
        assert (run["state"] == "failed") == (run["error"] is not None)
        # Written when it started and closed when it ended: none is left running, and each
        # beat at least once, at its end (D-230).
        assert run["state"] in {"completed", "failed"}, (run["period"], run["task"])
        assert run["seen"] is not None
        assert run["seen"] >= run["started"]


# T31.2
def test_a_failed_task_leaves_its_failed_run_and_the_month_again_adds_rows(
    story: Story,
) -> None:
    loads = [r for r in _recorded_runs(story) if r["period"] == BAD_MONTH and r["task"] == "load"]
    failed = [r for r in loads if r["state"] == "failed"]
    completed = [r for r in loads if r["state"] == "completed"]
    assert len(failed) == 1, "a failed validation is not retried (D-102)"
    assert "ValidationFailed" in failed[0]["error"]
    assert len(completed) == 1
    assert failed[0]["task_run_id"] < completed[0]["task_run_id"]
    assert failed[0]["started"] < completed[0]["started"]
    assert failed[0]["flow_run"] != completed[0]["flow_run"], "two runs of the month"


# T17.7
def test_every_event_is_in_the_alerts_table_once(story: Story) -> None:
    found = _alerts(story)
    failed = [a for a in found if a["kind"] == "flow_failed"]
    # One alert per failure: the month that failed inside its advance alerted once, from
    # the monthly flow, and the investor that failed alerted once, from the advance (D-232).
    assert len(failed) == 2
    monthly, advance = failed
    assert monthly["severity"] == advance["severity"] == "error"
    assert monthly["flow"] == flows.FLOW
    assert monthly["period"] == BAD_MONTH
    assert monthly["task"] == "load"
    assert "ValidationFailed" in monthly["message"]
    assert advance["flow"] == "advance"
    assert advance["period"] == date(2012, 4, 1)
    assert advance["task"] == "invest"
    assert "Connection refused" in advance["message"]

    # Every verdict on a challenger is there, as MLflow recorded it.
    client = MlflowClient()
    verdicts = 0
    for target in ("pd", "lgd"):
        name = f"{story.prefix}{target}"
        for version in client.search_model_versions(f"name='{name}'"):
            if version.tags.get(registry.ROLE) != "challenger":
                continue
            verdicts += 1
            tags = client.get_run(str(version.run_id)).data.tags
            rejected = [
                a for a in found
                if a["kind"] == "rejected" and a["model"] == name
                and a["version"] == version.version
            ]  # fmt: skip
            if tags[registry.DECISION] == "rejected":
                assert len(rejected) == 1
                assert rejected[0]["details"]["reasons"] == tags["promotion.reasons"].split(", ")
            else:
                assert rejected == []
        promoted = [a for a in found if a["kind"] == "promoted" and a["model"] == name]
        assert promoted, f"{name} got its first champion"
        assert promoted[0]["previous"] is None
        assert promoted[-1]["version"] == registry.champion(name)
    assert verdicts == 4  # two targets, two retraining months
    assert any(a["kind"] == "rejected" for a in found)

    # The same month again records no verdict twice.
    summary = flows.monthly("2012-04", story.paths, story.prefix, TRIALS)
    assert summary["pd"].reused
    assert summary["lgd"].reused
    assert _alerts(story) == found

    # A rollback, on a toy model with two champions in turn.
    name = f"{story.prefix}toy"
    mlflow.set_experiment(name)
    with mlflow.start_run() as run:
        mlflow.log_dict({"toy": True}, "toy/model.json")
    first, second = (
        registry.register(name, run.info.run_id, f"{run.info.artifact_uri}/toy") for _ in range(2)
    )
    MlflowClient().set_registered_model_alias(name, registry.CHAMPION, first)
    registry._move(name, second, first, "promoted")

    registry.rollback(name, notify=lambda c, p: alerts.record(alerts.rolled_back(name, c, p)))

    rolled = [a for a in _alerts(story) if a["kind"] == "rolled_back"]
    assert len(rolled) == 1
    assert (rolled[0]["model"], rolled[0]["previous"], rolled[0]["version"]) == (
        name, second, first,
    )  # fmt: skip
    assert rolled[0]["severity"] == "warning"


# T17.10
def test_a_second_advance_while_one_runs_does_nothing(story: Story) -> None:
    """D-227: a click on advance while another advance (or a replay) runs fails at once
    and changes nothing: two advances at once would live the same month twice."""
    landing = Path(story.paths.landing)
    files = sorted(landing.rglob("*"))
    last = clock.now()
    with psycopg.connect(story.conninfo, autocommit=True) as other:
        # Another advance is running: it holds the lock of the clock.
        assert other.execute("SELECT pg_try_advisory_lock(%s)", (clock.LOCK,)).fetchone() == (True,)
        invested = _count(story, "SELECT count(*) FROM sim.invested")
        alerted = _count(story, "SELECT count(*) FROM ops.alerts WHERE kind = 'flow_failed'")
        state = _advance(story, return_state=True)
        assert state.is_failed()
        assert "another advance is running" in (state.message or "")
        # A refusal is the right answer to a click, not a failure: no alert (D-232).
        assert (
            _count(story, "SELECT count(*) FROM ops.alerts WHERE kind = 'flow_failed'") == alerted
        )
        assert clock.now() == last
        assert sorted(landing.rglob("*")) == files, "nothing was published"
        assert _count(story, "SELECT count(*) FROM sim.invested") == invested
    # Once the other one is over, the lock is free again: a process that ends frees it.
    with psycopg.connect(story.conninfo, autocommit=True) as conn:
        assert conn.execute("SELECT pg_try_advisory_lock(%s)", (clock.LOCK,)).fetchone() == (True,)
        conn.execute("SELECT pg_advisory_unlock(%s)", (clock.LOCK,))


# T17.8
def test_the_clock_is_deployed_paused_and_replay_loops_months(story: Story) -> None:
    async def deployments() -> dict[str, Any]:
        async with get_client() as client:
            return {
                name: await client.read_deployment_by_name(f"{name}/{name}")
                for name in ("advance", "replay")
            }

    found = asyncio.run(deployments())
    advance = found["advance"]
    assert advance.paused
    assert [s.schedule.interval.total_seconds() for s in advance.schedules] == [
        clock.INTERVAL_SECONDS
    ]
    assert found["replay"].schedules == []
    # The clock's health check reads only its ready file, which names the two (D-222).
    assert ready("clock") == ["advance/advance", "replay/replay"]

    months = clock.replay(f"{UNTIL:%Y-%m}", story.good, story.paths, START, story.prefix, TRIALS)

    assert months == ["2012-05", "2012-06"]
    assert clock.now() == UNTIL


# ---------------------------------------------------------------- the investor (T21)


def _count(story: Story, query: str, *args: Any) -> int:
    with psycopg.connect(story.conninfo) as conn:
        row = conn.execute(query, args).fetchone()
    assert row is not None
    return int(row[0])


# T21.2
def test_the_investor_sends_every_listing_after_t0_once(story: Story) -> None:
    # Nothing up to T0, the month the first models are trained (D-127).
    assert story.summaries["2012-01"]["investor"] == {"period": "2012-01", "invested": False}
    assert (
        _count(story, "SELECT count(*) FROM serving.predictions WHERE listed <= %s", _month(START))
        == 0
    )
    with psycopg.connect(story.conninfo) as conn:
        months = [m for (m,) in conn.execute("SELECT month FROM sim.invested ORDER BY month")]
        batches = [
            n for (n,) in conn.execute(
                "SELECT loans + rejected FROM serving.requests"
                " WHERE endpoint = '/predict/batch' AND status = 200"
            )
        ]  # fmt: skip
    assert months[: len(INVESTED)] == INVESTED
    # In batches, never more than the limit, several a month.
    assert max(batches) <= SMALL_BATCH
    assert len(batches) > len(INVESTED)
    # Every listing of each month once: one prediction per loan (D-114, D-129).
    for month in INVESTED:
        listed = read_delivery(delivery_path(Path(story.paths.landing), month, LISTINGS), LISTINGS)
        assert (
            _count(story, "SELECT count(*) FROM serving.predictions WHERE listed = %s", month)
            == listed.height
        ), month
        assert (
            _count(
                story,
                "SELECT count(DISTINCT loan_id) FROM serving.predictions WHERE listed = %s",
                month,
            )
            == listed.height
        ), month


# T21.3
def test_a_month_is_scored_by_the_champions_of_the_month_before(story: Story) -> None:
    found = _alerts(story)

    def champion_before(target: str, month: date) -> str:
        name = f"{story.prefix}{target}"
        promoted = [
            a for a in found
            if a["kind"] == "promoted" and a["model"] == name and a["period"] < month
        ]  # fmt: skip
        return str(promoted[-1]["version"])

    # April retrains: its loans are scored before, by the champions of March (D-123).
    for month in (date(2012, 4, 1), date(2012, 5, 1)):
        with psycopg.connect(story.conninfo) as conn:
            pairs = conn.execute(
                "SELECT DISTINCT pd_version, lgd_version FROM serving.predictions"
                " WHERE listed = %s",
                (month,),
            ).fetchall()
        assert pairs == [(champion_before("pd", month), champion_before("lgd", month))], month


# T21.5
def test_what_was_bought_is_what_the_rule_gives_on_the_predictions(story: Story) -> None:
    print("\nT21.5:")
    for month in INVESTED:
        counts = check_month(story.conninfo, story.paths.landing, month)
        print(f"  {month:%Y-%m}: {counts}")
    assert _count(story, "SELECT count(*) FROM serving.purchases") == _count(
        story, "SELECT count(DISTINCT loan_id) FROM serving.purchases"
    ), "no loan bought twice"
    assert _count(story, "SELECT count(*) FROM serving.purchases") > 0


def _write_delivery(landing: Path, month: date, frame: Any) -> None:
    path = delivery_path(landing, month, LISTINGS)
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(LISTING_COLUMNS)
        for row in frame.iter_rows():
            writer.writerow(["" if v is None else v for v in row])


# T21.4
def test_the_investor_retries_a_missing_api_and_never_buys_twice(
    story: Story, tmp_path: Path
) -> None:
    # The API out of reach: four attempts, then the advance fails and the clock stays.
    assert story.down.is_failed()
    assert story.down_clock == date(2012, 3, 1)
    tasks = asyncio.run(_task_runs(story.down.state_details.flow_run_id))
    assert tasks["invest"][0].run_count == 1 + replayer.RETRIES
    assert story.clocks[-1] == date(2012, 4, 1), "the next advance did the month"
    # March again after the system's flow failed: the investor had already acted.
    assert story.summaries["2012-03"]["investor"].get("earlier") is True

    # An investor that stopped after buying, before recording its month: sending the
    # month again stores no prediction and no purchase twice.
    april = date(2012, 4, 1)
    before = (
        _count(story, "SELECT count(*) FROM serving.predictions"),
        _count(story, "SELECT count(*) FROM serving.purchases"),
    )
    with psycopg.connect(story.conninfo) as conn:
        conn.execute("DELETE FROM sim.invested WHERE month = %s", (april,))
    again = replayer.invest("2012-04", story.paths.landing, START)
    assert again["bought"] == story.summaries["2012-04"]["investor"]["bought"]
    assert (
        _count(story, "SELECT count(*) FROM serving.predictions"),
        _count(story, "SELECT count(*) FROM serving.purchases"),
    ) == before

    # A listing the API refuses: not bought, counted, and the month completes.
    landing = tmp_path / "landing"
    source = Path(story.paths.landing)
    for month, copy in (
        (date(2013, 1, 1), date(2012, 6, 1)),
        (date(2012, 12, 1), date(2012, 5, 1)),
    ):
        frame = read_delivery(delivery_path(source, copy, LISTINGS), LISTINGS)
        frame = frame.with_columns(
            id=(frame["id"].cast(int) + 90_000_000).cast(str),
            issue_d=frame["issue_d"].str.replace(r".*", month_text(month)),
        )
        if month == date(2013, 1, 1):
            frame = frame.with_columns(int_rate=frame["int_rate"].scatter(0, "not a rate"))
            refused = int(frame["id"][0])
        _write_delivery(landing, month, frame)
    summary = replayer.invest("2013-01", str(landing), START)
    assert summary["invested"] is True
    assert summary["refused"] == 1
    assert summary["scored"] == summary["listings"] - 1
    assert (
        _count(story, "SELECT count(*) FROM serving.predictions WHERE loan_id = %s", refused) == 0
    )
    assert _count(story, "SELECT count(*) FROM serving.purchases WHERE loan_id = %s", refused) == 0
    assert _count(story, "SELECT refused FROM sim.invested WHERE month = %s", date(2013, 1, 1)) == 1


# T27.4
def test_a_failed_monitor_fails_the_month_and_the_clock_stays(
    story: Story, monkeypatch: pytest.MonkeyPatch
) -> None:
    last = clock.now()
    assert last is not None
    back = monitoring.add_months(last, -1)
    with psycopg.connect(story.conninfo, autocommit=True) as conn:
        conn.execute("UPDATE sim.clock SET month = %s", (back,))

    def broken(*_args: Any, **_kwargs: Any) -> Any:
        raise RuntimeError("monitor broken on purpose")

    monkeypatch.setattr(monitoring, "monitor", broken)
    state = _advance(story, return_state=True)
    assert state.is_failed()
    assert clock.now() == back, "the clock did not move"
    failed = [a for a in _alerts(story) if a["kind"] == "flow_failed" and a["period"] == last]
    assert len(failed) == 1
    assert failed[0]["task"] == "monitor"
    assert "monitor broken on purpose" in failed[0]["message"]

    monkeypatch.undo()
    _advance(story)
    assert clock.now() == last


# ---------------------------------------------------------------- the study of the thresholds

#: The dates of the study on the story's history: T0 is the first retraining month, the
#: pseudo cutoffs start once the 12 months of their reference are after the PD's training
#: data (listings up to 2008-08), and the exam is over at the last month of the source.
STUDY = calibrate.Calendar(
    t0=date(2012, 1, 1),
    first_cutoff=date(2011, 1, 1),
    first_level_cutoff=date(2011, 3, 1),
    exam_last=UNTIL,
)


@pytest.fixture(scope="module")
def studied(story: Story) -> tuple[dict[str, Any], dict[str, list[date]]]:
    """The study on the story's history, with every month it asked the database for."""
    with psycopg.connect(story.conninfo, autocommit=True) as conn:
        return spied_study(conn, story.prefix, STUDY)


# T33.5
def test_the_study_runs_whole_on_the_story_and_reads_nothing_after_t0(
    story: Story, studied: tuple[dict[str, Any], dict[str, list[date]]]
) -> None:
    result, asked = studied
    last = STUDY.last_known
    assert last == date(2011, 12, 1)
    assert set(asked) == set(ASKED)
    for what, months in asked.items():
        assert months, f"the study asked for no {what}"
        assert max(months) <= last, what
    assert max(months_found(result)) <= last
    assert result["last_known"] == "2011-12"
    for part in ("drift", "early_warning", "level"):
        assert result[part], f"{part} has rows"
    assert result["performance"]["cohorts"], "performance has rows"

    # On about 15 loans a month chance alone moves the PSI far above every value of the
    # grid, and the rules refuse to choose a threshold instead of guessing one. That they
    # choose values of their grids on the real study is T33.3.
    with pytest.raises(ValueError, match="above every value of the grid"):
        calibrate.propose(calibrate.summary(result))

    with psycopg.connect(story.conninfo, autocommit=True) as conn:
        again = calibrate.study(conn, calibrate.t0_pair(conn), story.prefix, STUDY)
    assert calibrate.summary(again) == calibrate.summary(result), "two runs, the same summary"


def _outside(document: str) -> str:
    """The document without the generated tables."""
    markers = [(calibrate.BEGIN, calibrate.END), (calibrate.EXAM_BEGIN, calibrate.EXAM_END)]
    for begin, end in markers:
        head, rest = document.split(begin)
        document = head + begin + end + rest.split(end)[1]
    return document


# T33.6
def test_the_command_line_writes_the_summary_the_exam_and_only_the_tables(
    story: Story,
    studied: tuple[dict[str, Any], dict[str, list[date]]],
    tmp_path: Path,
) -> None:
    root = tmp_path / "repository"
    original = (Path(__file__).resolve().parents[2] / calibrate.DOCUMENT).read_text()
    (root / calibrate.DOCUMENT).parent.mkdir(parents=True)
    (root / calibrate.DOCUMENT).write_text(original)

    # It writes everything, then says the rules refuse on this history (T33.5).
    with pytest.raises(ValueError, match="above every value of the grid"):
        calibrate.main(["--prefix", story.prefix, "--root", str(root)], STUDY)

    found = json.loads((root / calibrate.SUMMARY).read_text())
    assert found == calibrate.summary(studied[0])
    document = (root / calibrate.DOCUMENT).read_text()
    assert calibrate.published(document) == calibrate.tables(found)
    assert _outside(document) == _outside(original), "the rest of the document is untouched"

    alerts = json.loads((root / calibrate.EXAM).read_text())["alerts"]
    assert calibrate.published(
        document, calibrate.EXAM_BEGIN, calibrate.EXAM_END
    ) == calibrate.exam_table(alerts)
    raised = [a for a in _alerts(story) if a["kind"] in calibrate.THRESHOLD_KINDS]
    assert raised, "the story raises alerts of the thresholds (prediction drift)"
    listed = sorted((a["month"], a["kind"]) for a in alerts for _ in range(a["alerts"]))
    month = [a["period"] or a["at"].date().replace(day=1) for a in raised]
    assert listed == sorted((f"{m:%Y-%m}", a["kind"]) for m, a in zip(month, raised, strict=True))
    totals = ", ".join(
        f"{k} {sum(a['kind'] == k for a in raised)}" for k in calibrate.THRESHOLD_KINDS
    )
    assert f"Totals: {totals}." in document


# ---------------------------------------------------------------- F7b (D-311 to D-314)


def _invested(story: Story) -> list[date]:
    """The months the story itself invested (other tests of the module replay more)."""
    lived = {_month(p) for p in story.summaries}
    with psycopg.connect(story.conninfo) as conn:
        rows = conn.execute("SELECT month FROM sim.invested ORDER BY month").fetchall()
    return [r[0] for r in rows if r[0] in lived]


def _served(conn: psycopg.Connection[Any], month: date) -> tuple[str, str, str]:
    """The pair and rule that answered the covered loans of ``month``: only one."""
    pairs = conn.execute(
        "SELECT DISTINCT pd_version, lgd_version, rule_version FROM serving.predictions"
        " WHERE listed = %s AND covered",
        (month,),
    ).fetchall()
    assert len(pairs) == 1, (month, pairs)
    pd_v, lgd_v, rule_v = pairs[0]
    return str(pd_v), str(lgd_v), str(rule_v)


def _champions_of(story: Story, versions: tuple[str, str, str]) -> Any:
    pd_v, lgd_v, rule_v = versions
    return Champions(
        registry.load(f"{story.prefix}pd", pd_v), registry.load(f"{story.prefix}lgd", lgd_v),
        pd_v, lgd_v, buy_rule.load(f"{story.prefix}{buy_rule.NAME}", rule_v), rule_v,
    )  # fmt: skip


def _cuts(
    conn: psycopg.Connection[Any], month: date, versions: tuple[str, ...]
) -> dict[str, tuple[Any, ...]]:
    rows = conn.execute(
        "SELECT investor, threshold, k, eligible FROM serving.thresholds WHERE month = %s"
        " AND pd_version = %s AND lgd_version = %s AND rule_version = %s",
        (month, *versions),
    ).fetchall()
    return {r[0]: r[1:] for r in rows}


# T64.6
def test_every_month_after_t0_is_held_against_the_threshold_of_the_month_before(
    story: Story,
) -> None:
    months = _invested(story)
    assert months[0] == date(2012, 2, 1), "the first month after T0 has its threshold"
    with psycopg.connect(story.conninfo) as conn:
        for month in months:
            versions = _served(conn, month)
            cuts = _cuts(conn, month, versions)
            assert set(cuts) == {"model", "grade", "random"}, month
            # What the flow of the month before stored is what its listings give.
            champions = _champions_of(story, versions)
            before = business.previous(month)
            scored, listed = thresholds.month_scores(conn, before, champions)
            for row in thresholds.rows(month, scored, listed, champions):
                assert cuts[row.investor] == (row.threshold, row.k, row.eligible), month
            assert cuts["model"][1] == replayer.k_of(month, listed), month
            # Every covered answer of the month carries that threshold.
            minimums = conn.execute(
                "SELECT DISTINCT minimum FROM serving.predictions WHERE listed = %s AND covered",
                (month,),
            ).fetchall()
            assert minimums == [(cuts["model"][0],)], month


# T64.2
def test_a_new_pair_gets_thresholds_of_its_own_and_the_old_ones_stay(story: Story) -> None:
    last = _invested(story)[-1]
    query = "SELECT * FROM serving.thresholds ORDER BY 1, 2, 3, 4, 5"
    pd_name, rule_name = f"{story.prefix}pd", f"{story.prefix}{buy_rule.NAME}"
    with psycopg.connect(story.conninfo, autocommit=True) as conn:
        # The champions now (other tests of the module may have retrained), then the same
        # month again with the same champions: nothing new, nothing changed.
        thresholds.ensure(conn, last, story.prefix)
        before = conn.execute(query).fetchall()
        thresholds.ensure(conn, last, story.prefix)
        assert conn.execute(query).fetchall() == before
        pd_now, rule_now = registry.champion(pd_name), registry.champion(rule_name)
        assert pd_now is not None
        assert rule_now is not None
        source = MlflowClient().get_model_version(pd_name, pd_now)
        new_pd = registry.register(pd_name, str(source.run_id), str(source.source))
        MlflowClient().set_registered_model_alias(pd_name, registry.CHAMPION, new_pd)
        try:
            old = buy_rule.load(rule_name, rule_now)
            new_rule = buy_rule.register(
                replace(old, pd_version=new_pd), prefix=story.prefix, commit="e" * 40, seed=0
            )
            MlflowClient().set_registered_model_alias(rule_name, registry.CHAMPION, new_rule)
            made = thresholds.ensure(conn, last, story.prefix)
            assert {(r.pd_version, r.rule_version) for r in made} == {(new_pd, new_rule)}
            rows = conn.execute(query).fetchall()
            assert [r for r in rows if r[2] != new_pd] == before
            assert len(rows) == len(before) + 3
        finally:
            MlflowClient().set_registered_model_alias(pd_name, registry.CHAMPION, pd_now)
            MlflowClient().set_registered_model_alias(rule_name, registry.CHAMPION, rule_now)


# T65.2
def test_each_month_records_k_and_the_notes_of_every_investor(story: Story) -> None:
    with psycopg.connect(story.conninfo, autocommit=True) as conn:
        for month in _invested(story)[:-1]:  # the last month waits for its own flow
            rows = {
                r[0]: r[1:]
                for r in conn.execute(
                    "SELECT investor, k, notes, invested, shortfall, matured"
                    " FROM monitoring.business WHERE cohort = %s",
                    (month,),
                )
            }
            assert set(rows) == {"model", "grade", "random"}, month
            k = rows["model"][0]
            bought = conn.execute(
                "SELECT count(*) FROM serving.purchases WHERE order_id LIKE %s",
                (f"{month:%Y-%m}-%",),
            ).fetchone()
            assert bought is not None
            assert rows["model"][1] == bought[0], month
            cuts = _cuts(conn, month, _served(conn, month))
            scores = pl.DataFrame(
                conn.execute(
                    "SELECT loan_id, grade, random FROM monitoring.business_scores"
                    " WHERE month = %s",
                    (month,),
                ).fetchall(),
                schema=["id", "grade", "random"],
                orient="row",
            )
            for investor in ("grade", "random"):
                frame = scores.select("id", pl.col(investor).alias("score"))
                expected = value.fill(frame, cuts[investor][0], k).height
                assert rows[investor][1] == expected, (month, investor)
            for investor, (k_, notes, invested, shortfall, matured) in rows.items():
                assert k_ == k
                assert invested == 25 * notes
                assert shortfall == pytest.approx((k - notes) / k if k else 0.0), investor
                assert matured is False
        before = conn.execute("SELECT * FROM monitoring.business ORDER BY 1, 2").fetchall()
        ladder.record(conn, _invested(story)[-2], story.prefix)
        assert conn.execute("SELECT * FROM monitoring.business ORDER BY 1, 2").fetchall() == before


# T65.3
# T65.4
def test_a_matured_cohort_gets_the_returns_of_the_four_with_what_was_known_then(
    story: Story,
) -> None:
    cohort = _invested(story)[0]
    with psycopg.connect(story.conninfo, autocommit=True) as conn:
        found = conn.execute("SELECT max(period) FROM clean.outcomes").fetchone()
        assert found is not None
        known = found[0]
        early = business.previous(known)
        # Only outcomes delivered by the date asked (T65.4).
        late = {
            r[0] for r in conn.execute("SELECT id FROM clean.outcomes WHERE period > %s", (early,))
        }
        loans = ladder._loans(conn, cohort, early)
        assert not loans.filter(pl.col("id").is_in(list(late)) & pl.col("resolved")).height
        # Not yet matured at the date of the story: nothing measured.
        assert ladder.mature(conn, known) == []
        at = monitoring.add_months(cohort, 36 + 5)
        assert ladder.mature(conn, at) == [cohort]
        rows = {
            r[0]: r[1:]
            for r in conn.execute(
                "SELECT investor, matured, annual_return, notes, k FROM monitoring.business"
                " WHERE cohort = %s",
                (cohort,),
            )
        }
        assert set(rows) == {"random", "grade", "model", "oracle"}
        assert all(matured and annual is not None for matured, annual, *_ in rows.values())
        assert all(annual >= -1 for _, annual, *_ in rows.values())
        # The oracle buys K of the loans whose outcome is known, or all of them if fewer.
        resolved = ladder._loans(conn, cohort, at).filter(pl.col("resolved")).height
        assert rows["oracle"][2] == min(rows["oracle"][3], resolved)
        assert ladder.mature(conn, at) == [], "a matured cohort is measured once"


def _measured_months(story: Story) -> list[date]:
    lived = set(_invested(story))
    with psycopg.connect(story.conninfo) as conn:
        rows = conn.execute("SELECT DISTINCT month FROM monitoring.business_scores ORDER BY 1")
        return [r[0] for r in rows if r[0] in lived]


def _prepared(story: Story) -> Any:
    world = story.good
    return load_prepared(world.source, world.cache, world.source_sha256).loans


def _lists(story: Story, months: list[date], out: Path) -> Path:
    """The files of the months whose pair changed, taken as on the rehearsal (D-318)."""
    with psycopg.connect(story.conninfo) as conn:
        pair_change.take(conn, months, story.prefix, out, value.AIM)
    return out


# T66.1
def test_a_failed_shortfall_check_stops_before_any_return(
    story: Story, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(value, "MAX_SHORTFALL", -1.0)  # every month fails the check

    def never(*_: Any) -> Any:
        raise AssertionError("an outcome was read after a failed check")

    monkeypatch.setattr(business_value, "final_outcomes", never)
    months = _measured_months(story)
    lists = _lists(story, months, tmp_path / "lists")
    with psycopg.connect(story.conninfo) as conn:
        result = business_value.measure(
            conn, _prepared(story), resamples=20, window=months, lists=lists
        )
    assert result["status"] == "shortfall_failed"
    assert result["shortfall"]["passed"] is False
    assert set(result["shortfall"]["mean"]) == {"model", "grade", "random"}
    assert not {"headline", "investors", "verdict"} & set(result)


# T66.2
# T66.6
def test_the_measurement_on_a_made_up_system_is_what_the_value_functions_give(
    story: Story, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(value, "MAX_SHORTFALL", 1.0)  # tiny made-up months: K of 1 or 2
    monkeypatch.setattr(value, "MAX_INVESTED_GAP", float("inf"))
    months = _measured_months(story)
    prepared = _prepared(story)
    lists = _lists(story, months, tmp_path / "lists")
    with psycopg.connect(story.conninfo) as conn:
        result = business_value.measure(conn, prepared, resamples=20, window=months,
                                        lists=lists)  # fmt: skip
        loans = business_value.decisions(conn, months)
        _, k = business_value.cuts(conn, loans)
        bought = conn.execute(
            "SELECT p.loan_id FROM serving.purchases AS p"
            " JOIN serving.predictions AS s ON s.prediction_id = p.prediction_id"
            " WHERE p.client = 'replayer' AND s.listed = ANY(%s) AND s.covered",
            (months,),
        ).fetchall()
    # T66.3: a fixed schema.
    assert result["status"] == "measured"
    assert set(result) == {
        "schema", "aim", "window", "shortfall", "status", "verdict", "headline", "investors",
        "share_of_ceiling", "by_month", "k", "loans", "later", "resamples", "seed",
    }  # fmt: skip
    assert set(result["investors"]) == {"random", "grade", "model", "oracle"}
    assert result["verdict"] in {value.WINS, value.NO_EVIDENCE}
    # T66.2: the model investor is decided at 1.4 x K like the others (D-318); this system
    # was built at that aim, so it is exactly what the system bought. 36 month loans only.
    assert result["aim"] == {"measured": value.AIM, "photo": value.AIM}
    assert set(loans.filter(pl.col("bought"))["id"].to_list()) == {r[0] for r in bought}
    assert set(loans["term"].to_list()) <= {36}
    # T66.6: the model's annual return, by the value functions directly.
    outcomes = business_value.final_outcomes(prepared, loans["id"].to_list())
    known = loans.filter(pl.col("bought")).join(outcomes, on="id")
    notes = [
        value.note_flows(
            issue_d=r["issue_d"], int_rate=r["int_rate"], term=36, funded_amnt=r["funded_amnt"],
            total_pymnt=r["total_pymnt"], recoveries=r["recoveries"] or 0.0,
            collection_recovery_fee=r["collection_recovery_fee"] or 0.0,
            last_pymnt_d=r["last_pymnt_d"],
        )
        for r in known.iter_rows(named=True)
    ]  # fmt: skip
    per_month = dict(known.group_by("issue_d").len().iter_rows())
    idle = {value.month_index(m): 25.0 * (k[m] - per_month.get(m, 0)) for m in months}
    expected = value.annual_return(notes, idle)
    assert result["investors"]["model"]["annual_return"] == pytest.approx(expected, abs=1e-9)
    assert result["investors"]["model"]["notes"] == known.height
    # Written once, with no NaN.
    path = business_value.write(result, tmp_path / "result.json")
    assert json.loads(path.read_text())["headline"]["months"] == len(months)


# ---------------------------------------------------------------- the file of the demo


def _demo_file(story: Story, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
               size: int = 12) -> tuple[dict[str, Any], dict[str, Any]]:  # fmt: skip
    """The file of the demo of the story, with the result its measurement gives."""
    monkeypatch.setattr(value, "MAX_SHORTFALL", 1.0)  # tiny made-up months: K of 1 or 2
    monkeypatch.setattr(value, "MAX_INVESTED_GAP", float("inf"))
    months = _measured_months(story)
    prepared = _prepared(story)
    lists = _lists(story, months, tmp_path / "lists")
    api = demo_file.Api(os.environ["API_URL"])
    models = demo_file.Models(story.prefix)
    with psycopg.connect(story.conninfo) as conn:
        result = business_value.measure(conn, prepared, resamples=20, window=months,
                                        lists=lists)  # fmt: skip
        result = json.loads(json.dumps(business_value._clean(result)))  # as result.json holds it
        seen = demo_file.Seen(conn, models, Path(story.paths.training_sets))
        made = demo_file.export(
            conn, prepared, api, seen, models, result, {"version": "v", "commit": "c",
            "month": "2012-06"}, window=months, aim=value.AIM, lists=lists, size=size, floor=1,
        )  # fmt: skip
    return made, result


# T69.4
# T69.5
# T69.9
# T69.10
# T69.11
# T69.12
# T69.16
# T69.17
def test_the_demo_file_is_made_by_the_system_with_the_labels_of_the_measurement(
    story: Story, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    made, result = _demo_file(story, tmp_path, monkeypatch)
    loans = made["loans"]
    assert 0 < len(loans) <= 12
    assert made["sample"]["size"] == len(loans)
    # T69.10: the labels are the decisions of the measurement, investor by investor.
    months = _measured_months(story)
    with psycopg.connect(story.conninfo) as conn:
        found, _, _ = business_value.checks(conn, months, (), value.AIM,
                                            tmp_path / "lists")  # fmt: skip
    four = business_value.ladder(_prepared(story), found, months)
    for loan in loans:
        decision = loan["decision"]
        assert decision["model_buys"] == (loan["id"] in four.decided["model"])
        assert decision["grade_buys"] == (loan["id"] in four.decided["grade"])
        paid = decision["outcome"] == "paid"
        assert decision["label"] == demo_file.LABELS[(decision["model_buys"], paid)]
    assert made["result"]["investors"]["model"] == result["investors"]["model"]
    # ... and one digit off in result.json stops the export before any loan is asked.
    wrong = json.loads(json.dumps(result))
    wrong["investors"]["grade"]["annual_return"] += 1e-15
    with pytest.raises(demo_file.ExportError, match="grade investor"):
        demo_file.reproduced(four, wrong)
    # T69.9: the proportions of the whole holdout beside those of the sample.
    period = made["proportions"]["period"]
    assert made["sample"]["population"] == four.known.height
    assert sum(period["label"].values()) == pytest.approx(1.0)
    assert set(period["outcome"]) <= {"paid", "defaulted"}
    # The same inputs give the same bytes (here twice from the live API).
    again, _ = _demo_file(story, tmp_path / "again", monkeypatch)
    assert demo_file.encode(again) == demo_file.encode(made)
    # T69.12: each curve held its direction (the export checked them all), and it holds the
    # loan's own value, whose point is the stored answer.
    for loan in loans:
        for name in ("annual_inc", "fico", "inq_last_6mths", "dti"):
            curve = loan["what_if"][name]
            values = [p["value"] for p in curve]
            assert values == sorted(values)
            assert not demo_file.against_direction(
                values, [p["pd"] for p in curve], GUARANTEED[name]
            )
        own = loan["inputs"]["annual_inc"]
        (point,) = [p for p in loan["what_if"]["annual_inc"] if p["value"] == own]
        assert point["pd"] == loan["at_the_time"]["pd"]
    # T69.4: answered by the models of the loan's month, trained before it.
    with psycopg.connect(story.conninfo) as conn:
        for loan in loans:
            (versions,) = conn.execute(
                "SELECT pd_version, lgd_version FROM serving.predictions WHERE loan_id = %s"
                " ORDER BY prediction_id LIMIT 1",
                (loan["id"],),
            ).fetchall()
            assert (loan["at_the_time"]["versions"]["pd"],
                    loan["at_the_time"]["versions"]["lgd"]) == versions  # fmt: skip
        # A model whose cutoff is the loan's own month is refused.
        first = loans[0]
        late = conn.execute(
            "SELECT version FROM ops.training_sets WHERE cutoff >= %s ORDER BY cutoff LIMIT 1",
            (date.fromisoformat(first["listed"]),),
        ).fetchone()
        if late is not None:
            with pytest.raises(demo_file.ExportError, match="trained up to its own month"):
                demo_file.point_in_time(conn, demo_file.Models(story.prefix), [first],
                                        training_set=lambda *_: str(late[0]))  # fmt: skip
    # T69.5: the champion learnt from a loan only if its training set holds it.
    models = demo_file.Models(story.prefix)
    with psycopg.connect(story.conninfo) as conn:
        seen = demo_file.Seen(conn, models, Path(story.paths.training_sets))
        for loan in loans:
            versions = loan["champion"]["versions"]
            training = models.training_set("pd", versions["pd"])
            (cutoff,) = conn.execute(
                "SELECT cutoff FROM ops.training_sets WHERE version = %s", (training,)
            ).fetchall()[0]
            inside = loan["id"] in seen.ids(training)
            assert loan["champion"]["seen_in_training"]["pd"] is inside
            if date.fromisoformat(loan["listed"]) > cutoff:
                assert not inside, "a loan listed after the cutoff cannot be in the set"
        # A loan the champion did learn from is seen (the sample, listed after its cutoff,
        # never is).
        versions = loans[0]["champion"]["versions"]
        learnt = min(seen.ids(models.training_set("pd", versions["pd"])))
        assert seen(learnt, versions)["pd"] is True
    # T69.16: the system and the grade of each loan, as the measurement decided them: the
    # score it rounded, the bar of the month and a reason that agrees with the purchase.
    raw = {int(r["id"]): r for r in found.loans.iter_rows(named=True)}
    near = {int(r["id"]): r for r in business_value.rounded(found.loans).iter_rows(named=True)}
    reasons = set()
    for loan in loans:
        listed = date.fromisoformat(loan["listed"])
        for name, buys in (("model", "model_buys"), ("grade", "grade_buys")):
            rival = loan["rivals"][name]
            assert rival["expected_return"] == near[loan["id"]][name]
            assert rival["bar"] == found.cut[name][listed]
            assert (rival["reason"] == "bought") is loan["decision"][buys]
            if rival["reason"] == "below_bar":
                assert rival["expected_return"] < rival["bar"]
            if rival["reason"] == "budget_spent":
                assert rival["expected_return"] >= rival["bar"]
            reasons.add(rival["reason"])
        # The system's score is the expected return the API answers for the loan.
        assert abs(loan["at_the_time"]["expected_return"] - raw[loan["id"]]["model"]) <= (
            demo_file.TOLERANCE
        )
    assert "bought" in reasons
    assert len(reasons) > 1, "the story shows more than one reason"
    # Reasons that are not the purchases of the measurement stop the export.
    fewer = replace(four, decided={**four.decided, "model": four.decided["model"][1:]})
    with pytest.raises(demo_file.ExportError, match="not the purchases of the measurement"):
        demo_file.rivals(found, fewer)
    # T69.17: the grade's chance of default and loss come from the grade baseline of the
    # month's rule, on the listing as delivered, and give back the grade's stored score.
    letters: dict[tuple[str, str, int], set[float]] = {}
    with psycopg.connect(story.conninfo) as conn:
        for loan in loans:
            version = loan["at_the_time"]["versions"]["buy_rule"]
            rule = buy_rule.load(f"{story.prefix}{buy_rule.NAME}", version)
            expected = demo_file.graded(rule, demo_file.delivered(conn, loan["id"]))
            grade = loan["rivals"]["grade"]
            assert (grade["pd"], grade["lgd"]) == (expected["pd"], expected["lgd"])
            stored = raw[loan["id"]]["grade"]
            assert abs(expected["expected_return"] - stored) <= demo_file.TOLERANCE
            key = (version, loan["loan"]["grade"], loan["loan"]["term"])
            letters.setdefault(key, set()).add(grade["pd"])
        # Only the letter (and the term) moves the grade's chance of default.
        assert all(len(pds) == 1 for pds in letters.values())
        # A stored score off the API, or off the grade baseline, stops the export.
        first = loans[0]
        off = dict(raw[first["id"]])
        for name, match in (("model", "API's expected return"), ("grade", "grade baseline")):
            wrong = {**off, name: off[name] + 1e-6}
            with pytest.raises(demo_file.ExportError, match=match):
                demo_file.judged(conn, models, first, first["rivals"], wrong)
    # T69.11 on the story: the file read back from disk is the live API, bit for bit.
    path = demo_file.write(made, tmp_path / "loans.json")
    compared = demo_file.same_as_the_api(path, demo_file.Api(os.environ["API_URL"]))
    assert compared > len(loans)


# T71.2
def test_the_live_simulator_shows_what_the_models_of_the_loan_answer(
    story: Story, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    made, _ = _demo_file(story, tmp_path, monkeypatch, size=6)
    # The site of the image with the loans of this system, served by its API.
    site = tmp_path / "web"
    shutil.copytree(REPO_ROOT / "web", site)
    demo_file.write(made, site / "data" / "loans.json")
    loans = made["loans"]
    about = json.loads((site / "data" / "site.json").read_text()) | {"example": loans[0]["id"]}
    (site / "data" / "site.json").write_text(json.dumps(about))
    name = os.environ["POSTGRES_DB"]
    moves = {"annual_inc": 0.2, "fico": 0.1, "inq_last_6mths": 0.7, "dti": 0.8, "loan_amnt": 0.5}
    decisions = set()
    with (
        api_process(name, story.prefix, API_SITE_DIR=str(site)) as url,
        httpx.Client(base_url=url, trust_env=False, timeout=30) as http,
        sync_playwright() as playwright,
    ):
        browser = playwright.chromium.launch(
            executable_path=os.environ.get("CHROMIUM_EXECUTABLE") or None
        )
        page = browser.new_page()
        problems: list[str] = []
        page.on("pageerror", lambda error: problems.append(str(error)))
        asked: list[dict[str, Any]] = []

        def question(request: Request) -> None:
            if request.url.endswith("/demo/what-if"):
                asked.append(json.loads(request.post_data or "{}"))

        page.on("request", question)
        for loan in loans:
            page.goto(f"{url}/try.html?id={loan['id']}")
            page.wait_for_selector("[data-panel][data-state='answered']")
            assert _panel(page) == _as_shown(loan["at_the_time"], loan)
            # Several changes, one after another and kept together: any value, not only
            # those of the file.
            for variable, share in moves.items():
                slider = page.locator(f"input[data-var='{variable}']")
                slider.fill(str(round(float(slider.get_attribute("max") or 0) * share)))
            page.wait_for_selector("[data-panel][data-state='answered']")
            changes = asked[-1]["changes"]
            assert asked[-1]["loan_id"] == loan["id"]
            assert len(changes) >= 4
            answer = http.post("/demo/what-if", json=asked[-1])
            assert answer.status_code == 200
            body = answer.json()
            assert {k: body["inputs"][k] for k in changes} == changes
            # The models of the loan's month answer, not the champion of today.
            assert body["at_the_time"]["versions"] == loan["at_the_time"]["versions"]
            assert _panel(page) == _as_shown(body["at_the_time"], loan)
            decisions.add(_panel(page)["verdict"])
            page.click("[data-reset]")
            page.wait_for_selector("[data-panel][data-state='answered']")
            assert asked[-1]["changes"] == {}
            assert _panel(page) == _as_shown(loan["at_the_time"], loan)
        browser.close()
    assert problems == []
    assert decisions <= {"clears", "below"}


def _panel(page: Page) -> dict[str, str]:
    """The answer on the page: its four numbers and the decision."""
    shown: dict[str, str] = page.eval_on_selector(
        "[data-panel]",
        "p => ({...Object.fromEntries([...p.querySelectorAll('[data-now]')]"
        ".map(e => [e.dataset.now, e.textContent])),"
        " verdict: p.querySelector('[data-verdict]').dataset.verdict})",
    )
    return shown


def _as_shown(answer: dict[str, Any], loan: dict[str, Any]) -> dict[str, str]:
    clears = answer["expected_return"] >= loan["rivals"]["model"]["bar"]
    return {
        "pd": pct(answer["pd"]),
        "lgd": pct(answer["lgd"], 0),
        "expected_loss": dollars(answer["expected_loss"]),
        "expected_return": pct(answer["expected_return"]),
        "verdict": "clears" if clears else "below",
    }


# ---------------------------------------------------------------- a rollback (D-225)


def _promote_by_hand(name: str, current: str) -> str:
    """A new version of the champion ``current`` (the same model), promoted the way the
    flow promotes, so that a rollback can put ``current`` back."""
    source = MlflowClient().get_model_version(name, current)
    new = registry.register(name, str(source.run_id), str(source.source))
    registry._move(name, new, current, "promoted")
    return new


def _reload(url: str) -> None:
    with httpx.Client(trust_env=False, timeout=60) as client:
        answer = client.post(f"{url}/admin/reload", headers={"X-API-Key": ADMIN_KEY})
    assert answer.status_code == 200, answer.text


# T64.9
def test_after_a_rollback_the_next_month_has_its_threshold_and_the_investor_buys(
    story: Story, tmp_path: Path
) -> None:
    """Last of the module: it changes the champions. E-121: ``make rollback`` left the
    month the investor acts on next with no rule and no threshold for the pair served,
    so nothing could pass and nothing was bought, with no alert."""
    pd_name, lgd_name = f"{story.prefix}pd", f"{story.prefix}lgd"
    rule_name = f"{story.prefix}{buy_rule.NAME}"
    with psycopg.connect(story.conninfo, autocommit=True) as conn:
        # The story to its end (T17.8 may have done it already): the flow of its last
        # month wrote the thresholds of the next.
        clock.replay(f"{UNTIL:%Y-%m}", story.good, story.paths, START, story.prefix, TRIALS)
        assert clock.now() == UNTIL
        nxt = thresholds.next_month(UNTIL)
        assert thresholds.latest_month(conn) == nxt
        pd_now, lgd_now = registry.champion(pd_name), registry.champion(lgd_name)
        rule_now = registry.champion(rule_name)
        assert pd_now is not None
        assert lgd_now is not None
        assert rule_now is not None
        # As if the flow of the last month had promoted a new PD and a new LGD, fitted
        # their rule and written the thresholds of the next month for them.
        new_pd, new_lgd = _promote_by_hand(pd_name, pd_now), _promote_by_hand(lgd_name, lgd_now)
        old = buy_rule.load(rule_name, rule_now)
        new_rule = buy_rule.register(
            replace(old, pd_version=new_pd, lgd_version=new_lgd),
            prefix=story.prefix, commit="e" * 40, seed=0,
        )  # fmt: skip
        MlflowClient().set_registered_model_alias(rule_name, registry.CHAMPION, new_rule)
        assert thresholds.ensure(conn, UNTIL, story.prefix)

        # make rollback MODEL=pd: the pair (old PD, new LGD) never had a rule, so one is
        # fitted on the training set of the rule it replaces.
        thresholds.rollback(conn, "pd", story.prefix, story.paths.training_sets)
        assert registry.champion(pd_name) == pd_now
        fitted = registry.champion(rule_name)
        assert fitted is not None
        assert fitted not in {rule_now, new_rule}
        assert buy_rule.load(rule_name, fitted).matches(pd_now, new_lgd)
        served = (pd_now, new_lgd, fitted)
        cut = _cuts(conn, nxt, served)
        assert set(cut) == {"model", "grade", "random"}
        # The API sees the new champions (it also polls them every minute), and the
        # investor of the next month buys at that threshold.
        _reload(os.environ["API_URL"])
        source = Path(story.paths.landing)
        frame = read_delivery(delivery_path(source, UNTIL, LISTINGS), LISTINGS)
        frame = frame.with_columns(
            id=(frame["id"].cast(int) + 80_000_000).cast(str),
            issue_d=frame["issue_d"].str.replace(r".*", month_text(nxt)),
        )
        # The investor reads the month before too (K, D-085): the real one.
        landing = tmp_path / "landing"
        _write_delivery(
            landing, UNTIL, read_delivery(delivery_path(source, UNTIL, LISTINGS), LISTINGS)
        )
        _write_delivery(landing, nxt, frame)
        summary = replayer.invest(f"{nxt:%Y-%m}", str(landing), START)
        assert summary["invested"] is True
        assert summary["bought"] > 0
        assert _served(conn, nxt) == served
        minimums = conn.execute(
            "SELECT DISTINCT minimum FROM serving.predictions WHERE listed = %s AND covered",
            (nxt,),
        ).fetchall()
        assert minimums == [(cut["model"][0],)]

        # make rollback MODEL=lgd: back to the pair of the story, whose rule is reused.
        thresholds.rollback(conn, "lgd", story.prefix, story.paths.training_sets)
        assert registry.champion(lgd_name) == lgd_now
        assert registry.champion(rule_name) == rule_now
        assert set(_cuts(conn, nxt, (pd_now, lgd_now, rule_now))) == {"model", "grade", "random"}

    # Each rollback and the rule that followed it left an alert; the API had a threshold
    # for every month it was asked, so nothing was missing.
    found = _alerts(story)
    rolled = {
        (a["model"], a["previous"], a["version"]) for a in found if a["kind"] == "rolled_back"
    }
    assert {
        (pd_name, new_pd, pd_now), (rule_name, new_rule, fitted),
        (lgd_name, new_lgd, lgd_now), (rule_name, fitted, rule_now),
    } <= rolled  # fmt: skip
    assert [a for a in found if a["kind"] == "no_threshold"] == []


# T17.11
def test_the_world_ends_in_its_last_month_with_new_loans(story: Story) -> None:
    """D-231 (E-128): past its last month with new loans the clock refuses at once, before
    anything is published, and a replay asked to go past it lives no month."""
    # The last month with new loans, read from the source file itself.
    with gzip.open(story.good.source, "rt") as text:
        issued = pl.read_csv(text, columns=["issue_d"], infer_schema=False)["issue_d"]
    last = max(datetime.strptime(d, "%b-%Y").date() for d in issued.to_list())
    assert last == UNTIL
    clock.replay(f"{UNTIL:%Y-%m}", story.good, story.paths, START, story.prefix, TRIALS)
    assert clock.now() == last
    landing = Path(story.paths.landing)
    files = sorted(landing.rglob("*"))
    alerted = _count(story, "SELECT count(*) FROM ops.alerts WHERE kind = 'flow_failed'")
    after = thresholds.next_month(last)
    for _ in range(2):  # the lock is freed: the second click gets the same answer
        state = _advance(story, return_state=True)
        assert state.is_failed()
        message = state.message or ""
        assert f"the simulated world ends in {last:%Y-%m}" in message, message
        assert f"there is no {after:%Y-%m}" in message, message
        assert "another advance is running" not in message
        assert clock.now() == last
        assert sorted(landing.rglob("*")) == files, "nothing was published"
    with pytest.raises(clock.WorldEndedError, match=f"ends in {last:%Y-%m}"):
        clock.replay(f"{after:%Y-%m}", story.good, story.paths, START, story.prefix, TRIALS)
    assert clock.now() == last
    assert sorted(landing.rglob("*")) == files
    # Refusals, not failures: no alert, from the advance nor from the replay (D-232).
    assert _count(story, "SELECT count(*) FROM ops.alerts WHERE kind = 'flow_failed'") == alerted
