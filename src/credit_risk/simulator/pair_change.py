"""The scores of the month before, rescored with a new champion pair (D-318).

The threshold of a month is taken from the scores of the month before as the pair that
serves the month gives them (D-304). When that pair also served the month before, those
scores are in ``monitoring.business_scores``. When the pair changed, the system rescored
the month before inside its threshold task and kept only the threshold. The measurement,
which reads only the system's database, then needs those scores from a file: this module
writes them, on a system whose MLflow still holds the models (the local rehearsal, or the
made-up system of the tests), for each month whose pair changed.

The files hold decisions only: the id of each loan and its three scores, no outcome. Each
is checked before and after it is written: at the aim the system was built with it gives
back exactly the threshold the system stored, and the number of eligible loans.
"""

import argparse
import json
import logging
import os
from collections.abc import Sequence
from datetime import date
from pathlib import Path
from typing import Any, Final

import numpy as np
import polars as pl
import psycopg
from psycopg import Connection

from credit_risk import buy_rule, logs, registry
from credit_risk.api.scoring import Champions
from credit_risk.business import previous
from credit_risk.settings import Settings
from credit_risk.thresholds import INVESTORS, month_scores
from credit_risk.value import threshold

log = logging.getLogger(__name__)

#: Where the files of the photo's months are kept (taken on the local rehearsal, D-318).
LISTS: Final = Path("reports/business_value/pair-change")
SUMMARY: Final = "summary.json"
#: The columns of a file: decisions only (T66.11).
SCHEMA: Final = pl.Schema({"id": pl.Int64(), **{i: pl.Float64() for i in INVESTORS}})

#: The rehearsal and the photo trained their models on different machines and agree to this
#: many decimals, as the fingerprint compares them (D-316, E-205).
DECIMALS: Final = 9
#: A loan closer than this to a threshold taken from a file stops the measurement: twice the
#: most two scores equal to 9 decimals can differ, so no purchase can change side (E-205).
EDGE: Final = 1e-9

Pair = tuple[str, str, str]


class PairChangeError(Exception):
    """Scores of the month before that do not give back what the system stored."""


def file_name(month: date) -> str:
    """The file of ``month``: the scores of the month before with the pair of ``month``."""
    return f"scores-{previous(month):%Y-%m}-pair-of-{month:%Y-%m}.parquet"


def pair_of(conn: Connection[Any], month: date) -> Pair | None:
    """The pair whose scores ``monitoring.business_scores`` holds for ``month``."""
    found = conn.execute(
        "SELECT DISTINCT pd_version, lgd_version, rule_version"
        " FROM monitoring.business_scores WHERE month = %s",
        (month,),
    ).fetchall()
    if len(found) > 1:
        raise PairChangeError(f"{month}: more than one pair in monitoring.business_scores")
    return (str(found[0][0]), str(found[0][1]), str(found[0][2])) if found else None


def changed(conn: Connection[Any], months: Sequence[date]) -> list[date]:
    """The months whose pair did not give the scores of the month before."""
    return [m for m in months if pair_of(conn, previous(m)) != pair_of(conn, m)]


def stored(conn: Connection[Any], month: date, pair: Pair) -> dict[str, tuple[float, int, int]]:
    """Threshold, K and eligible loans the system stored for ``month``, by investor."""
    return {
        str(i): (float(t), int(k), int(e))
        for i, t, k, e in conn.execute(
            "SELECT investor, threshold, k, eligible FROM serving.thresholds"
            " WHERE month = %s AND pd_version = %s AND lgd_version = %s AND rule_version = %s",
            (month, *pair),
        )
    }


def same(a: float, b: float) -> bool:
    """Equal to the decimals the photo and the rehearsal agree on (E-205)."""
    return round(a, DECIMALS) == round(b, DECIMALS)


