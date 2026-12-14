"""T66.13, T66.14 and T66.15: the checks of the measurement on a migrated Postgres. Approved by Juan
on 2026-12-14.

The third run on the photo passed every check of the holdout and then failed in the months
after it (E-207): from 2016 the system buys loans of 60 months too, and the check of its
purchases looked at the 36 month loans only. T66.13 checks the purchases on both terms;
T66.14 runs every check, of the holdout and of the months after it, before any outcome.
T66.15 runs the months after the holdout to their returns, which no test did before.
"""

import json
import uuid
from datetime import date
from pathlib import Path

import numpy as np
import polars as pl
import pytest
from psycopg import Connection as PgConnection

from credit_risk import value
from credit_risk.contracts import LISTING_COLUMNS, OUTCOME_ONLY_COLUMNS
from credit_risk.simulator import business_value, pair_change, publish, synthetic
from credit_risk.simulator.rows import month_text

pytestmark = pytest.mark.integration

OLD = ("pd-1", "lgd-1", "1")
NEW = ("pd-2", "lgd-2", "2")
M0, M1, M2, M3 = date(2016, 1, 1), date(2016, 2, 1), date(2016, 3, 1), date(2016, 4, 1)
K = 2

#: (id, term, model, grade, random) of the eligible loans of a month.
Row = tuple[int, int, float, float, float]


@pytest.fixture
def bdb(db: PgConnection) -> PgConnection:
    """The migrated database with the tables of the business value emptied too."""
    db.execute(
        "TRUNCATE serving.purchases, serving.predictions, serving.requests, "
        "serving.thresholds, monitoring.business, monitoring.business_scores"
    )
    return db


def _month(conn: PgConnection, month: date, pair: tuple[str, str, str], rows: list[Row]) -> None:
    """The listings of ``month`` and their business scores under ``pair``."""
    for loan_id, term, model, grade, chance in rows:
        load = conn.execute(
            "INSERT INTO ops.ingest_log (stream, layer, period, status, rows_in_file,"
            " rows_loaded) VALUES ('listings', 'clean', %s, 'loaded', 0, 0) RETURNING load_id",
            (month,),
        ).fetchone()
        assert load is not None
        conn.execute(
            "INSERT INTO clean.listings (period, load_id, id, term, int_rate, grade, issue_d)"
            " VALUES (%s, %s, %s, %s, 0.12, 'B', %s)",
            (month, load[0], loan_id, term, month),
        )
        conn.execute(
            "INSERT INTO monitoring.business_scores (month, loan_id, pd_version, lgd_version,"
            " rule_version, model, grade, random) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (month, loan_id, *pair, model, grade, chance),
        )


def _thresholds(conn: PgConnection, month: date, pair: tuple[str, str, str],
                before: list[Row]) -> float:  # fmt: skip
    """What the system stored for ``month`` (aim K), from every loan of the month before,
    both terms; returns the model's threshold."""
    for i, investor in enumerate(("model", "grade", "random"), start=2):
        values = np.array([r[i] for r in before], dtype=np.float64)
        conn.execute(
            "INSERT INTO serving.thresholds (month, investor, pd_version, lgd_version,"
            " rule_version, threshold, k, eligible) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (month, investor, *pair, value.threshold(values, K, 1.0), K, len(values)),
        )
    return value.threshold(np.array([r[2] for r in before], dtype=np.float64), K, 1.0)


def _bought(conn: PgConnection, loan_id: int, listed: date) -> None:
    """The simulated investor bought ``loan_id`` through the API."""
    request, purchase = uuid.uuid4(), uuid.uuid4()
    conn.execute(
        "INSERT INTO serving.requests (request_id, endpoint, status, latency_ms, api_version)"
        " VALUES (%s, '/predict', 200, 1, 'test'), (%s, '/purchases', 200, 1, 'test')",
        (request, purchase),
    )
    row = conn.execute(
        """
        INSERT INTO serving.predictions
            (request_id, loan_id, listed, pd_version, lgd_version, api_version, covered,
             pd, lgd, ead, expected_loss, el_rate, contributions, features, request)
        VALUES (%s, %s, %s, 'pd-1', 'lgd-1', 'test', true, 0.05, 0.8, 10000, 400, 0.04,
                '{}', %s, '{}')
        RETURNING prediction_id
        """,
        (request, loan_id, listed, json.dumps({"term": 36, "grade": "B"})),
    ).fetchone()
    assert row is not None
    conn.execute(
        "INSERT INTO serving.purchases"
        " (request_id, client, order_id, prediction_id, loan_id, amount, policy)"
        " VALUES (%s, %s, %s, %s, %s, 25, 'passes')",
        (purchase, business_value.INVESTOR, f"order-{loan_id}", int(row[0]), loan_id),
    )


