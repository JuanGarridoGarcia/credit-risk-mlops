"""The monthly cycle, orchestrated with Prefect (step 4.1, D-099 to D-104).

The flow only coordinates: every task is one call into the functions of ``src/``, and
between tasks only identifiers travel (a month, a training set version, a registered
version, the covered terms), never data (D-100). The tasks, each cut where its result is
already stored:

1. ``load``: every delivery that has arrived up to the month is loaded and validated
   (Postgres, D-104);
2. ``monitor``: every month, the drift, early warning and real performance of the
   models in service (Postgres, D-145), before any training; then ``business``, the
   month's purchases of each investor of the business value and the returns of the
   cohorts that matured (D-311);
3. ``version``: the training set at the month (object storage and manifest);
4. ``train-pd``: PD trained, registered and judged for promotion (MLflow);
5. ``train-lgd``: the same for the LGD, on the terms the PD covers (MLflow);
6. ``buy-rule``: the buy rule of the champion pair, chosen again when the pair changed
   (MLflow, D-120);
7. ``reference``: the monitoring reference of the champion pair, built once (D-142);
8. ``reload``: when any champion changed, tell the API to load it now (D-111);
9. ``thresholds``: every month, the threshold of the next month for each investor of the
   business value, from this month's listings and the champions now (D-312).

The flow starts from the deliveries in the landing folder, as it would with a real
provider. Publishing them belongs to the simulated world, never to the system (D-043,
D-105): the simulator writes them before the flow runs.

Every task is idempotent, so running the flow again for the same month changes nothing
(D-049, D-061, D-101). Only transient failures are retried (D-102): a lost connection to
Postgres or MLflow. Anything else, a failed validation above all, stops the flow at once.

``python -m credit_risk.flows run 2014-01`` runs the flow in this process;
``serve`` registers it as a deployment of the Prefect server and waits for runs;
``server`` starts the Prefect server of docker compose on the project's Postgres.
"""

import argparse
import contextlib
import functools
import inspect
import logging
import os
import shutil
import threading
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass, replace
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any, Final, cast
from urllib.parse import quote

import psycopg
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException
from prefect import flow, task
from prefect.client.schemas.objects import State, TaskRun
from prefect.runtime import flow_run
from prefect.tasks import Task
from psycopg import sql
from pydantic import BaseModel, ConfigDict, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from credit_risk import alerts, buy_rule, files, level, logs, pipeline, registry, thresholds
from credit_risk.files import Mirror
from credit_risk.ingest import catch_up
from credit_risk.monitoring import alerting, ladder
from credit_risk.monitoring import store as monitoring
from credit_risk.settings import Settings
from credit_risk.snapshot import ROOT, SPLIT, build, git_commit, read_evaluation, read_features
from credit_risk.storage import store_for
from credit_risk.train import LIGHTGBM_TRIALS

log = logging.getLogger(__name__)

#: Name of the flow and of its deployment on the Prefect server.
FLOW: Final = "monthly"
#: Name of the Prefect metadata database inside the project's Postgres (D-103).
DATABASE: Final = "prefect"
PORT: Final = 4200

# ---------------------------------------------------------------- retries (D-102)

#: Attempts after the first one, and the wait before each.
RETRIES: Final = 3
RETRY_DELAYS: Final = (10, 30, 90)
#: HTTP statuses of MLflow that mean "the server is not able right now".
TRANSIENT_STATUS: Final = frozenset({500, 502, 503, 504})


def is_transient(error: BaseException) -> bool:
    """Whether trying again may succeed: a lost connection, not a wrong input (D-102).

    Transient: the connection to Postgres (``psycopg.OperationalError``) or to MLflow
    (no answer, a timeout, or a 5xx answer). Anything else is permanent, including an
    error we do not know: a needless alert costs less than a blind retry.
    """
    if isinstance(error, psycopg.OperationalError):
        return True
    if isinstance(error, MlflowException):
        # How the MLflow client reports a request that got no answer (after its own
        # retries): "API request to <url> failed with [timeout] exception ...".
        message = str(error)
        if any(f"failed with {kind}exception" in message for kind in ("", "timeout ")):
            return True
        status: int = error.get_http_status_code()  # type: ignore[no-untyped-call]
        return status in TRANSIENT_STATUS
    return False


