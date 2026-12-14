"""T16.14 (D-230, E-126): a task whose process is killed is seen, counted and alerted.

A real process runs a task wrapped by ``flows.recorded`` and is killed with SIGKILL in the
middle, as the kernel kills a process out of memory or ECS stops a container: it runs no
more code. Its row stays ``running`` and stops beating; the panel of Grafana counts it as
failed once its beats are 5 minutes old (the test moves the last beat back instead of
waiting), and the next task to start marks it failed and alerts it once.
"""

import os
import signal
import subprocess
import sys
import textwrap
import time
from collections.abc import Iterator
from typing import Any

import psycopg
import pytest
from psycopg import Connection as PgConnection
from psycopg.rows import dict_row

from credit_risk import alerts, flows
from credit_risk.monitoring import grafana

from .test_grafana import reader  # noqa: F401 - the read-only role of Grafana

#: A task that beats every second and never ends on its own, in a process of its own.
PROBE = textwrap.dedent(
    """
    import time
    from credit_risk import flows

    flows.BEAT_SECONDS = 1.0

    @flows.recorded("probe")
    def probe(period: str) -> None:
        time.sleep(600)

    probe("2019-01")
    """
)


@pytest.fixture
def runs(
    db: PgConnection, migrated_database: str, monkeypatch: pytest.MonkeyPatch
) -> Iterator[PgConnection]:
    """The migrated database with no task run and no alert of a dead task; the tasks run
    here write to it."""
    monkeypatch.setenv("POSTGRES_DB", migrated_database)
    db.execute("TRUNCATE ops.task_runs RESTART IDENTITY")
    db.execute("DELETE FROM ops.alerts WHERE kind = 'task_killed'")
    yield db
    db.execute("TRUNCATE ops.task_runs RESTART IDENTITY")
    db.execute("DELETE FROM ops.alerts WHERE kind = 'task_killed'")


def _rows(conn: PgConnection) -> dict[str, dict[str, Any]]:
    with conn.cursor(row_factory=dict_row) as cursor:
        found = cursor.execute("SELECT * FROM ops.task_runs ORDER BY task_run_id").fetchall()
    return {row["task"]: row for row in found}


def _panel(reader: psycopg.Connection[Any], title: str) -> Any:  # noqa: F811
    """What a panel of the dashboard of the system shows, from its own query."""
    (query,) = [
        q for q in grafana.queries() if q.dashboard == "credit-risk-system" and q.panel == title
    ]
    row = reader.execute(grafana.runnable(query.sql)).fetchone()
    assert row is not None
    return row[0]


@flows.recorded("next")
def _next_task(period: str) -> str:
    return period


# T16.14
def test_a_task_whose_process_is_killed_is_counted_failed_and_alerted_once(
    runs: PgConnection,
    reader: psycopg.Connection[Any],  # noqa: F811
) -> None:
    process = subprocess.Popen([sys.executable, "-c", PROBE], env=os.environ.copy())
    try:
        # The row is written at the start, and the task says it is alive while it runs.
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            probe = _rows(runs).get("probe")
            if probe and (probe["seen"] - probe["started"]).total_seconds() >= 2:
                break
            assert process.poll() is None, "the probe ended on its own"
            time.sleep(0.5)
        else:
            pytest.fail("the probe never beat")
        assert probe["state"] == "running"
        assert probe["error"] is None
        assert _panel(reader, "Task running now") == "probe 2019-01"
        assert _panel(reader, "Failed attempts") == 0
    finally:
        os.kill(process.pid, signal.SIGKILL)  # no handler, no finally: nothing more runs
        process.wait(timeout=30)

    # Killed: the row stays running and no longer beats.
    seen = _rows(runs)["probe"]["seen"]
    time.sleep(3)
    probe = _rows(runs)["probe"]
    assert (probe["state"], probe["seen"]) == ("running", seen)

    # Six minutes pass without a beat (the row is moved back, not waited for); a live
    # task beside it.
    runs.execute(
        "UPDATE ops.task_runs SET started = started - interval '6 minutes',"
        " seen = seen - interval '6 minutes' WHERE task = 'probe'"
    )
    runs.execute(
        "INSERT INTO ops.task_runs (period, flow, task, attempt, started, seconds, state, seen)"
        " VALUES ('2019-01-01', 'monthly', 'alive', 1, now(), 0, 'running', now())"
    )
    # Grafana sees the dead task at once, before any task starts again.
    assert _panel(reader, "Failed attempts") == 1
    assert _panel(reader, "Task running now") == "alive 2019-01"
    assert runs.execute(
        "SELECT count(*) FROM ops.alerts WHERE kind = 'task_killed'"
    ).fetchone() == (0,)

    # The next task to start, of any flow, marks it failed and alerts it, once.
    assert _next_task("2019-02") == "2019-02"
    assert _next_task("2019-03") == "2019-03"
    found = _rows(runs)
    probe = found["probe"]
    assert probe["state"] == "failed"
    assert probe["error"] == flows.KILLED
    assert probe["seconds"] >= 2, "it lived until its last beat"
    assert found["alive"]["state"] == "running", "a live task is never taken for dead"
    assert found["next"]["state"] == "completed"
    with runs.cursor(row_factory=dict_row) as cursor:
        killed = cursor.execute("SELECT * FROM ops.alerts WHERE kind = 'task_killed'").fetchall()
    assert len(killed) == 1
    (alert,) = killed
    assert alert["severity"] == alerts.KINDS["task_killed"] == "error"
    assert (alert["flow"], alert["task"], alert["version"]) == (
        "monthly", "probe", str(probe["task_run_id"]),
    )  # fmt: skip
    assert str(alert["period"]) == "2019-01-01"
    assert _panel(reader, "Failed attempts") == 1