def _as_the_system(conn: PgConnection, month: date, rows: list[Row], cut: float) -> list[int]:
    """Buy as the system: the loans of both terms at or above ``cut``, in id order, K."""
    ids = [r[0] for r in sorted(rows) if r[2] >= cut][:K]
    for loan_id in ids:
        _bought(conn, loan_id, month)
    return ids


BEFORE: list[Row] = [(1, 36, 0.6, 0.05, 0.3), (2, 60, 0.5, 0.06, 0.6), (3, 36, 0.4, 0.04, 0.9),
                     (4, 36, 0.2, 0.03, 0.1)]  # fmt: skip
MONTH: list[Row] = [(100, 36, 0.9, 0.07, 0.2), (101, 60, 0.8, 0.06, 0.4),
                    (102, 36, 0.7, 0.05, 0.8), (103, 36, 0.1, 0.02, 0.5)]  # fmt: skip


# T66.13
def test_the_purchases_of_the_system_are_checked_on_both_terms(bdb: PgConnection) -> None:
    _month(bdb, M0, OLD, BEFORE)
    _month(bdb, M1, OLD, MONTH)
    cut = _thresholds(bdb, M1, OLD, BEFORE)
    assert cut == 0.5  # the 2nd best of the month before, a 60 month loan included
    assert _as_the_system(bdb, M1, MONTH, cut) == [100, 101]  # 101 is of 60 months

    business_value.check_purchases(bdb, [M1])  # the 36 month loans alone would not match
    # The investors of the measurement still decide among the 36 month loans only.
    loans = business_value.decisions(bdb, [M1])
    assert loans["id"].to_list() == [100, 102, 103]
    found = business_value.prepare(bdb, [M1], photo=1.0)
    assert found is not None
    for ids in business_value.decide(found.loans, found.cut, found.k).values():
        assert set(ids) <= {100, 102, 103}

    # A purchase the thresholds do not give back is still found.
    bdb.execute("DELETE FROM serving.purchases WHERE loan_id = 101")
    _bought(bdb, 102, M1)
    with pytest.raises(ValueError, match="do not give back what it bought"):
        business_value.check_purchases(bdb, [M1])


