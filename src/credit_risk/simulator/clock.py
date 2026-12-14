"""The simulated clock: the system lives through 2014 to 2018 one month at a time (D-107).

The clock belongs to the simulated world, like the rest of the simulator (D-043): in
production the calendar is real and nobody publishes deliveries, they arrive. Its state,
the last month the system completed, is one row of ``sim.clock``, a schema the system
never reads (T17.3).

``advance`` moves one month: it publishes the next month's deliveries, lets the simulated
investor send its listings to the API and buy (``replayer``, D-123), runs the system's
monthly flow for it (which retrains or not by its cadence, D-106), and only then writes the
month as done. If anything fails, the clock stays where it was and the next ``advance``
tries the same month again: a month is never skipped nor done twice. ``replay`` calls
``advance`` until a given month. Both are deployments of the Prefect server; ``advance``
has an interval schedule, paused by default.

``python -m credit_risk.simulator.clock serve`` serves both (the ``clock`` service).
"""

import argparse
import logging
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import Any, Final, cast

import psycopg
from prefect import flow, task
from pydantic import BaseModel, ConfigDict, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from credit_risk import alerts, files, flows, logs
from credit_risk.files import Mirror
from credit_risk.settings import Settings
from credit_risk.simulator.core import last_listing_month
from credit_risk.simulator.io import SOURCE_SHA256
from credit_risk.simulator.publish import load_prepared, publish
from credit_risk.simulator.replayer import invest_task
from credit_risk.train import LIGHTGBM_TRIALS

log = logging.getLogger(__name__)

#: First month of the replay (D-041).
T0: Final = "2014-01"
#: Real time between two simulated months when the schedule is switched on.
INTERVAL_SECONDS: Final = 600


class World(BaseModel):
    """Where the simulated world reads its source and writes its deliveries."""

    model_config = ConfigDict(frozen=True)

    source: str = "data/raw/accepted_2007_to_2018Q4.csv.gz"
    source_sha256: str = SOURCE_SHA256
    #: Under ``DATA_LOCATION``, so in S3 in AWS (D-194).
    cache: str = Field(default_factory=lambda: files.location("simulator"))


class WorldSettings(BaseSettings):
    """The simulated world, from the environment (D-177): unset, the real one of D-041.

    ``SIM_SOURCE`` and ``SIM_SOURCE_SHA256`` name another source file and its hash (the
    made-up world of ``make synthetic``), ``SIM_T0`` its first month. An empty variable
    counts as unset, so compose can pass them through without a value. The hash is checked
    against the file before anything is published (T1.1).
    """

    model_config = SettingsConfigDict(frozen=True, extra="ignore", env_ignore_empty=True)

    sim_source: str = "data/raw/accepted_2007_to_2018Q4.csv.gz"
    sim_source_sha256: str = Field(default=SOURCE_SHA256, pattern=r"^[0-9a-f]{64}$")
    sim_t0: str = Field(default=T0, pattern=r"^\d{4}-(0[1-9]|1[0-2])$")
    #: ``SIM_CACHE``: where the prepared source is kept. Unset, under ``DATA_LOCATION``; in
    #: AWS a prefix of the data bucket that outlives every session, so the source is
    #: prepared once and not on every start (D-189).
    sim_cache: str | None = None

    def world(self) -> World:
        """The world these settings describe; another source gets a cache of its own."""
        real = World()
        base = (self.sim_cache or real.cache).rstrip("/")
        if self.sim_source == real.source:
            return World(source_sha256=self.sim_source_sha256, cache=base)
        cache = f"{base}/{Path(self.sim_source).name.split('.')[0]}"
        return World(source=self.sim_source, source_sha256=self.sim_source_sha256, cache=cache)


def _month(text: str) -> date:
    return date.fromisoformat(f"{text}-01")