def retry_transient(_task: Task[Any, Any], _run: TaskRun, state: State[Any]) -> bool:
    """Prefect's ``retry_condition_fn``: retry only what :func:`is_transient` accepts."""
    error = state.data if isinstance(state.data, BaseException) else None
    if error is None:
        try:
            state.result(raise_on_failure=True)
        except BaseException as raised:  # noqa: BLE001 - classified right below
            error = raised
    retry = error is not None and is_transient(error)
    log.info("failure %r: %s", error, "transient, retrying" if retry else "permanent, stopping")
    return retry


RETRY: Final[dict[str, Any]] = {
    "retries": RETRIES,
    "retry_delay_seconds": list(RETRY_DELAYS),
    "retry_condition_fn": retry_transient,
}

# ---------------------------------------------------------------- tasks


def _month(text: str) -> date:
    return date.fromisoformat(f"{text}-01")


def _connect() -> psycopg.Connection[Any]:
    return psycopg.connect(Settings().postgres_conninfo(), autocommit=True)


# ---------------------------------------------------------------- task runs (D-154)

#: How often a running task says, in its row, that it is alive (D-230).
BEAT_SECONDS: float = 60.0
#: A running row silent this long belongs to a process that died: five beats missed (D-230).
DEAD_SECONDS: float = 300.0
#: The error of a task whose process died without writing how it ended (E-126).
KILLED: Final = (
    "the process died before the task ended: no sign of life for 5 minutes "
    "(killed for memory, or its container stopped)"
)


def _run_values(
    task_name: str,
    period: str,
    started: datetime,
    seconds: float,
    error: BaseException | None,
    flow: str = FLOW,
) -> dict[str, Any]:
    from prefect.runtime import task_run

    return {
        "period": _month(period),
        "flow": flow,
        "task": task_name,
        "flow_run": str(flow_run.id) if flow_run.id else None,
        "attempt": max(int(task_run.run_count or 1), 1),
        "started": started,
        "seconds": max(seconds, 0.0),
        "state": "failed" if error is not None else "completed",
        "error": repr(error)[:2000] if error is not None else None,
    }


def write_task_run(
    task_name: str,
    period: str,
    started: datetime,
    seconds: float,
    error: BaseException | None,
    flow: str = FLOW,
) -> None:
    """One whole row of ``ops.task_runs``, written at the end: only when the row of its
    start could not be written. Never fails the task: a row that cannot be written (the
    database is down, which is often why the task failed) is logged."""
    try:
        with _connect() as conn:
            conn.execute(
                """
                INSERT INTO ops.task_runs
                    (period, flow, task, flow_run, attempt, started, seconds, state, error, seen)
                VALUES (%(period)s, %(flow)s, %(task)s, %(flow_run)s, %(attempt)s,
                        %(started)s, %(seconds)s, %(state)s, %(error)s, now())
                """,
                _run_values(task_name, period, started, seconds, error, flow),
            )
    except Exception:
        log.exception("could not record the run of task %s of %s", task_name, period)


def reap_dead_runs(conn: psycopg.Connection[Any]) -> int:
    """Mark failed every running row that stopped beating, and alert each once (D-230).

    A process killed by the kernel or by ECS writes nothing: its row stays running and
    stops beating. Any task that starts looks for such rows, whatever flow it belongs to.
    """
    dead = conn.execute(
        """
        UPDATE ops.task_runs
        SET state = 'failed', error = %(error)s,
            seconds = greatest(extract(epoch FROM seen - started), 0)
        WHERE state = 'running' AND seen < now() - make_interval(secs => %(dead)s)
        RETURNING task_run_id, flow, task, period, started, seen
        """,
        {"error": KILLED, "dead": DEAD_SECONDS},
    ).fetchall()
    for row in dead:
        alerts.record(alerts.task_killed(*row), conn)
    return len(dead)


