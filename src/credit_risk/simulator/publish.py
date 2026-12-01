"""Publish the deliveries of every month up to a simulated date."""

import json
import logging
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import polars as pl

from credit_risk.contracts import LISTINGS, OUTCOMES, delivery_path
from credit_risk.files import Mirror, is_remote
from credit_risk.simulator import core
from credit_risk.simulator.io import SOURCE_SHA256, read_source, write_delivery

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Prepared:
    """The snapshot with listing and resolution months, ready to slice into deliveries.

    ``loans`` is lazy: slicing a month reads only that month, so publishing does not
    hold the whole snapshot in memory more than once.
    """

    loans: pl.LazyFrame
    snapshot: date
    summary_rows_dropped: int


def prepare(source: pl.DataFrame) -> Prepared:
    """Drop summary rows and add the delivery months of every loan."""
    loans, dropped = core.drop_summary_rows(source)
    snapshot = core.snapshot_month(loans)
    return Prepared(core.add_periods(loans, snapshot).lazy(), snapshot, dropped)


def source_file(source: Path | str) -> Path:
    """A local path to read the source: the path itself, or its copy from S3 (D-194).

    The hash is checked by :func:`read_source` on what was fetched, never trusted.
    """
    if not is_remote(source):
        return Path(source)
    folder, _, name = str(source).rpartition("/")
    mirror = Mirror(folder)
    if not mirror.pull(name):
        raise FileNotFoundError(f"{source} does not exist")
    return mirror.local / name


def load_prepared(
    source_path: Path | str, cache_dir: Path | str, expected_sha256: str = SOURCE_SHA256
) -> Prepared:
    """Prepare the snapshot once and keep it in a cache keyed by the source hash.

    Reading and parsing 2.26 million rows takes most of a run; the cache lets the
    replay publish one month at a time without reading the source again. In S3 the cache
    outlives the task that made it (D-194).
    """
    mirror = Mirror(str(cache_dir))
    name = f"prepared_{expected_sha256[:16]}"
    cache = mirror.local / f"{name}.parquet"
    meta = cache.with_suffix(".json")
    if not (mirror.pull(cache.name) and mirror.pull(meta.name)):
        prepared = prepare(read_source(source_file(source_path), expected_sha256))
        mirror.local.mkdir(parents=True, exist_ok=True)
        prepared.loans.sink_parquet(cache)
        meta.write_text(
            json.dumps(
                {
                    "snapshot": prepared.snapshot.isoformat(),
                    "summary_rows": prepared.summary_rows_dropped,
                }
            )
        )
        mirror.push([cache, meta])
    info = json.loads(meta.read_text())
    return Prepared(
        pl.scan_parquet(cache), date.fromisoformat(info["snapshot"]), info["summary_rows"]
    )


def publish(
    prepared: Prepared, landing: Path, until: date, *, since: date | None = None
) -> list[Path]:
    """Write the deliveries of every month up to ``until`` (inclusive), from ``since`` if given.

    Months after ``until`` are never written: the landing folder only holds what has
    "arrived" by the simulated date. Rewriting a month gives identical bytes. The clock
    passes ``since`` to deliver only the new month (D-107).
    """
    written = []
    for period in core.all_periods(prepared.loans):
        if period > until:
            break
        if since is not None and period < since:
            continue
        for stream, frame in (
            (LISTINGS, core.listings_for(prepared.loans, period)),
            (OUTCOMES, core.outcomes_for(prepared.loans, period)),
        ):
            path = delivery_path(landing, period, stream)
            write_delivery(frame, path)
            written.append(path)
    log.info("published %d files up to %s", len(written), until)
    return written
