"""T68.2: the fingerprint of the system's decisions on a real, migrated Postgres (D-316),
approved by Juan on 2026-12-12. A made-up system of two months: one record a month with
its five parts, and a single purchase changed changes only the purchases of its month."""

import json
import uuid
from datetime import date

import pytest
from psycopg import Connection as PgConnection

from credit_risk.simulator import fingerprint
from credit_risk.simulator.business_value import INVESTOR

pytestmark = pytest.mark.integration

VERSIONS = ("pd-1", "lgd-1", "1")
MONTHS = (date(2014, 2, 1), date(2014, 3, 1))
HASHES = ("thresholds", "scores", "predictions", "purchases", "business")


@pytest.fixture
def fdb(db: PgConnection) -> PgConnection:
    """The migrated database with the tables of the decisions emptied too."""
    db.execute(
        "TRUNCATE serving.purchases, serving.predictions, serving.requests, serving.thresholds,"
        " monitoring.business, monitoring.business_scores"
    )
    return db


def _request(conn: PgConnection, endpoint: str) -> uuid.UUID:
    request = uuid.uuid4()
    conn.execute(
        "INSERT INTO serving.requests (request_id, endpoint, status, latency_ms, api_version)"
        " VALUES (%s, %s, 200, 1, 'test')",
        (request, endpoint),
    )
    return request


def _month(conn: PgConnection, month: date, first: int) -> None:
    """A month of the made-up system: its thresholds, scores, predictions, purchases, K."""
    for investor, threshold in (("model", 0.05), ("grade", 0.04), ("random", 0.5)):
        conn.execute(
            "INSERT INTO serving.thresholds (month, investor, pd_version, lgd_version,"
            " rule_version, threshold, k, eligible) VALUES (%s, %s, %s, %s, %s, %s, 2, 3)",
            (month, investor, *VERSIONS, threshold),
        )
    request = _request(conn, "/predict")
    for loan_id in range(first, first + 3):
        conn.execute(
            "INSERT INTO monitoring.business_scores"
            " (month, loan_id, pd_version, lgd_version, rule_version, model, grade, random)"
            " VALUES (%s, %s, %s, %s, %s, %s, 0.04, 0.5)",
            (month, loan_id, *VERSIONS, 0.01 * (loan_id - first + 4)),
        )
        row = conn.execute(
            """
            INSERT INTO serving.predictions
                (request_id, loan_id, listed, pd_version, lgd_version, rule_version, api_version,
                 covered, pd, lgd, ead, expected_loss, el_rate, expected_return, minimum,
                 passes, contributions, features, request)
            VALUES (%s, %s, %s, %s, %s, %s, 'test', true, 0.05, 0.8, 10000, 400, 0.04, %s,
                    0.05, %s, '{}', %s, '{}')
            RETURNING prediction_id
            """,
            (request, loan_id, month, *VERSIONS, 0.01 * (loan_id - first + 4),
             loan_id - first >= 1, json.dumps({"term": 36})),
        ).fetchone()  # fmt: skip
        assert row is not None
        if loan_id - first >= 1:
            conn.execute(
                "INSERT INTO serving.purchases"
                " (request_id, client, order_id, prediction_id, loan_id, amount, policy)"
                " VALUES (%s, %s, %s, %s, %s, 25, 'passes')",
                (_request(conn, "/purchases"), INVESTOR, f"order-{loan_id}", int(row[0]),
                 loan_id),
            )  # fmt: skip
    for investor in ("random", "grade", "model", "oracle"):
        conn.execute(
            "INSERT INTO monitoring.business (cohort, investor, k, notes, invested, shortfall,"
            " matured, annual_return, pd_version, lgd_version, rule_version)"
            " VALUES (%s, %s, 2, 2, 50, 0, true, 0.05, %s, %s, %s)",
            (month, investor, *VERSIONS),
        )


# T68.2
def test_the_fingerprint_of_a_made_up_system_changes_only_where_a_decision_changed(
    fdb: PgConnection,
) -> None:
    for i, month in enumerate(MONTHS):
        _month(fdb, month, 100 * (i + 1))
    before = fingerprint.take(fdb)
    assert [m["month"] for m in before] == [m.isoformat() for m in MONTHS]
    for record in before:
        assert all(isinstance(record[p], str) and len(record[p]) == 32 for p in HASHES)
        assert (record["scored"], record["predicted"], record["bought"]) == (3, 3, 2)
    # Taken twice, the same.
    assert fingerprint.take(fdb) == before

    # An outcome that arrives changes nothing: the return and the oracle are not read.
    fdb.execute("UPDATE monitoring.business SET annual_return = -0.5")
    fdb.execute("UPDATE monitoring.business SET notes = 0 WHERE investor = 'oracle'")
    assert fingerprint.take(fdb) == before

    # A single purchase of the second month, for another amount: only its purchases.
    fdb.execute("UPDATE serving.purchases SET amount = 50 WHERE loan_id = 202")
    after = fingerprint.take(fdb)
    comparison = fingerprint.compare(before, after)
    assert comparison["differences"] == [{"month": "2014-03-01", "parts": ["purchases"]}]