def start_task_run(task_name: str, period: str, started: datetime, flow: str = FLOW) -> int | None:
    """The row of a task that starts, as running (D-230); None if it cannot be written,
    and the task then writes its whole row at the end, as before."""
    try:
        with _connect() as conn:
            try:
                reap_dead_runs(conn)
            except Exception:
                log.exception("could not look for tasks that died")
            row = conn.execute(
                """
                INSERT INTO ops.task_runs
                    (period, flow, task, flow_run, attempt, started, seconds, state, seen)
                VALUES (%(period)s, %(flow)s, %(task)s, %(flow_run)s, %(attempt)s,
                        %(started)s, 0, 'running', now())
                RETURNING task_run_id
                """,
                _run_values(task_name, period, started, 0.0, None, flow),
            ).fetchone()
            return int(row[0]) if row else None
    except Exception:
        log.exception("could not record the start of task %s of %s", task_name, period)
        return None


class Beat:
    """Says every ``BEAT_SECONDS`` that the task of a running row is alive (D-230)."""

    def __init__(self, task_run_id: int) -> None:
        self.task_run_id = task_run_id
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="task-beat", daemon=True)

    def _run(self) -> None:
        while not self._stop.wait(BEAT_SECONDS):
            try:
                with _connect() as conn:
                    conn.execute(
                        "UPDATE ops.task_runs SET seen = now()"
                        " WHERE task_run_id = %s AND state = 'running'",
                        (self.task_run_id,),
                    )
            except Exception:
                log.exception("could not say that task run %s is alive", self.task_run_id)

    def __enter__(self) -> "Beat":
        self._thread.start()
        return self

    def __exit__(self, *_: object) -> None:
        self._stop.set()
        self._thread.join()


def end_task_run(task_run_id: int, seconds: float, error: BaseException | None) -> None:
    """How the task of ``task_run_id`` ended. Never fails the task. What really happened
    wins over a row marked dead while its beats could not be written (D-230)."""
    try:
        with _connect() as conn:
            conn.execute(
                """
                UPDATE ops.task_runs
                SET state = %(state)s, seconds = %(seconds)s, error = %(error)s, seen = now()
                WHERE task_run_id = %(id)s
                """,
                {
                    "id": task_run_id,
                    "state": "failed" if error is not None else "completed",
                    "seconds": max(seconds, 0.0),
                    "error": repr(error)[:2000] if error is not None else None,
                },
            )
    except Exception:
        log.exception("could not record the end of task run %s", task_run_id)


