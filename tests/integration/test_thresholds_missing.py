"""T64.8: the API alerts when a month has thresholds, but none for the pair it serves
(D-225, E-121), approved by Juan on 2026-12-14.

A champion changed outside the monthly flow (a rollback, an alias moved by hand) leaves
the month with no threshold for the pair in use: no loan can pass, and the investor buys
nothing. The real store of the API on a migrated Postgres.
"""

from collections.abc import Iterator
from datetime import date
from typing import Any

import psycopg
import pytest
from psycopg.rows import dict_row

from credit_risk.api.store import Store
from credit_risk.settings import Settings

pytestmark = pytest.mark.integration

MONTH = date(2018, 11, 1)
SERVED = ("7", "5", "3")
OTHER = ("6", "5", "3")


@pytest.fixture
def store(settings: Settings, migrated_database: str) -> Iterator[tuple[Store, str]]:
    conninfo = settings.postgres_conninfo().replace(
        f"dbname={settings.postgres_db}", f"dbname={migrated_database}"
    )
    with psycopg.connect(conninfo, autocommit=True) as conn:
        conn.execute("TRUNCATE serving.thresholds")
        conn.execute("DELETE FROM ops.alerts WHERE kind = 'no_threshold'")
    found = Store(conninfo, size=2)
    found.open()
    try:
        yield found, conninfo
    finally:
        found.close()


def _threshold(conninfo: str, month: date, pair: tuple[str, str, str], value: float) -> None:
    with psycopg.connect(conninfo, autocommit=True) as conn:
        conn.execute(
            "INSERT INTO serving.thresholds (month, investor, pd_version, lgd_version,"
            " rule_version, threshold, k, eligible) VALUES (%s, 'model', %s, %s, %s, %s, 10, 50)",
            (month, *pair, value),
        )


def _alerts(conninfo: str) -> list[dict[str, Any]]:
    with psycopg.connect(conninfo, row_factory=dict_row) as conn:
        return conn.execute(
            "SELECT * FROM ops.alerts WHERE kind = 'no_threshold' ORDER BY alert_id"
        ).fetchall()


# T64.8
def test_a_month_with_thresholds_of_another_pair_is_alerted_once(
    store: tuple[Store, str],
) -> None:
    api, conninfo = store
    # A month the flow has not reached, or before the first rule: no threshold at all, as
    # in normal operation. Nothing to alert.
    assert api.threshold(MONTH, *SERVED) is None
    assert _alerts(conninfo) == []
    # The flow wrote the month for the pair before a rollback.
    _threshold(conninfo, MONTH, OTHER, 0.08)
    fresh = Store(conninfo, size=2)
    fresh.open()
    try:
        for _ in range(3):  # several requests, several API processes: one alert
            assert fresh.threshold(MONTH, *SERVED) is None
            assert api.threshold(MONTH, *SERVED) is None
        found = _alerts(conninfo)
        assert len(found) == 1
        alert = found[0]
        assert (alert["severity"], alert["period"], alert["model"]) == ("error", MONTH, "api")
        assert alert["version"] == "7/5/3"
        assert alert["details"] == {"pd": "7", "lgd": "5", "buy_rule": "3"}
        # The pair the thresholds were written for gets its threshold, with no alert.
        assert fresh.threshold(MONTH, *OTHER) == pytest.approx(0.08)
        # Once the thresholds of the served pair exist, they are found and nothing more
        # is alerted.
        _threshold(conninfo, MONTH, SERVED, 0.07)
        assert fresh.threshold(MONTH, *SERVED) == pytest.approx(0.07)
        assert len(_alerts(conninfo)) == 1
    finally:
        fresh.close()
