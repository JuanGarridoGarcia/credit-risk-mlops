"""T65.6 and T66.7: the tables the business value builds from the database keep the types
of their columns in Postgres, whatever the rows look like (E-107). Approved by Juan on
2026-12-12.

In AWS, on the real data, the third month of the golden state failed: early in a cohort's
life the first hundreds of its loans have no outcome yet, Polars guessed the type of those
columns from the first 100 rows (all null) and could not take the first real amount. These
tests write that shape straight into a migrated Postgres and read it back through the real
SQL, so the types compared are the ones Postgres gives, not the ones the code declares.
"""

import json
import uuid
from datetime import date

import polars as pl
import pytest
from psycopg import Connection as PgConnection

from credit_risk.monitoring import ladder
from credit_risk.simulator import business_value

pytestmark = pytest.mark.integration

VERSIONS = ("pd-1", "lgd-1", "1")
COHORT = date(2014, 1, 1)
DELIVERED = date(2014, 2, 1)
AT = date(2014, 3, 1)  # where the golden state failed: the cohort is two months old
WAITING = 150  # loans in a row without an outcome, more than the 100 rows Polars looks at

#: The type in Polars of each type of Postgres used by these tables.
POLARS = {
    "double precision": pl.Float64, "bigint": pl.Int64, "smallint": pl.Int64,
    "integer": pl.Int64, "date": pl.Date, "text": pl.String, "boolean": pl.Boolean,
}  # fmt: skip

#: Where each column of ``ladder._loans`` comes from; ``None``: a boolean expression.
LOANS = {
    "id": "monitoring.business_scores.loan_id", "model": "monitoring.business_scores.model",
    "grade": "monitoring.business_scores.grade", "random": "monitoring.business_scores.random",
    "int_rate": "clean.listings.int_rate", "term": "clean.listings.term", "resolved": None,
    "funded_amnt": "clean.outcomes.funded_amnt", "total_pymnt": "clean.outcomes.total_pymnt",
    "recoveries": "clean.outcomes.recoveries",
    "collection_recovery_fee": "clean.outcomes.collection_recovery_fee",
    "last_pymnt_d": "clean.outcomes.last_pymnt_d",
}  # fmt: skip

#: Where each column of ``business_value.decisions`` comes from.
DECISIONS = {
    "issue_d": "monitoring.business_scores.month", "id": "monitoring.business_scores.loan_id",
    "model": "monitoring.business_scores.model", "grade": "monitoring.business_scores.grade",
    "random": "monitoring.business_scores.random", "int_rate": "clean.listings.int_rate",
    "term": "clean.listings.term", "pd_version": "monitoring.business_scores.pd_version",
    "lgd_version": "monitoring.business_scores.lgd_version",
    "rule_version": "monitoring.business_scores.rule_version", "bought": None,
}  # fmt: skip


@pytest.fixture
def bdb(db: PgConnection) -> PgConnection:
    """The migrated database with ``serving`` and the business tables emptied too."""
    db.execute(
        "TRUNCATE serving.purchases, serving.predictions, serving.requests, "
        "monitoring.business, monitoring.business_scores"
    )
    return db


def _expected(conn: PgConnection, sources: dict[str, str | None]) -> dict[str, pl.DataType]:
    """The type each column must have, read from Postgres itself."""
    expected: dict[str, pl.DataType] = {}
    for name, source in sources.items():
        if source is None:
            expected[name] = pl.Boolean()
            continue
        schema, table, column = source.split(".")
        row = conn.execute(
            "SELECT data_type FROM information_schema.columns"
            " WHERE table_schema = %s AND table_name = %s AND column_name = %s",
            (schema, table, column),
        ).fetchone()
        assert row is not None, source
        expected[name] = POLARS[row[0]]()
    return expected


def _load(conn: PgConnection, stream: str, period: date) -> int:
    row = conn.execute(
        "INSERT INTO ops.ingest_log (stream, layer, period, status, rows_in_file, rows_loaded)"
        " VALUES (%s, 'clean', %s, 'loaded', 0, 0) RETURNING load_id",
        (stream, period),
    ).fetchone()
    assert row is not None
    return int(row[0])


def _scored(conn: PgConnection, loan_id: int, month: date, term: int = 36) -> None:
    """A loan listed in ``month`` with the three scores of the business value."""
    conn.execute(
        "INSERT INTO clean.listings (period, load_id, id, term, int_rate, grade, issue_d)"
        " VALUES (%s, %s, %s, %s, 0.12, 'B', %s)",
        (month, _load(conn, "listings", month), loan_id, term, month),
    )
    conn.execute(
        "INSERT INTO monitoring.business_scores"
        " (month, loan_id, pd_version, lgd_version, rule_version, model, grade, random)"
        " VALUES (%s, %s, %s, %s, %s, 0.05, 0.04, 0.5)",
        (month, loan_id, *VERSIONS),
    )


def _outcome(conn: PgConnection, loan_id: int, delivered: date) -> None:
    conn.execute(
        "INSERT INTO clean.outcomes (period, load_id, id, loan_status, last_pymnt_d,"
        " funded_amnt, total_pymnt, total_rec_prncp, recoveries, collection_recovery_fee)"
        " VALUES (%s, %s, %s, 'Charged Off', %s, 5600.0, 1200.5, 1000.0, 300.25, 10.0)",
        (delivered, _load(conn, "outcomes", delivered), loan_id, delivered),
    )