def recorded[**P, R](
    task_name: str, flow: str = FLOW
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Record every attempt of the task of ``flow`` in ``ops.task_runs``: its month (the
    argument ``period``), start, duration and how it ended (D-154). The row is written when
    the task starts and beats while it runs, so that a process killed in the middle is seen
    (D-230, E-126). The tasks of the clock, publish and invest, are recorded too (D-232)."""

    def decorate(function: Callable[P, R]) -> Callable[P, R]:
        signature = inspect.signature(function)

        @functools.wraps(function)
        def run(*args: P.args, **kwargs: P.kwargs) -> R:
            period = str(signature.bind(*args, **kwargs).arguments["period"])
            started, clock = datetime.now(UTC), time.perf_counter()
            task_run_id = start_task_run(task_name, period, started, flow)

            def ended(error: BaseException | None) -> None:
                seconds = time.perf_counter() - clock
                if task_run_id is None:
                    write_task_run(task_name, period, started, seconds, error, flow)
                else:
                    end_task_run(task_run_id, seconds, error)

            beat = Beat(task_run_id) if task_run_id is not None else contextlib.nullcontext()
            with beat:
                try:
                    result = function(*args, **kwargs)
                except BaseException as error:
                    ended(error)
                    raise
            ended(None)
            return result

        return run

    return decorate


class Paths(BaseModel):
    """Where the flow reads and writes; relative paths are from the working directory.

    A pydantic model, so that the Prefect server can pass it as a parameter (JSON).
    """

    model_config = ConfigDict(frozen=True)

    # Under DATA_LOCATION: ``data/...`` locally, a prefix in S3 in AWS (D-194).
    landing: str = Field(default_factory=lambda: files.location("landing"))
    reports: str = Field(default_factory=lambda: files.location("validation"))
    training_sets: str = Field(default_factory=lambda: files.location(ROOT.name))


@task(name="load", **RETRY)
@recorded("load")
def load_task(period: str, paths: Paths) -> int:
    """Load and validate every delivered month up to ``period`` (D-104); return how many."""
    landing, reports = Mirror(paths.landing), Mirror(paths.reports)
    landing.pull_all()  # what the provider delivered into S3, in AWS (D-194)
    started = time.time()
    with _connect() as conn:
        loaded = catch_up(conn, landing.local, _month(period), reports=reports.local)
    if reports.local.is_dir():
        reports.push(
            p for p in reports.local.rglob("*") if p.is_file() and p.stat().st_mtime >= started
        )
    return len(loaded)


@task(name="monitor", **RETRY)
@recorded("monitor")
def monitor_task(period: str, prefix: str) -> dict[str, Any]:
    """Measure the month against the reference of its champions and store it (D-145)."""
    with _connect() as conn:
        month = monitoring.monitor(conn, _month(period), prefix)
    return asdict(month)


@task(name="reference", **RETRY)
@recorded("reference")
def reference_task(period: str, prefix: str) -> bool:
    """Build the reference of the champion pair if it has none yet (D-142)."""
    pair = monitoring.current_pair(prefix)
    if pair is None:
        return False
    with _connect() as conn:
        return monitoring.ensure_reference(conn, pair, prefix)


@task(name="version", **RETRY)
@recorded("version")
def version_task(period: str, paths: Paths) -> str:
    """Build (or find) the training set at ``period``; return its version."""
    with _connect() as conn:
        manifest = build(conn, _month(period), store_for(paths.training_sets), commit=git_commit())
    return manifest.version


@dataclass(frozen=True)
class Trained:
    """What a training task hands on: identifiers and small facts, never data."""

    version: str
    covered_terms: tuple[int, ...]
    promoted: bool
    reasons: tuple[str, ...]
    reused: bool
    #: Whether the champion is a different version after this task (D-111).
    changed: bool = False


def _summary(outcome: pipeline.Outcome) -> Trained:
    verdict = outcome.verdict
    return Trained(
        outcome.version,
        outcome.covered_terms,
        verdict.passed,
        tuple(verdict.reasons),
        outcome.reused,
    )


def _features(version: str, paths: Paths) -> Any:
    with _connect() as conn:
        return read_features(conn, store_for(paths.training_sets), version)


def level_shift(name: str, version: str) -> float | None:
    """The level correction (D-094) logged with the run of a registered LGD version."""
    client = MlflowClient()
    run_id = client.get_model_version(name, version).run_id
    if run_id is None:
        return None
    tags = client.get_run(run_id).data.tags
    value = tags.get("level_shift")
    return None if value is None else float(value)


def _with_alerts(target: str, prefix: str, period: str, train: Any) -> Trained:
    """Run ``train`` and record its verdict, any change of champion (D-108) and, for a
    new LGD, a level correction above its threshold (D-151)."""
    name = f"{prefix}{target}"
    before = registry.champion(name)
    outcome: pipeline.Outcome = train()
    after = registry.champion(name)
    summary = _summary(outcome)
    if outcome.skipped is not None:
        # No model could be chosen (D-226): the champion kept, or the baseline made
        # champion; nothing was judged, so nothing is rejected.
        champion = after or outcome.version
        skipped = [alerts.training_skipped(name, champion, outcome.skipped, _month(period))]
        skipped += alerts.verdict_alerts(name, champion, True, (), before, after, _month(period))
        for each in skipped:
            alerts.record(each)
        return replace(summary, reasons=(outcome.skipped,), changed=after != before)
    found = alerts.verdict_alerts(
        name, outcome.version, summary.promoted, summary.reasons, before, after, _month(period)
    )
    shift = level_shift(name, outcome.version) if target == "lgd" else None
    if shift is not None:
        alert = alerting.level_shift_alert(
            name, outcome.version, shift, after == outcome.version, _month(period),
            alerting.load(),
        )  # fmt: skip
        found += [alert] if alert is not None else []
    for alert in found:
        alerts.record(alert)
    return replace(summary, changed=after != before)


@task(name="train-pd", **RETRY)
@recorded("train-pd")
def train_pd_task(period: str, version: str, paths: Paths, prefix: str, trials: int) -> Trained:
    """PD of the training set ``version``: trained, registered and judged (D-100, D-101)."""
    return _with_alerts(
        "pd",
        prefix,
        period,
        lambda: pipeline.retrain_pd(
            _features(version, paths), _month(period), version, prefix=prefix, trials=trials
        ),
    )


@task(name="trigger", **RETRY)
@recorded("trigger")
def trigger_task(period: str, prefix: str) -> dict[str, Any]:
    """D-165, D-167, D-172: whether the outcome alerts of the month start a retraining."""
    with _connect() as conn:
        found = level.trigger(conn, _month(period), prefix)
    return {
        "alerts": list(found.alerts),
        "champion": found.champion,
        "fit": None if found.fit is None else asdict(found.fit),
        "fires": found.fires,
    }


@dataclass(frozen=True)
class Levelled:
    """What the level task hands on (D-171)."""

    base: str | None
    version: str | None
    factor: float
    low: float
    high: float
    promoted: bool
    changed: bool


@task(name="level", **RETRY)
@recorded("level")
def level_task(period: str, paths: Paths, prefix: str) -> Levelled:
    """D-168, D-171: correct the level of the PD champion with the recent cohorts."""
    name = f"{prefix}pd"
    before = registry.champion(name)

    def validation_of(training_set: str) -> Any:
        listings = _features(training_set, paths)
        return listings.filter(listings[SPLIT] == "validation")

    with _connect() as conn:
        done = level.update(conn, name, _month(period), validation_of, commit=git_commit())
    after = registry.champion(name)
    if done.version is not None:
        reasons = () if done.promoted else ("level within the noise",)
        for alert in alerts.verdict_alerts(
            name, done.version, done.promoted, reasons, before, after, _month(period)
        ):
            alerts.record(alert)
    fit = done.fit
    return Levelled(done.base, done.version, fit.factor, fit.low, fit.high, done.promoted,
                    after != before)  # fmt: skip


@task(name="train-lgd", **RETRY)
@recorded("train-lgd")
def train_lgd_task(
    period: str,
    version: str,
    covered_terms: tuple[int, ...],
    paths: Paths,
    prefix: str,
    trials: int,
) -> Trained:
    """LGD of the training set ``version``, on the terms the PD covers (D-100, D-101)."""
    return _with_alerts(
        "lgd",
        prefix,
        period,
        lambda: pipeline.retrain_lgd(
            _features(version, paths),
            _month(period),
            version,
            tuple(covered_terms),
            prefix=prefix,
            trials=trials,
        ),
    )


@task(name="buy-rule", **RETRY)
@recorded("buy-rule")
def buy_rule_task(period: str, version: str, paths: Paths, prefix: str) -> bool:
    """The buy rule of the champion pair (D-120); return whether its champion moved."""
    name = f"{prefix}{buy_rule.NAME}"
    before = registry.champion(name)
    with _connect() as conn:
        store = store_for(paths.training_sets)
        rule, moved = buy_rule.update(
            version,
            read_features(conn, store, version),
            read_evaluation(conn, store, version),
            prefix=prefix,
            commit=git_commit(),
        )
    if moved and rule is not None:
        alerts.record(
            alerts.Alert(
                "promoted",
                f"{name} champion {before or 'none'} -> {rule}",
                period=_month(period),
                model=name,
                version=rule,
                previous=before,
            )
        )
    return moved


@task(name="business", **RETRY)
@recorded("business")
def business_task(period: str, prefix: str) -> dict[str, Any]:
    """The business value of the month as the system knows it (D-311, D-314)."""
    with _connect() as conn:
        return ladder.record(conn, _month(period), prefix)


@task(name="thresholds", **RETRY)
@recorded("thresholds")
def thresholds_task(period: str, prefix: str) -> int:
    """The thresholds of the next month for the champions now (D-304, D-312); return how
    many investors have one."""
    with _connect() as conn:
        return len(thresholds.ensure(conn, _month(period), prefix))


class ReloadSettings(BaseSettings):
    """Where the API is, and the admin key the flow uses to reach it (D-111, D-118)."""

    model_config = SettingsConfigDict(frozen=True, extra="ignore", env_prefix="API_")

    url: str | None = None
    admin_key: SecretStr | None = None


#: Seconds the flow waits for the API to answer a reload.
RELOAD_TIMEOUT: Final = 30.0


@task(name="reload")
@recorded("reload")
def reload_task(period: str) -> bool:
    """Ask the API to load the new champions now (D-111); return whether it answered.

    Never fails the flow and is never retried: the API's own polling catches up within
    ``API_RELOAD_SECONDS``. A failure is recorded as a ``reload_failed`` alert.
    """
    settings = ReloadSettings()
    if not settings.url or settings.admin_key is None:
        log.warning("API_URL or API_ADMIN_KEY not set: the API will notice by polling")
        return False
    request = urllib.request.Request(  # noqa: S310 - the URL is our own configuration
        f"{settings.url.rstrip('/')}/admin/reload",
        method="POST",
        headers={"X-API-Key": settings.admin_key.get_secret_value()},
    )
    try:
        # An internal service: straight there, never through an outbound proxy.
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(request, timeout=RELOAD_TIMEOUT) as answer:
            log.info("API reloaded: %s", answer.read().decode())
        return True
    except Exception as error:  # noqa: BLE001 - recorded, never raised
        alerts.record(
            alerts.Alert(
                "reload_failed",
                f"the API did not take the reload notice of {period}: {error!r}",
                period=_month(period),
                flow=FLOW,
                task="reload",
                details={"url": settings.url, "error": repr(error)},
            )
        )
        return False


# ---------------------------------------------------------------- cadence (D-106)

#: Months (1 to 12) in which each cadence retrains. Every month is always loaded.
CADENCES: Final[dict[str, frozenset[int]]] = {
    "monthly": frozenset(range(1, 13)),
    "quarterly": frozenset({1, 4, 7, 10}),
    "yearly": frozenset({1}),
}
CADENCE: Final = "quarterly"


def retrains(period: date, cadence: str = CADENCE) -> bool:
    """Whether the cycle of ``period`` retrains under ``cadence`` (D-106)."""
    if cadence not in CADENCES:
        raise ValueError(f"unknown cadence {cadence!r}; known: {sorted(CADENCES)}")
    return period.month in CADENCES[cadence]


# ---------------------------------------------------------------- alert on failure (D-108)


#: How long the failure hook waits for the server to record the failed task (D-108).
TASK_STATE_WAIT_SECONDS: Final = 15.0


def failed_tasks(flow_run_id: Any, wait: float = TASK_STATE_WAIT_SECONDS) -> list[str]:
    """Names of the tasks of a flow run that ended failed (``load``, ``train-pd``...).

    Prefect 3 sends task states to the server as events, recorded a moment later, so the
    hook of a flow that just failed may not see its task failed yet (E-042): ask again
    for up to ``wait`` seconds. A flow that failed before any task waits it out and
    returns nothing.
    """
    from prefect.client.orchestration import get_client
    from prefect.client.schemas.filters import FlowRunFilter, FlowRunFilterId

    deadline = time.monotonic() + wait
    with get_client(sync_client=True) as client:
        while True:
            runs = client.read_task_runs(
                flow_run_filter=FlowRunFilter(id=FlowRunFilterId(any_=[flow_run_id]))
            )
            failed = sorted(
                r.name.rsplit("-", 1)[0]
                for r in runs
                if r.state is not None and r.state.is_failed()
            )
            if failed or time.monotonic() >= deadline:
                return failed
            time.sleep(0.5)


def alert_on_failure(flow_: Any, flow_run: Any, state: Any) -> None:
    """Prefect ``on_failure`` hook: one ``flow_failed`` alert, with month, task and error."""
    period = flow_run.parameters.get("period")
    try:
        tasks = failed_tasks(flow_run.id)
    except Exception:
        log.exception("could not read the task runs of %s", flow_run.id)
        tasks = []
    alert = alerts.Alert(
        "flow_failed",
        f"flow {flow_.name} {period or ''} failed: {state.message or 'no message'}",
        period=_month(period) if period else None,
        flow=flow_.name,
        task=",".join(tasks) or None,
        details={"flow_run": str(flow_run.id)},
    )
    alerts.record(alert)


# ---------------------------------------------------------------- the flow


@flow(name=FLOW, log_prints=True, on_failure=[alert_on_failure])
def monthly(
    period: str,
    paths: Paths | None = None,
    prefix: str = "",
    trials: int = LIGHTGBM_TRIALS,
    cadence: str = CADENCE,
) -> dict[str, Any]:
    """The monthly cycle of ``period`` (YYYY-MM): load always, retrain per ``cadence``.

    ``prefix`` keeps test models apart.
    """
    paths = paths or Paths()
    month = _month(period)  # a malformed month fails here, before any task runs
    due = retrains(month, cadence)  # and so does an unknown cadence
    run = str(flow_run.id)
    months = load_task(period, paths)
    monitored = monitor_task(period, prefix)
    # Before any training: the month is judged by the champions that served it (D-311).
    valued = business_task(period, prefix)
    # Out of the cadence, an outcome alert the champion still deserves retrains (D-165).
    triggered = None if due else trigger_task(period, prefix)
    if triggered is not None and not triggered["fires"]:
        log.info("monthly %s: loaded; no retraining this month (%s)", period, cadence)
        return {
            "business": valued,
            "thresholds": thresholds_task(period, prefix),
            "period": period,
            "months_loaded": months,
            "monitoring": monitored,
            "retrained": False,
            "triggered": triggered,
            "flow_run": run,
        }
    version = version_task(period, paths)
    pd_ = train_pd_task(period, version, paths, prefix, trials)
    levelled = level_task(period, paths, prefix)
    lgd = train_lgd_task(period, version, pd_.covered_terms, paths, prefix, trials)
    rule_moved = buy_rule_task(period, version, paths, prefix)
    referenced = reference_task(period, prefix)
    changed = pd_.changed or levelled.changed or lgd.changed or rule_moved
    reloaded = reload_task(period) if changed else None
    # After the reload: the API serves the new pair when the next month arrives (D-312).
    cut = thresholds_task(period, prefix)
    summary = {
        "business": valued,
        "thresholds": cut,
        "period": period,
        "months_loaded": months,
        "monitoring": monitored,
        "retrained": True,
        "triggered": triggered,
        "level": levelled,
        "flow_run": run,
        "training_set": version,
        "pd": pd_,
        "lgd": lgd,
        "buy_rule_moved": rule_moved,
        "reference_built": referenced,
        "api_reloaded": reloaded,
    }
    log.info("monthly %s: %s", period, summary)
    return summary


# ---------------------------------------------------------------- server and deployment


def database_uri(settings: Settings) -> str:
    """SQLAlchemy address of the Prefect metadata database. Holds the password: never log it."""
    password = quote(settings.postgres_password.get_secret_value(), safe="")
    user = quote(settings.postgres_user, safe="")
    return (
        f"postgresql+asyncpg://{user}:{password}@{settings.postgres_host}:"
        f"{settings.postgres_port}/{DATABASE}"
    )


def create_database(settings: Settings) -> bool:
    """Create the ``prefect`` database if missing; return whether it was created."""
    with psycopg.connect(settings.postgres_conninfo(), autocommit=True) as conn:
        exists = conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", (DATABASE,))
        if exists.fetchone():
            return False
        conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(DATABASE)))
        return True


def server() -> None:  # pragma: no cover - replaces the process; covered by T16.10
    """Create the metadata database if needed and become ``prefect server start``."""
    settings = Settings()
    if create_database(settings):
        log.info("created database %s", DATABASE)
    executable = shutil.which("prefect")
    if executable is None:
        raise RuntimeError("prefect is not installed (it is in the train image)")
    # The address goes through the environment, so the password never shows in `ps`.
    env = {**os.environ, "PREFECT_API_DATABASE_CONNECTION_URL": database_uri(settings)}
    args = [executable, "server", "start", "--host", "0.0.0.0", "--port", str(PORT)]  # noqa: S104
    os.execve(executable, args, env)  # noqa: S606


#: How long a process that serves deployments waits for the Prefect server at its start.
PREFECT_WAIT_SECONDS: Final = 600


def _answers(url: str) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=5) as answer:  # noqa: S310 - our own server
            return int(answer.status) == 200
    except urllib.error.HTTPError as error:
        error.close()
        return False
    except (OSError, ValueError):
        return False


def wait_for_prefect(
    timeout: float = PREFECT_WAIT_SECONDS,
    answers: Callable[[str], bool] = _answers,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
) -> None:
    """Wait until the Prefect server of ``PREFECT_API_URL`` answers its health check, or
    fail at ``timeout``.

    In ECS every service starts at once (compose has its ``depends_on``): a worker or clock
    that started before the server failed at once, and after three failed starts ECS stops
    starting it again (the circuit breaker, D-197), so the session would never replay."""
    url = os.environ.get("PREFECT_API_URL", "").rstrip("/") + "/health"
    deadline = clock() + timeout
    while not answers(url):
        if clock() >= deadline:
            raise RuntimeError(f"the Prefect server did not answer within {timeout:.0f} s: {url}")
        log.info("waiting for the Prefect server at %s", url)
        sleep(5)


#: The file a process that serves deployments writes once every one of them exists on the
#: Prefect server. Its health check reads only this file, so a slow Prefect server never gets
#: a container that is working killed (D-222, E-119).
READY: Final = Path("/tmp/credit-risk-ready")  # noqa: S108 - the container's own file


def register(deployments: Sequence[Any], ready: Path = READY) -> None:
    """Register every deployment on the Prefect server, then write ``ready`` with their full
    names, one per line. Any failure leaves no file and is raised (T16.12)."""
    ready.unlink(missing_ok=True)
    names = []
    for deployment in deployments:
        deployment.apply()
        names.append(f"{deployment.flow_name}/{deployment.name}")
    ready.write_text("\n".join(names) + "\n")


def start_serving(
    build: Callable[[], Sequence[Any]],
    ready: Path = READY,
    wait: Callable[[], None] | None = None,
) -> list[Any]:
    """The start of every process that serves deployments (the worker and the clock).

    ``ready`` is deleted first of all: in compose a restarted container keeps its ``/tmp``,
    and the file of the earlier start would make it healthy while it still waits for the
    Prefect server (E-130). Then it waits for the server, builds the deployments and
    registers them, which writes ``ready`` again (D-222)."""
    ready.unlink(missing_ok=True)
    (wait or wait_for_prefect)()
    deployments = list(build())
    register(deployments, ready)
    return deployments


def serve() -> None:  # pragma: no cover - runs until stopped; covered by T16.10
    """Register the deployment ``monthly/monthly`` and run what the server sends it."""
    from prefect import serve as serve_all
    from prefect.deployments.runner import RunnerDeployment

    served = start_serving(lambda: [cast(RunnerDeployment, monthly.to_deployment(name=FLOW))])
    serve_all(*served)


def main(argv: list[str] | None = None) -> None:  # pragma: no cover - thin command line
    """``python -m credit_risk.flows run 2014-01`` (or ``serve``, ``server``)."""
    parser = argparse.ArgumentParser(description="The monthly cycle (step 4.1).")
    parser.add_argument("action", choices=["run", "serve", "server"])
    parser.add_argument("period", nargs="?", help="YYYY-MM (run)")
    args = parser.parse_args(argv)
    logs.setup()
    if args.action == "server":
        server()
    elif args.action == "serve":
        serve()
    else:
        if args.period is None:
            parser.error("run needs a month, YYYY-MM")
        monthly(args.period)


if __name__ == "__main__":
    main()
