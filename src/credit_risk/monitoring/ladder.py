"""The business value as the system knows it at its own date (F7b: D-300, D-311, D-314).

Every month, after the monitoring and before any training, :func:`record` writes the
month just invested to ``monitoring.business``: for each investor of the ladder its K,
the notes it bought and its shortfall of K (D-310). The model investor is the simulated
investor itself, read from ``serving.purchases``; the investor by grade and the random
investor are counterfactual, and buy with their own thresholds of ``serving.thresholds``
(D-312) and the same :func:`credit_risk.value.fill` (T65.2). The scores of every eligible
loan land in ``monitoring.business_scores``.

Once a cohort has matured, ``term + 5`` months after it was listed (D-040), its annual
return is measured for the four investors, the oracle included, with the outcomes
delivered up to the month of the system and nothing later (T65.3, T65.4). A loan of the
cohort whose outcome has still not arrived by then is left out of every investor, its
note counted as idle money; the audit found 0.1% of the 36 month loans of 2015 in that
state at the snapshot.

Running a month again changes nothing: rows already written stay (T65.2). This is what
Grafana shows (D-314); the headline of the business value is measured once, outside the
system, by :mod:`credit_risk.business_value` (D-305).
"""

import logging
from datetime import date
from typing import Any, Final

import numpy as np
import polars as pl
from psycopg import Connection

from credit_risk import thresholds
from credit_risk.business import NOTE
from credit_risk.monitoring.store import add_months
from credit_risk.validation.contract import CHARGE_OFF_LAG_MONTHS
from credit_risk.value import (
    GRADE,
    MODEL,
    ORACLE,
    RANDOM,
    Market,
    annual,
    fill,
    monthly_irr,
    note_flows,
    oracle,
    portfolio_flows,
)

log = logging.getLogger(__name__)

#: The client name of the simulated investor's API key (D-118).
INVESTOR: Final = "replayer"
#: The investors with a threshold, in the order they are stored.
COUNTERFACTUAL: Final = (GRADE, RANDOM)


def _cuts(conn: Connection[Any], month: date, versions: tuple[str, str, str]) -> dict[str, Any]:
    rows = conn.execute(
        "SELECT investor, threshold, k FROM serving.thresholds WHERE month = %s"
        " AND pd_version = %s AND lgd_version = %s AND rule_version = %s",
        (month, *versions),
    ).fetchall()
    return {r[0]: (float(r[1]), int(r[2])) for r in rows}


def purchased(conn: Connection[Any], month: date) -> list[int]:
    """The loans listed in ``month`` the simulated investor bought."""
    rows = conn.execute(
        "SELECT DISTINCT p.loan_id FROM serving.purchases AS p"
        " JOIN serving.predictions AS s ON s.prediction_id = p.prediction_id"
        " WHERE p.client = %s AND s.listed = %s ORDER BY p.loan_id",
        (INVESTOR, month),
    ).fetchall()
    return [int(r[0]) for r in rows]


def shortfall(notes: int, k: int) -> float:
    return (k - notes) / k if k else 0.0


def record(conn: Connection[Any], period: date, prefix: str = "") -> dict[str, Any]:
    """Write the month ``period`` and measure the cohorts that matured by it."""
    found = thresholds.champions(prefix)
    written: dict[str, Any] = {"period": period.isoformat(), "recorded": False}
    if found is not None:
        versions = (found.pd_version, found.lgd_version, str(found.rule_version))
        cuts = _cuts(conn, period, versions)
        if set(cuts) == set(thresholds.INVESTORS):
            _record_month(conn, period, found, versions, cuts)
            written["recorded"] = True
    written["matured"] = [c.isoformat() for c in mature(conn, period)]
    return written


def _record_month(
    conn: Connection[Any],
    period: date,
    found: Any,
    versions: tuple[str, str, str],
    cuts: dict[str, Any],
) -> None:
    scored, _ = thresholds.month_scores(conn, period, found)
    eligible = scored.filter(pl.col(MODEL).is_not_null())
    k = cuts[MODEL][1]
    notes = {MODEL: len(purchased(conn, period))}
    for investor in COUNTERFACTUAL:
        month = eligible.select("id", pl.col(investor).alias("score"))
        notes[investor] = fill(month, cuts[investor][0], k).height
    with conn.transaction():
        conn.cursor().executemany(
            "INSERT INTO monitoring.business_scores (month, loan_id, pd_version, lgd_version,"
            " rule_version, model, grade, random) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
            " ON CONFLICT DO NOTHING",
            [(period, i, *versions, m, g, r) for i, m, g, r in eligible.iter_rows()],
        )
        conn.cursor().executemany(
            "INSERT INTO monitoring.business (cohort, investor, k, notes, invested, shortfall,"
            " matured, pd_version, lgd_version, rule_version)"
            " VALUES (%s, %s, %s, %s, %s, %s, false, %s, %s, %s) ON CONFLICT DO NOTHING",
            [(period, name, k, n, NOTE * n, shortfall(n, k), *versions)
             for name, n in notes.items()],
        )  # fmt: skip
    log.info("business of %s: K %d, notes %s", period, k, notes)


def _pending(conn: Connection[Any]) -> list[tuple[date, tuple[str, str, str], int]]:
    rows = conn.execute(
        "SELECT cohort, pd_version, lgd_version, rule_version, k FROM monitoring.business"
        " WHERE investor = %s AND NOT matured ORDER BY cohort",
        (MODEL,),
    ).fetchall()
    return [(r[0], (r[1], r[2], r[3]), int(r[4])) for r in rows]


