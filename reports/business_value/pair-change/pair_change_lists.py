"""Decisions only (D-317): no outcome, no return. For every month m from 2015-02 to 2018-10
whose champion pair is not that of the month before, the scores of the month before
rescored with the pair that served m, exactly as the system's threshold task does
(thresholds.month_scores). Writes one Parquet file per such month: id, model, grade,
random (null where the pair does not cover the loan), and summary.json. Checks, before
and after writing, that aim 1.0 gives back the threshold the system stored for m and that
the count is its ``eligible``; stops at the first that does not. Read-only: the
transaction is rolled back.

Run with the rehearsal's environment (Postgres, MLflow) and PREFIX set to its prefix:
    PREFIX=... uv run --frozen python pair_change_lists.py OUT_DIR
"""

import json
import os
import sys
from datetime import date
from pathlib import Path

import numpy as np
import polars as pl
import psycopg

from credit_risk import buy_rule, registry
from credit_risk.api.scoring import Champions
from credit_risk.business import previous
from credit_risk.settings import Settings
from credit_risk.thresholds import INVESTORS, month_scores, next_month
from credit_risk.value import threshold

PREFIX = os.environ.get("PREFIX", "")
FIRST, LAST = date(2015, 2, 1), date(2018, 10, 1)
out_dir = Path(sys.argv[1])
out_dir.mkdir(parents=True, exist_ok=True)


def pair(conn: psycopg.Connection, month: date) -> tuple[str, str, str]:
    found = conn.execute(
        "SELECT DISTINCT pd_version, lgd_version, rule_version"
        " FROM monitoring.business_scores WHERE month = %s",
        (month,),
    ).fetchall()
    if len(found) != 1:
        raise SystemExit(f"{month}: {len(found)} pairs in monitoring.business_scores")
    return tuple(str(v) for v in found[0])  # type: ignore[return-value]


summary = []
with psycopg.connect(Settings().postgres_conninfo()) as conn:
    conn.execute("SET TRANSACTION READ ONLY")
    month = FIRST
    while month <= LAST:
        pd_v, lgd_v, rule_v = pair(conn, month)
        if (pd_v, lgd_v, rule_v) == pair(conn, previous(month)):
            month = next_month(month)
            continue
        found = Champions(
            registry.load(f"{PREFIX}pd", pd_v),
            registry.load(f"{PREFIX}lgd", lgd_v),
            pd_v,
            lgd_v,
            buy_rule.load(f"{PREFIX}{buy_rule.NAME}", rule_v),
            rule_v,
        )
        scored, _ = month_scores(conn, previous(month), found)
        scored = scored.select("id", *INVESTORS).sort("id")
        stored = {
            i: (float(t), int(k), int(e))
            for i, t, k, e in conn.execute(
                "SELECT investor, threshold, k, eligible FROM serving.thresholds"
                " WHERE month = %s AND pd_version = %s AND lgd_version = %s"
                " AND rule_version = %s",
                (month, pd_v, lgd_v, rule_v),
            )
        }
        before, served = previous(month).isoformat()[:7], month.isoformat()[:7]
        path = out_dir / f"scores-{before}-pair-of-{served}.parquet"
        scored.write_parquet(path)
        back = pl.read_parquet(path)
        for investor in INVESTORS:
            cut, k, eligible = stored[investor]
            for frame in (scored, back):
                values = frame[investor].drop_nulls().to_numpy().astype(np.float64)
                if threshold(values, k, 1.0) != cut or len(values) != eligible:
                    raise SystemExit(f"{served} {investor}: not the stored threshold")
            summary.append({"month": month.isoformat(), "investor": investor, "k": k,
                            "eligible": eligible, "stored": cut, "file": path.name,
                            "pair": [pd_v, lgd_v, rule_v]})  # fmt: skip
        month = next_month(month)
    conn.rollback()
(out_dir / "summary.json").write_text(json.dumps(summary, indent=1))
print(json.dumps(summary, indent=1))