def gives_back(scores: pl.DataFrame, kept: dict[str, tuple[float, int, int]], aim: float) -> bool:
    """Whether ``scores`` give back, at ``aim``, the stored threshold (to 9 decimals) and the
    eligible count (exactly) of every investor (T66.8)."""
    for investor in INVESTORS:
        cut, k, eligible = kept[investor]
        values = scores[investor].drop_nulls().to_numpy().astype(np.float64)
        if len(values) != eligible or not same(threshold(values, k, aim), cut):
            return False
    return True


def take(
    conn: Connection[Any], months: Sequence[date], prefix: str, out: Path, aim: float
) -> list[dict[str, Any]]:
    """Write the file of every month of ``months`` whose pair changed, and the summary."""
    out.mkdir(parents=True, exist_ok=True)
    summary = []
    for month in changed(conn, months):
        pair = pair_of(conn, month)
        if pair is None:
            raise PairChangeError(f"{month}: no scores in monitoring.business_scores")
        pd_v, lgd_v, rule_v = pair
        found = Champions(
            registry.load(f"{prefix}pd", pd_v), registry.load(f"{prefix}lgd", lgd_v),
            pd_v, lgd_v, buy_rule.load(f"{prefix}{buy_rule.NAME}", rule_v), rule_v,
        )  # fmt: skip
        scored, _ = month_scores(conn, previous(month), found)
        scored = scored.select(list(SCHEMA)).cast(SCHEMA).sort("id")
        kept = stored(conn, month, pair)
        if not gives_back(scored, kept, aim):
            raise PairChangeError(f"{month}: the scores do not give back the stored threshold")
        path = out / file_name(month)
        scored.write_parquet(path)
        if not gives_back(pl.read_parquet(path), kept, aim):
            raise PairChangeError(f"{path}: the file does not give back the stored threshold")
        for investor in INVESTORS:
            cut, k, eligible = kept[investor]
            summary.append({"month": month.isoformat(), "investor": investor, "k": k,
                            "eligible": eligible, "stored": cut, "file": path.name,
                            "pair": list(pair)})  # fmt: skip
        log.info("pair change: %s written (%d loans)", path.name, scored.height)
    (out / SUMMARY).write_text(json.dumps(summary, indent=1) + "\n")
    return summary


def read(month: date, pair: Pair, lists: Path = LISTS) -> pl.DataFrame:
    """The file of ``month``, refused unless the summary names it with ``pair`` and it holds
    exactly the columns of decisions (T66.9)."""
    path = lists / file_name(month)
    summary = lists / SUMMARY
    if not path.exists() or not summary.exists():
        raise PairChangeError(f"{month}: its pair changed and there is no {path}")
    entries = [e for e in json.loads(summary.read_text()) if e["month"] == month.isoformat()]
    if not entries or any(tuple(e["pair"]) != pair or e["file"] != path.name for e in entries):
        raise PairChangeError(f"{path} was not taken with the pair {pair}")
    frame = pl.read_parquet(path)
    if frame.columns != list(SCHEMA):
        raise PairChangeError(f"{path} holds {frame.columns}, not only decisions")
    return frame.cast(SCHEMA)


def main(argv: list[str] | None = None) -> int:  # pragma: no cover - run on the rehearsal
    parser = argparse.ArgumentParser(description="The files of the months whose pair changed.")
    parser.add_argument("out", type=Path)
    parser.add_argument("--first", type=date.fromisoformat, default=date(2015, 2, 1))
    parser.add_argument("--last", type=date.fromisoformat, default=date(2018, 10, 1))
    parser.add_argument("--aim", type=float, required=True, help="the aim the system used")
    args = parser.parse_args(argv)
    logs.setup()
    from credit_risk.simulator.business_value import months_between

    months = months_between(args.first, args.last)
    with psycopg.connect(Settings().postgres_conninfo()) as conn:
        conn.execute("SET TRANSACTION READ ONLY")
        summary = take(conn, months, os.environ.get("PREFIX", ""), args.out, args.aim)
        conn.rollback()
    log.info("pair change: %d months written to %s", len(summary), args.out)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