def _loans(conn: Connection[Any], cohort: date, at: date) -> pl.DataFrame:
    """The eligible loans of ``cohort``, their scores and what is known of them at ``at``."""
    rows = conn.execute(
        """
        SELECT b.loan_id, b.model, b.grade, b.random, l.int_rate, l.term,
               o.id IS NOT NULL, o.funded_amnt, o.total_pymnt, o.recoveries,
               o.collection_recovery_fee, o.last_pymnt_d
        FROM monitoring.business_scores AS b
        JOIN clean.listings AS l ON l.id = b.loan_id
        LEFT JOIN clean.outcomes AS o ON o.id = b.loan_id AND o.period <= %(at)s::date
        WHERE b.month = %(cohort)s
        ORDER BY b.loan_id
        """,
        {"cohort": cohort, "at": at},
    ).fetchall()
    # The types are given, never guessed from the first rows: early in a cohort's life
    # hundreds of loans in a row have no outcome yet, all null (E-107).
    schema = {
        "id": pl.Int64, MODEL: pl.Float64, GRADE: pl.Float64, RANDOM: pl.Float64,
        "int_rate": pl.Float64, "term": pl.Int64, "resolved": pl.Boolean,
        "funded_amnt": pl.Float64, "total_pymnt": pl.Float64, "recoveries": pl.Float64,
        "collection_recovery_fee": pl.Float64, "last_pymnt_d": pl.Date,
    }  # fmt: skip
    return pl.DataFrame(rows, schema=schema, orient="row")


def matured(cohort: date, terms: list[int], at: date) -> bool:
    """Whether every loan of the cohort is ``term + 5`` months old at ``at`` (D-040)."""
    return bool(terms) and add_months(cohort, max(terms) + CHARGE_OFF_LAG_MONTHS) <= at


def mature(conn: Connection[Any], at: date) -> list[date]:
    """Measure the annual return of every cohort that matured by ``at``; return them."""
    done = []
    for cohort, versions, k in _pending(conn):
        loans = _loans(conn, cohort, at)
        if not matured(cohort, [int(t) for t in loans["term"].to_list()], at):
            continue
        rates, oracle_notes = returns(conn, cohort, versions, k, loans)
        with conn.transaction():
            for investor in (MODEL, *COUNTERFACTUAL):
                conn.execute(
                    "UPDATE monitoring.business SET matured = true, annual_return = %s,"
                    " computed_at = now() WHERE cohort = %s AND investor = %s AND NOT matured",
                    (rates[investor], cohort, investor),
                )
            conn.execute(
                "INSERT INTO monitoring.business (cohort, investor, k, notes, invested,"
                " shortfall, matured, annual_return, pd_version, lgd_version, rule_version)"
                " VALUES (%s, %s, %s, %s, %s, %s, true, %s, %s, %s, %s) ON CONFLICT DO NOTHING",
                (cohort, ORACLE, k, oracle_notes, NOTE * oracle_notes,
                 shortfall(oracle_notes, k), rates[ORACLE], *versions),
            )  # fmt: skip
        log.info("business of cohort %s matured at %s: %s", cohort, at, rates)
        done.append(cohort)
    return done


def returns(
    conn: Connection[Any],
    cohort: date,
    versions: tuple[str, str, str],
    k: int,
    loans: pl.DataFrame,
) -> tuple[dict[str, float], int]:
    """The annual return of each investor's notes of ``cohort`` with its idle money, and
    how many notes the oracle bought."""
    known = loans.filter(pl.col("resolved"))
    flows = {
        int(r["id"]): note_flows(
            issue_d=cohort, int_rate=r["int_rate"], term=int(r["term"]),
            funded_amnt=r["funded_amnt"], total_pymnt=r["total_pymnt"],
            recoveries=r["recoveries"] or 0.0,
            collection_recovery_fee=r["collection_recovery_fee"] or 0.0,
            last_pymnt_d=r["last_pymnt_d"],
        )
        for r in known.iter_rows(named=True)
    }  # fmt: skip
    realised = [annual(monthly_irr(portfolio_flows([flows[i]], {}))) for i in flows]
    frame = known.select("id", MODEL, GRADE, RANDOM).with_columns(
        issue_d=pl.lit(cohort), **{ORACLE: pl.Series(realised, dtype=pl.Float64)}
    )
    market = Market(frame, flows, [cohort], {cohort: k})
    cuts = _cuts(conn, cohort, versions)
    # Each investor decides on every eligible loan, as it did that month; only then are the
    # notes whose outcome is not known left out (counted as idle money).
    bought = {}
    for name in COUNTERFACTUAL:
        month = loans.select("id", pl.col(name).alias("score"))
        decided = fill(month, cuts[name][0], k)["id"].to_list()
        bought[name] = market.holding(decided, name)
    bought[MODEL] = market.holding(purchased(conn, cohort), MODEL)
    bought[ORACLE] = oracle(market.scored(ORACLE), [cohort], {cohort: k})
    rates = {name: float(market.rate(b)) for name, b in bought.items()}
    if any(np.isnan(v) for v in rates.values()):
        raise ValueError(f"cohort {cohort}: an annual return is not a number: {rates}")
    return rates, bought[ORACLE].height
