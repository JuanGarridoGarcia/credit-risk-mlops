"""The task that builds the photo of the system in AWS (D-214 to D-220).

One long session lives the world from T0 (or from a checkpoint, D-220) up to the last
month of the photo, 2018-10 (D-199), and this task drives it from inside AWS. It asks the
clock for one month at a time, through the ``replay`` deployment of the Prefect server,
as the replay of a demo does; between two months nothing runs, so the system can be
photographed as it is (D-200). Once ``every`` seconds of work have passed since the last
photo, it saves a checkpoint under ``checkpoints/`` (D-216, D-217); at the last month it
saves the photo itself under ``golden/`` and checks that it is whole.

It gives up, and fails, when a month does not end within ``month_limit`` seconds: the run
of that month is cancelled on the server, and the workflow that watches this task
destroys everything (D-219). After each month it writes one line, ``PROGRESS``, which the
workflow reads to know that the build moves (T46.18).

The runners of GitHub cannot wait 10 to 20 hours, nor reach the private network where the
system lives: this task can, and it keeps going on its own if they fail (D-214).

``python -m credit_risk.simulator.build --version v<run> --final 2018-10``
"""

import argparse
import logging
import os
import sys
import time
from collections.abc import Callable
from datetime import date
from typing import Any, Final, Protocol, cast

from credit_risk import logs
from credit_risk.simulator import golden

log = logging.getLogger(__name__)

#: A checkpoint once this much work has passed since the last photo (D-216).
EVERY_SECONDS: Final = 90 * 60
#: A month that has not ended after this long is given up (D-219). The workflow that
#: watches gives up a little later (ci.aws.WATCH_MARGIN_SECONDS), so this one speaks first.
MONTH_LIMIT_SECONDS: Final = 120 * 60
#: The lines the build writes as it goes: the workflow reads them from the logs to know
#: that the build moves (T46.18), and how long each month and photo took.
STARTED: Final = "build: starting with {month}, building {version} up to {final}"
PROGRESS: Final = "build: month {month} done in {seconds} s"
SAVING: Final = "build: saving the photo {version}"
PHOTO: Final = "build: photo {version} of {month} saved in {seconds} s"
#: The deployment of the clock that lives the world up to a month (clock.serve).
REPLAY: Final = "replay/replay"


class BuildError(Exception):
    """The build cannot go on: the workflow destroys the session."""


class Months(Protocol):
    """The clock of the system, as the build sees it (the tests give a fake)."""

    def now(self) -> str | None:
        """The last month the system completed (YYYY-MM), or None before the first."""
        ...

    def advance_to(self, month: str, limit: float) -> None:
        """Live up to ``month``; ``BuildError`` if it fails or does not end in ``limit``."""
        ...


def next_month(month: str) -> str:
    """The month after ``month`` (YYYY-MM)."""
    year, number = int(month[:4]), int(month[5:7])
    return f"{year + number // 12}-{number % 12 + 1:02d}"


def build(
    *,
    version: str,
    final: str,
    first: str,
    months: Months,
    photograph: Callable[[str], golden.Manifest],
    whole: Callable[[str], golden.Manifest],
    every: float = EVERY_SECONDS,
    month_limit: float = MONTH_LIMIT_SECONDS,
    clock: Callable[[], float] = time.monotonic,
) -> golden.Manifest:
    """Live month by month from where the clock is up to ``final``, with a checkpoint each
    ``every`` seconds of work, then save the photo ``version`` and return its manifest,
    once it is whole. ``first`` is the month an empty clock starts with (T0)."""
    if not golden.FINAL.fullmatch(version):
        raise BuildError(f"not the name of a photo: {version!r}")
    done = months.now()
    if done is not None and done >= final:
        raise BuildError(f"the clock is at {done}, not before {final}: there is nothing to build")
    # The first month it lives: T0 for an empty clock, else the one after a checkpoint.
    log.info(
        STARTED.format(
            month=first if done is None else next_month(done), version=version, final=final
        )
    )
    last_photo = clock()
    while True:
        month = first if done is None else next_month(done)
        started = clock()
        months.advance_to(month, month_limit)
        done = months.now()
        if done != month:
            raise BuildError(f"the month {month} did not complete: the clock is at {done}")
        log.info(PROGRESS.format(month=month, seconds=round(clock() - started)))
        if month == final:
            break
        if clock() - last_photo >= every:
            _photo(photograph, f"{version}/{month}", month, clock)
            last_photo = clock()
    _photo(photograph, version, final, clock)
    manifest = whole(version)
    if manifest.month != final:
        raise BuildError(f"the photo {version} reaches {manifest.month}, not {final}")
    return manifest


