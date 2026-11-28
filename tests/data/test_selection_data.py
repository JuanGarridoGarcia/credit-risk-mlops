"""T35.7: the experiment of engineered features on the real training set at T0 (D-159 to
D-164). Approved by Juan on 2026-11-28.

It reads the exam's database (``make exam``, :mod:`tests.data.exam`), as ``make features``
does, and runs the whole experiment with the real number of trials, so it takes long.
The committed report is the result of the first run (``make features``); this test is the
second, which must give the same.
"""

import json
import os
from collections.abc import Iterator
from datetime import date
from typing import Any

import psycopg
import pytest

from credit_risk import selection, snapshot
from credit_risk.monitoring.calibrate import REAL
from credit_risk.settings import Settings
from tests.data import exam

pytestmark = pytest.mark.data

ROOT = exam.ROOT


@pytest.fixture(scope="module")
def conn() -> Iterator[psycopg.Connection[Any]]:
    """The exam's database, past T0; the experiment builds the training set at T0 from it."""
    settings = Settings()
    previous = os.environ.get("POSTGRES_DB")
    try:
        connection = psycopg.connect(exam.conninfo(settings))
    except psycopg.OperationalError as error:
        pytest.fail(f"no exam database ({error}): run 'make exam' first")
    os.environ["POSTGRES_DB"] = exam.NAME
    try:
        with connection:
            yield connection
    finally:
        if previous is None:
            os.environ.pop("POSTGRES_DB", None)
        else:
            os.environ["POSTGRES_DB"] = previous


# T35.7
def test_the_experiment_at_t0_reads_nothing_later_and_its_published_result_is_its_own(
    conn: psycopg.Connection[Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    asked: list[date] = []
    newest: list[Any] = []
    original = snapshot.build_frames

    def spy(connection: Any, cutoff: date) -> Any:
        asked.append(cutoff)
        found = original(connection, cutoff)
        newest.append(found[0]["issue_d"].max())
        return found

    monkeypatch.setattr(snapshot, "build_frames", spy)
    result = selection.at_t0(conn)
    assert asked == [REAL.t0], "only the training set at T0"
    assert newest[0] < REAL.t0, "no loan listed at T0 or later"
    for target in selection.METRICS:
        for step in result[target]["steps"]:
            assert {t["candidate"] for t in step["trials"]} <= set(result["candidates"])

    # The second run, here, gives what the first one committed, and the document shows it.
    found = json.loads(json.dumps(result))
    committed = json.loads((ROOT / selection.REPORT).read_text())
    assert found == committed, "run 'make features' and commit reports/features"
    document = (ROOT / selection.DOCUMENT).read_text()
    assert selection.published(document) == selection.tables(committed), (
        "run 'make features' and commit docs/features.md"
    )
