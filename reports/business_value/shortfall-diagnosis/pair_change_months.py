"""Counts only (D-310): no outcome, no return. For the two window months whose champion
pair changed (2015-02, 2015-08), the exact threshold each aim would have given: the month
before rescored with the pair that served the month, as the system's task does
(thresholds.month_scores + value.threshold), and the notes each investor would have bought
(loans of the month at or above it, at most K). Checks that aim 1.0 gives the stored
threshold. Read-only: the transaction is rolled back.

Run with the rehearsal's environment (Postgres, MLflow) and PREFIX set to its prefix:
    PREFIX=... uv run --frozen python pair_change_months.py > pair_change_months.json
"""

import json
import os
from datetime import date

import psycopg

from credit_risk import buy_rule, registry
from credit_risk.api.scoring import Champions
from credit_risk.business import previous
from credit_risk.settings import Settings
from credit_risk.thresholds import INVESTORS, month_scores
from credit_risk.value import threshold

AIMS = (1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.75, 2.0)
PREFIX = os.environ.get("PREFIX", "")

out = []
with psycopg.connect(Settings().postgres_conninfo()) as conn:
    conn.execute("SET TRANSACTION READ ONLY")
    for month in (date(2015, 2, 1), date(2015, 8, 1)):
        pd_v, lgd_v, rule_v = conn.execute(
            "SELECT DISTINCT pd_version, lgd_version, rule_version"
            " FROM monitoring.business_scores WHERE month = %s",
            (month,),
        ).fetchone()
        found = Champions(
            registry.load(f"{PREFIX}pd", pd_v),
            registry.load(f"{PREFIX}lgd", lgd_v),
            pd_v,
            lgd_v,
            buy_rule.load(f"{PREFIX}{buy_rule.NAME}", rule_v),
            rule_v,
        )
        scored, _ = month_scores(conn, previous(month), found)
        stored = {
            i: (t, k)
            for i, t, k in conn.execute(
                "SELECT investor, threshold, k FROM serving.thresholds WHERE month = %s"
                " AND pd_version = %s AND lgd_version = %s AND rule_version = %s",
                (month, pd_v, lgd_v, rule_v),
            )
        }
        for investor in INVESTORS:
            prev = scored[investor].drop_nulls().to_numpy()
            current = [
                r[0]
                for r in conn.execute(
                    f"SELECT {investor} FROM monitoring.business_scores WHERE month = %s",  # noqa: S608
                    (month,),
                )
            ]
            cut0, k = stored[investor]
            for aim in AIMS:
                cut = threshold(prev, k, aim)
                out.append(
                    {
                        "month": month.isoformat(),
                        "investor": investor,
                        "aim": aim,
                        "k": k,
                        "stored": cut0,
                        "cut": cut,
                        "bought": min(k, sum(1 for s in current if s >= cut)),
                    }
                )
    conn.rollback()
print(json.dumps(out, indent=1))