def _next(month: date) -> date:
    return date(month.year + month.month // 12, month.month % 12 + 1, 1)


def _connect() -> psycopg.Connection[Any]:
    return psycopg.connect(Settings().postgres_conninfo(), autocommit=True)


#: The key of the advisory lock one advance holds while it runs (D-227).
LOCK: Final = 20261214


class ClockBusyError(RuntimeError):
    """Another advance of the clock is running (D-227)."""


class WorldEndedError(RuntimeError):
    """A month after the last month with new loans of the simulated world (D-231)."""


def within_world(month: date, world: World) -> None:
    """Refuse a month after the end of the world: its last month with new loans (D-231).

    The source of 2019 holds listings up to 2018-12; the three months after it hold only
    outcomes of older loans, in which the API and the investor have nothing to do.
    """
    last = last_listing_month(load_prepared(world.source, world.cache, world.source_sha256).loans)
    if month > last:
        raise WorldEndedError(
            f"the simulated world ends in {last:%Y-%m}, its last month with new loans: "
            f"there is no {month:%Y-%m} (D-231)"
        )


@contextmanager
def _one_at_a_time() -> Iterator[None]:
    """Hold the lock of the clock while the block runs, or fail at once if another
    advance holds it (D-227): two advances at once would live the same month twice. The
    lock belongs to the connection, so a process that dies frees it."""
    with _connect() as conn:
        row = conn.execute("SELECT pg_try_advisory_lock(%s)", (LOCK,)).fetchone()
        if row is None or not row[0]:
            raise ClockBusyError(
                "another advance is running: this one did nothing; wait for it to end"
            )
        try:
            yield
        finally:
            conn.execute("SELECT pg_advisory_unlock(%s)", (LOCK,))


def now() -> date | None:
    """The last month the system completed, or None before the first one."""
    with _connect() as conn:
        row = conn.execute("SELECT month FROM sim.clock").fetchone()
    return None if row is None else row[0]


def _done(month: date) -> None:
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO sim.clock (one, month) VALUES (true, %(month)s)
            ON CONFLICT (one) DO UPDATE SET month = %(month)s, updated_at = now()
            """,
            {"month": month},
        )


@task(name="publish", **flows.RETRY)
@flows.recorded("publish", flow="advance")  # D-232
def publish_task(period: str, world: World, landing: str, history: bool) -> int:
    """The provider delivers ``period`` (D-043), and every month before it on the first
    run (``history``, D-041); return how many files."""
    prepared = load_prepared(world.source, world.cache, world.source_sha256)
    month = _month(period)
    since = None if history else month
    mirror = Mirror(landing)
    written = publish(prepared, mirror.local, month, since=since)
    mirror.push(written)  # the provider delivers into S3 in AWS (D-194)
    return len(written)


#: The answers of the clock to a click it must refuse: right answers, not failures (D-232).
REFUSALS: Final = (ClockBusyError, WorldEndedError)


def _refused(state: Any) -> bool:
    try:
        error = state.result(raise_on_failure=False)
    except Exception:  # noqa: BLE001 - a result that cannot be read: judged by its message
        error = None
    if isinstance(error, REFUSALS):
        return True
    message = state.message or ""
    return "another advance is running" in message or "the simulated world ends" in message


def alert_on_failure(flow_: Any, flow_run: Any, state: Any) -> None:
    """Prefect ``on_failure`` hook of ``advance`` and ``replay``: one ``flow_failed`` alert
    for a failure of the clock's own tasks or code (D-232, E-127).

    No alert for a refusal (another advance runs, the world has ended), and none when a
    flow inside it already alerted this failure (the monthly flow, or the advance inside a
    replay), so that one failure makes one alert.
    """
    if _refused(state):
        log.info("%s refused: %s", flow_.name, state.message)
        return
    started = flow_run.start_time or flow_run.expected_start_time
    try:
        with _connect() as conn:
            row = conn.execute(
                "SELECT count(*) FROM ops.alerts WHERE kind = 'flow_failed' AND at >= %s",
                (started,),
            ).fetchone()
            if row is not None and row[0] > 0:
                return
            last = now()
    except Exception:
        log.exception("could not read the alerts and the clock for %s", flow_run.id)
        last = None
    try:
        tasks = flows.failed_tasks(flow_run.id)
    except Exception:
        log.exception("could not read the task runs of %s", flow_run.id)
        tasks = []
    alerts.record(
        alerts.Alert(
            "flow_failed",
            f"flow {flow_.name} failed: {state.message or 'no message'}",
            period=_next(last) if last is not None else None,
            flow=flow_.name,
            task=",".join(tasks) or None,
            details={"flow_run": str(flow_run.id)},
        )
    )


@flow(name="advance", log_prints=True, on_failure=[alert_on_failure])
def advance(
    world: World | None = None,
    paths: flows.Paths | None = None,
    start: str | None = None,
    prefix: str = "",
    trials: int = LIGHTGBM_TRIALS,
    cadence: str = flows.CADENCE,
) -> dict[str, Any]:
    """Move the system one month forward; ``start`` is the first month of an empty clock.

    Without ``world`` or ``start``, both come from the environment (``WorldSettings``).
    """
    settings = WorldSettings()
    world, paths = world or settings.world(), paths or flows.Paths()
    start = start or settings.sim_t0
    with _one_at_a_time():
        last = now()
        month = _month(start) if last is None else _next(last)
        period = f"{month:%Y-%m}"
        log.info("clock: %s -> %s", f"{last:%Y-%m}" if last else "empty", period)
        within_world(month, world)  # before anything is published (D-231)
        publish_task(period, world, paths.landing, history=last is None)
        # The investor decides with the champions of the month before, then the system's
        # month runs (D-123). A subflow: if it fails, so does this, and the clock stays.
        investor = invest_task(period, paths.landing, start)
        summary = flows.monthly(period, paths, prefix, trials, cadence)
        _done(month)
    return {**summary, "investor": investor}


@flow(name="replay", log_prints=True, on_failure=[alert_on_failure])
def replay(
    until: str,
    world: World | None = None,
    paths: flows.Paths | None = None,
    start: str | None = None,
    prefix: str = "",
    trials: int = LIGHTGBM_TRIALS,
    cadence: str = flows.CADENCE,
) -> list[str]:
    """Advance month after month until the clock reaches ``until``; return the months run."""
    end = _month(until)
    # Before any month is lived: a replay past the end would stop half way (D-231).
    within_world(end, world or WorldSettings().world())
    months = []
    while (last := now()) is None or last < end:
        summary = advance(world, paths, start, prefix, trials, cadence)
        months.append(summary["period"])
    log.info("replay: clock at %s", f"{last:%Y-%m}")
    return months


def deployments() -> list[Any]:
    """The deployments the clock serves: ``advance/advance`` (schedule paused) and
    ``replay/replay``, the one the replay of a demo and the build of the photo ask for
    (T43.16)."""
    return [
        advance.to_deployment(name="advance", interval=INTERVAL_SECONDS, paused=True),
        replay.to_deployment(name="replay"),
    ]


def serve() -> None:  # pragma: no cover - runs until stopped; covered by T17.8
    """Serve the deployments of the clock."""
    from prefect import serve as serve_all
    from prefect.deployments.runner import RunnerDeployment

    # It waits for the Prefect server (in ECS the services start at once, E-103); its
    # health check reads only the file this writes (D-222, E-130).
    served = flows.start_serving(lambda: [cast(RunnerDeployment, d) for d in deployments()])
    serve_all(*served)


def main(argv: list[str] | None = None) -> None:  # pragma: no cover - thin command line
    """``python -m credit_risk.simulator.clock serve`` (or ``now``, ``prepare``).

    ``prepare`` checks the hash of the source and keeps its prepared copy where
    ``SIM_CACHE`` says; the workflow aws-data runs it once, on a runner with the memory it
    needs, so the clock in AWS only reads the copy (D-189).
    """
    parser = argparse.ArgumentParser(description="The simulated clock (D-107).")
    parser.add_argument("action", choices=["serve", "now", "prepare"])
    args = parser.parse_args(argv)
    logs.setup()
    if args.action == "serve":
        serve()
    elif args.action == "prepare":
        world = WorldSettings().world()
        prepared = load_prepared(world.source, world.cache, world.source_sha256)
        print(prepared.snapshot)
    else:
        month = now()
        print(f"{month:%Y-%m}" if month else "empty")


if __name__ == "__main__":
    main()
