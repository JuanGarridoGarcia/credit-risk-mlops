"""T36.8: the exam 2014 to 2018 again, with the trigger and the level of the PD (D-165 to
D-172). Approved by Juan on 2026-11-28.

It reads the databases that ``make exam`` (before 6.3) and ``make exam-level`` (with 6.3)
leave; the comparison committed is the one ``make exam-level-report`` wrote from them,
and this test, run again, must find the same.
"""

import json
import os
from collections.abc import Iterator
from typing import Any

import mlflow
import pytest

from credit_risk.settings import Settings
from tests.data import exam, level_report

pytestmark = pytest.mark.data


@pytest.fixture(scope="module")
def conns() -> Iterator[dict[str, Any]]:
    mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", "http://localhost:5000"))
    try:
        found = level_report.connect_both(Settings())
    except Exception as error:  # noqa: BLE001 (any reason the two exams are not there)
        pytest.fail(f"no exam databases ({error}): run 'make exam' and 'make exam-level'")
    try:
        yield found
    finally:
        for conn in found.values():
            conn.close()


# T36.8
def test_the_exam_with_the_trigger_closes_a_cycle_and_its_comparison_is_published(
    conns: dict[str, Any],
) -> None:
    result = json.loads(json.dumps(level_report.comparison(conns)))

    # At least one whole cycle: an outcome alert out of the calendar, the retraining it
    # started and the decision on the PD recorded in the same month.
    assert result["cycles"], "no month out of the calendar retrained on an outcome alert"
    assert any(cycle["decisions"] for cycle in result["cycles"])
    for cycle in result["cycles"]:
        assert int(cycle["month"][5:]) not in level_report.QUARTER
        assert set(cycle["alerts"]) <= {"early_warning", "performance_drop"}
    assert result["triggers"]["retrained"] == len(result["cycles"])
    # Every level version has its decision on record (D-171).
    assert all(r["decision"] in ("promoted", "rejected") for r in result["levels"])
    # Both exams cover the same cohorts.
    for part in ("early_warning", "matured"):
        assert set(result[part]["before"]) == set(result[part]["after"]), part

    committed = json.loads((exam.ROOT / level_report.REPORT).read_text())
    assert result == committed, "run 'make exam-level-report' and commit reports/level"
    document = (exam.ROOT / level_report.DOCUMENT).read_text()
    assert level_report.published(document) == level_report.tables(committed), (
        "run 'make exam-level-report' and commit docs/level.md"
    )
