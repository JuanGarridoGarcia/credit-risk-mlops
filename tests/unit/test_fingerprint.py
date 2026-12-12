"""T68.1 and T68.3: the fingerprint of the system's decisions (D-316), approved by Juan on
2026-12-12. It reads no outcome and no return, so it can be compared before the single
measurement without spending it. T68.2 runs it on a real Postgres (integration)."""

import json
import logging
import re
from pathlib import Path
from typing import Any

import pytest

from credit_risk.simulator import fingerprint
from credit_risk.simulator.fingerprint import PARTS

ROOT = Path(__file__).parents[2]
REHEARSAL = ROOT / "reports" / "business_value" / "rehearsal"
#: The only tables the fingerprint may read: what the system decided.
DECISIONS = {
    "serving.thresholds", "monitoring.business_scores", "serving.predictions",
    "serving.purchases", "monitoring.business",
}  # fmt: skip


def _month(month: str, **changed: Any) -> dict[str, Any]:
    record = {"month": month, **{p: f"{p}-{month}" for p in PARTS}}
    return record | changed


# T68.1
def test_the_fingerprint_reads_only_decisions_with_the_query_of_the_rehearsal() -> None:
    # The query of the rehearsal, byte for byte.
    assert (REHEARSAL / "fingerprint.sql").read_text() == fingerprint.SQL
    # The words of the query itself, without its comments.
    sql = "\n".join(line.split("--")[0] for line in fingerprint.SQL.lower().splitlines())
    # Only the tables of the decisions; no outcome, no return, no money received.
    tables = set(re.findall(r"\b(?:from|join)\s+([a-z_]+\.[a-z_]+)", sql))
    assert tables == DECISIONS
    for never in ("annual_return", "outcome", "loan_status", "total_rec", "recover",
                  "last_pymnt", "invested", "shortfall", "matured"):  # fmt: skip
        assert never not in sql, never
    # The oracle knows the outcomes: its row is left out.
    assert "investor <> 'oracle'" in sql
    # The rehearsal's fingerprint: one record a month, 2014-02 to 2018-10, with exactly
    # the parts of the module and nothing else.
    assert ROOT / fingerprint.REFERENCE == REHEARSAL / "fingerprint-local-2018-10.json"
    reference = json.loads((ROOT / fingerprint.REFERENCE).read_text())
    months = [m["month"] for m in reference]
    assert months[0] == "2014-02-01"
    assert months[-1] == "2018-10-01"
    assert len(months) == len(set(months)) == 57
    assert all(set(m) == {"month", *PARTS} for m in reference)


# T68.3
def test_the_comparison_names_the_first_month_and_the_parts_that_differ(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    reference = [_month("2014-02-01"), _month("2014-03-01"), _month("2014-04-01")]
    same = fingerprint.compare(reference, [dict(m) for m in reference])
    assert same["identical"]
    assert (same["months"], same["first"], same["differences"]) == (3, None, [])
    assert fingerprint.summary(same) == "fingerprint: identical to the rehearsal over 3 months"

    found = [
        _month("2014-02-01"),
        _month("2014-03-01", purchases="other", bought=7),
        _month("2014-04-01", scores="other"),
    ]
    differs = fingerprint.compare(reference, found)
    assert not differs["identical"]
    assert differs["first"] == {"month": "2014-03-01", "parts": ["purchases", "bought"]}
    assert [d["month"] for d in differs["differences"]] == ["2014-03-01", "2014-04-01"]
    assert fingerprint.summary(differs) == (
        "fingerprint: differs from the rehearsal in 2 of 3 months, first 2014-03-01 in "
        "purchases, bought"
    )

    # A month on one side only differs in every part, on either side.
    shorter = fingerprint.compare(reference, reference[:2])
    assert shorter["missing_in_photo"] == ["2014-04-01"]
    assert shorter["first"] == {"month": "2014-04-01", "parts": list(PARTS)}
    longer = fingerprint.compare(reference, [*reference, _month("2014-05-01")])
    assert longer["missing_in_reference"] == ["2014-05-01"]
    assert not longer["identical"]

    # What the workflow keeps, and its exit code: 0 when identical, 1 when not.
    path = tmp_path / "reference.json"
    path.write_text(json.dumps(reference))
    with caplog.at_level(logging.INFO, logger=fingerprint.__name__):
        assert fingerprint.record(list(reference), path, tmp_path / "same") == 0
        assert fingerprint.record(found, path, tmp_path / "differs") == 1
    assert json.loads((tmp_path / "differs" / fingerprint.FOUND).read_text()) == found
    kept = json.loads((tmp_path / "differs" / fingerprint.COMPARISON).read_text())
    assert kept == differs
    lines = [r.getMessage() for r in caplog.records]
    assert lines == [fingerprint.summary(same), fingerprint.summary(differs)]
    assert [r.levelname for r in caplog.records] == ["INFO", "ERROR"]