# T66.14
def test_every_check_runs_for_every_month_before_any_outcome(
    bdb: PgConnection, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def never(*_: object) -> object:
        raise AssertionError("an outcome was read")

    monkeypatch.setattr(business_value, "final_outcomes", never)
    later_rows: list[Row] = [(200, 36, 0.95, 0.07, 0.7), (201, 36, 0.3, 0.05, 0.2)]
    _month(bdb, M0, OLD, BEFORE)
    _month(bdb, M1, OLD, MONTH)
    _month(bdb, M2, OLD, later_rows)
    _as_the_system(bdb, M1, MONTH, _thresholds(bdb, M1, OLD, BEFORE))
    _as_the_system(bdb, M2, later_rows, _thresholds(bdb, M2, OLD, MONTH))
    lists = tmp_path / "lists"

    # The holdout and the month after it pass every check, and no outcome is read.
    found, after, check = business_value.checks(bdb, [M1], [M2], photo=1.0, lists=lists)
    assert found.loans["id"].to_list() == [100, 102, 103]
    assert after is not None
    assert after.loans["id"].to_list() == [200, 201]
    assert set(check.mean) == {"model", "grade", "random"}

    # A month after the holdout that fails a check (its pair changed and there is no file)
    # stops the measurement before any outcome of the holdout is read.
    new_rows: list[Row] = [(300, 36, 0.5, 0.04, 0.3)]
    _month(bdb, M3, NEW, new_rows)
    _thresholds(bdb, M3, NEW, later_rows)
    with pytest.raises(pair_change.PairChangeError, match="no "):
        business_value.checks(bdb, [M1], [M2, M3], photo=1.0, lists=lists)
    monkeypatch.setattr(value, "MAX_SHORTFALL", 1.0)
    monkeypatch.setattr(value, "MAX_INVESTED_GAP", float("inf"))
    with pytest.raises(pair_change.PairChangeError):
        business_value.measure(bdb, None, resamples=2, window=[M1], later=[M2, M3],  # type: ignore[arg-type]
                               photo=1.0, lists=lists)  # fmt: skip


# T66.15
def test_the_months_after_the_holdout_get_the_returns_the_value_functions_give(
    bdb: PgConnection, tmp_path: Path
) -> None:
    # The final file of the made-up world, prepared as the measurement reads it: some loans
    # of these months are paid or charged off, others still running at the snapshot.
    source = pl.DataFrame(
        synthetic.source_rows(0),
        schema=dict.fromkeys([*LISTING_COLUMNS, *OUTCOME_ONLY_COLUMNS], pl.String),
    )
    prepared = publish.prepare(source).loans
    before, holdout, after_month, empty = (date(2009, m, 1) for m in (1, 2, 3, 4))
    rng = np.random.default_rng(7)

    def rows(month: date) -> list[Row]:
        ids = source.filter(pl.col("issue_d") == month_text(month))["id"].cast(pl.Int64)
        out: list[Row] = []
        for i in ids:
            model, grade, chance = (round(float(x), 3) for x in rng.random(3))
            out.append((int(i), 36, model, grade, chance))
        return out

    old, now, later_rows = rows(before), rows(holdout), rows(after_month)
    _month(bdb, before, OLD, old)
    _month(bdb, holdout, OLD, now)
    _month(bdb, after_month, OLD, later_rows)
    _as_the_system(bdb, holdout, now, _thresholds(bdb, holdout, OLD, old))
    _as_the_system(bdb, after_month, later_rows, _thresholds(bdb, after_month, OLD, now))

    # A holdout month the system has no thresholds for stops before any outcome.
    with pytest.raises(ValueError, match="no thresholds"):
        business_value.checks(bdb, [empty], [], photo=1.0, lists=tmp_path)

    _, after, _ = business_value.checks(bdb, [holdout], [after_month, empty], photo=1.0,
                                        lists=tmp_path)  # fmt: skip
    out = business_value.observed(prepared, after, [after_month, empty])

    # By the value functions directly: each investor's threshold at 1.4 x K from every loan
    # of the month before, the first K loans at or above it in id order, the loans with a
    # known outcome as notes, the rest of the K notes as idle money (D-314, D-318).
    outcomes = business_value.final_outcomes(prepared, [r[0] for r in later_rows])
    known = {int(r["id"]): r for r in outcomes.iter_rows(named=True)}
    running = [r[0] for r in later_rows if r[0] not in known]
    assert running, "the made-up month must have loans still running at the snapshot"
    for i, name in enumerate(("model", "grade", "random"), start=2):
        cut = value.threshold(np.array([r[i] for r in now]), K, value.AIM)
        bought = [r[0] for r in sorted(later_rows) if r[i] >= cut][:K]
        notes = [
            value.note_flows(
                issue_d=after_month, int_rate=0.12, term=36, funded_amnt=known[b]["funded_amnt"],
                total_pymnt=known[b]["total_pymnt"], recoveries=known[b]["recoveries"] or 0.0,
                collection_recovery_fee=known[b]["collection_recovery_fee"] or 0.0,
                last_pymnt_d=known[b]["last_pymnt_d"],
            )
            for b in bought
            if b in known
        ]  # fmt: skip
        idle = {value.month_index(after_month): 25.0 * (K - len(notes))}
        expected = value.annual_return(notes, idle) if notes else 0.0
        assert out[name] == {after_month.isoformat(): pytest.approx(expected, abs=1e-9)}
    assert set(out) == {"model", "grade", "random", "unresolved"}
    # The loans still running are left out and counted; a month with no loans is absent.
    assert out["unresolved"] == {after_month.isoformat(): len(running)}