def _bought(conn: PgConnection, loan_id: int, listed: date) -> None:
    """The simulated investor bought ``loan_id`` through the API."""
    request = uuid.uuid4()
    conn.execute(
        "INSERT INTO serving.requests (request_id, endpoint, status, latency_ms, api_version)"
        " VALUES (%s, '/predict', 200, 1, 'test')",
        (request,),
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
    purchase = uuid.uuid4()
    conn.execute(
        "INSERT INTO serving.requests (request_id, endpoint, status, latency_ms, api_version)"
        " VALUES (%s, '/purchases', 200, 1, 'test')",
        (purchase,),
    )
    conn.execute(
        "INSERT INTO serving.purchases"
        " (request_id, client, order_id, prediction_id, loan_id, amount, policy)"
        " VALUES (%s, %s, %s, %s, %s, 25, 'passes')",
        (purchase, business_value.INVESTOR, f"order-{loan_id}", int(row[0]), loan_id),
    )


# T65.6
def test_the_loans_of_a_cohort_keep_the_types_of_postgres_whatever_the_outcomes(
    bdb: PgConnection,
) -> None:
    expected = _expected(bdb, LOANS)
    assert len(expected) == 12
    # The shape that failed in AWS: 150 loans without an outcome, then one with it.
    for loan_id in range(1, WAITING + 2):
        _scored(bdb, loan_id, COHORT)
    _outcome(bdb, WAITING + 1, DELIVERED)
    bdb.execute(
        "INSERT INTO monitoring.business (cohort, investor, k, notes, invested, shortfall,"
        " matured, pd_version, lgd_version, rule_version)"
        " VALUES (%s, 'model', 10, 0, 0, 1, false, %s, %s, %s)",
        (COHORT, *VERSIONS),
    )

    shapes = {
        "150 without an outcome, then one with it": (COHORT, AT),
        "no outcome yet": (COHORT, COHORT),  # the outcome arrives after this date
        "an empty cohort": (date(2014, 2, 1), AT),
    }
    for shape, (cohort, at) in shapes.items():
        loans = ladder._loans(bdb, cohort, at)
        assert dict(loans.schema) == expected, shape

    empty = ladder._loans(bdb, date(2014, 2, 1), AT)
    assert empty.height == 0
    waiting = ladder._loans(bdb, COHORT, COHORT)
    assert waiting.height == WAITING + 1
    assert not waiting["resolved"].any()
    assert waiting["funded_amnt"].null_count() == WAITING + 1

    # The values are those in the database.
    loans = ladder._loans(bdb, COHORT, AT)
    assert loans["id"].to_list() == list(range(1, WAITING + 2))
    assert loans["resolved"].to_list() == [False] * WAITING + [True]
    assert loans["funded_amnt"].null_count() == WAITING
    assert loans.row(WAITING, named=True) == {
        "id": WAITING + 1, "model": 0.05, "grade": 0.04, "random": 0.5, "int_rate": 0.12,
        "term": 36, "resolved": True, "funded_amnt": 5600.0, "total_pymnt": 1200.5,
        "recoveries": 300.25, "collection_recovery_fee": 10.0, "last_pymnt_d": DELIVERED,
    }  # fmt: skip

    # The call that failed in AWS: the cohort is not mature yet, nothing is measured.
    assert ladder.mature(bdb, AT) == []
    matured = bdb.execute("SELECT matured FROM monitoring.business").fetchall()
    assert matured == [(False,)]


# T66.7
def test_the_decisions_keep_the_types_of_postgres_whatever_the_months(
    bdb: PgConnection,
) -> None:
    expected = _expected(bdb, DECISIONS)
    assert len(expected) == 11
    empty, not_bought, one_bought = date(2015, 1, 1), date(2015, 2, 1), date(2015, 3, 1)
    for loan_id in (1, 2, 3):
        _scored(bdb, loan_id, not_bought)
    for loan_id in (4, 5):
        _scored(bdb, loan_id, one_bought)
    _bought(bdb, 5, one_bought)

    shapes = {
        "an empty month": [empty],
        "a month with nothing bought": [not_bought],
        "a month with a loan bought": [one_bought],
    }
    for shape, months in shapes.items():
        frame = business_value.decisions(bdb, months)
        assert dict(frame.schema) == expected, shape

    assert business_value.decisions(bdb, [empty]).height == 0
    frame = business_value.decisions(bdb, [empty, not_bought, one_bought])
    assert frame["id"].to_list() == [1, 2, 3, 4, 5]
    assert frame["bought"].to_list() == [False, False, False, False, True]
    assert frame["issue_d"].to_list() == [not_bought] * 3 + [one_bought] * 2
    assert frame.row(4, named=True) == {
        "issue_d": one_bought, "id": 5, "model": 0.05, "grade": 0.04, "random": 0.5,
        "int_rate": 0.12, "term": 36, "pd_version": "pd-1", "lgd_version": "lgd-1",
        "rule_version": "1", "bought": True,
    }  # fmt: skip