def _photo(
    photograph: Callable[[str], golden.Manifest], name: str, month: str, clock: Callable[[], float]
) -> None:
    log.info(SAVING.format(version=name))
    started = clock()
    manifest = photograph(name)
    if manifest.month != month:
        raise BuildError(f"the photo {name} holds {manifest.month}, not {month}")
    log.info(PHOTO.format(version=name, month=month, seconds=round(clock() - started)))


class PrefectMonths:  # pragma: no cover - against a real server: T46.12 and T46.14
    """The clock of the system through its Prefect server (``PREFECT_API_URL``)."""

    def now(self) -> str | None:
        from credit_risk.simulator import clock

        month: date | None = clock.now()
        return None if month is None else f"{month:%Y-%m}"

    def advance_to(self, month: str, limit: float) -> None:
        advance(month, limit)


def advance(month: str, limit: float, deployment: str = REPLAY) -> Any:
    """Run ``deployment`` up to ``month`` and wait at most ``limit`` seconds; a run still
    going then is cancelled on the server, so nothing lives on without anyone waiting for
    it, and the build fails (D-219). Return the finished run."""
    from prefect import get_client
    from prefect.client.schemas.objects import FlowRun
    from prefect.deployments import run_deployment
    from prefect.states import Cancelling

    # Called from plain code, the function waits and returns the run (not a coroutine).
    run = cast(FlowRun, run_deployment(
        name=deployment, parameters={"until": month}, timeout=limit, as_subflow=False,
        poll_interval=5,
    ))  # fmt: skip
    state = run.state
    if state is None or not state.is_final():
        with get_client(sync_client=True) as client:
            client.set_flow_run_state(run.id, Cancelling(), force=True)
        raise BuildError(
            f"the month {month} did not end within {limit:.0f} s: its run was cancelled"
        )
    if not state.is_completed():
        raise BuildError(f"the run of {month} ended {state.name}: {state.message}")
    return run


def parser() -> argparse.ArgumentParser:
    """The command line of the task, as Terraform runs it (T43.16)."""
    found = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    found.add_argument("--version", required=True)
    found.add_argument("--final", required=True)
    found.add_argument("--every-minutes", type=float, default=EVERY_SECONDS / 60)
    found.add_argument("--month-limit-minutes", type=float, default=MONTH_LIMIT_SECONDS / 60)
    return found


def main(argv: list[str] | None = None) -> int:
    """``python -m credit_risk.simulator.build --version v<run> --final YYYY-MM``.

    Everything else comes from the environment of the task: the session (``DATA_LOCATION``),
    the database, ``PREFECT_API_URL``, ``SIM_T0``, ``DB_STORAGE_GB``, ``CREDIT_RISK_COMMIT``
    and, for a build that resumes, ``RESUMED_FROM`` (D-220).
    """
    from credit_risk.flows import wait_for_prefect
    from credit_risk.simulator.clock import WorldSettings

    args = parser().parse_args(argv)
    # With the time: the watch reads these lines "build: " to know the build lives (E-112).
    logs.setup("%(asctime)s %(levelname)s %(name)s: %(message)s")
    resumed_from = os.environ.get("RESUMED_FROM", "")
    s3, bucket = golden._client(), golden.data_bucket()
    try:
        wait_for_prefect()
        manifest = build(
            version=args.version,
            final=args.final,
            first=WorldSettings().sim_t0,
            months=PrefectMonths(),
            photograph=lambda name: golden.save_here(name, s3=s3, resumed_from=resumed_from),
            whole=lambda name: golden.complete(s3, bucket, name),
            every=args.every_minutes * 60,
            month_limit=args.month_limit_minutes * 60,
        )
    except golden.TooFullError as error:
        print(f"::error::{error}", file=sys.stderr)
        return golden.TOO_FULL
    except (BuildError, golden.GoldenError) as error:
        print(f"::error::{error}", file=sys.stderr)
        return 1
    print(f"build: the photo {manifest.version} of {manifest.month} is whole")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
