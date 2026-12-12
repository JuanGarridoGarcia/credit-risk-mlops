"""The fingerprint of the system's decisions (D-316): month by month, a hash of what the
system decided, with no outcome and no return, so it can be compared without spending the
single measurement (D-305).

For each month up to 2018-10: the thresholds of each investor, the scores of the business
value, the predictions (PD, LGD, expected return, passes), the purchases of the simulated
investor, and K and the notes of each investor. Floats are rounded to 9 places.

The query (``sql/fingerprint.sql``) is the one the local rehearsal of 2014-01 to 2018-10
was fingerprinted with, byte for byte (``reports/business_value/rehearsal/``, T68.1). The
workflow
``business-value`` runs it on the system's database of the photo, after the restore and
before the measurement, and compares it with the rehearsal's (T68.4): only when every
month is equal does it measure.

Usage::

    python -m credit_risk.simulator.fingerprint --reference rehearsal.json --out folder
"""

import argparse
import json
import logging
import sys
from collections.abc import Sequence
from importlib.resources import files
from pathlib import Path
from typing import Any, Final

import psycopg
from psycopg import Connection

from credit_risk.settings import Settings

log = logging.getLogger(__name__)

#: What each month holds: the hashes and the counts behind them.
PARTS: Final = (
    "thresholds", "scores", "scored", "predictions", "predicted", "purchases", "bought",
    "business",
)  # fmt: skip
#: The fingerprint of the local rehearsal, committed with its query (D-316).
REFERENCE: Final = Path("reports/business_value/rehearsal/fingerprint-local-2018-10.json")
#: The files the workflow keeps: the photo's fingerprint and the comparison.
FOUND: Final = "fingerprint-photo.json"
COMPARISON: Final = "comparison.json"

#: The query of the rehearsal, unchanged (T68.1), kept with the other queries.
SQL: Final = files("credit_risk.sql").joinpath("fingerprint.sql").read_text()


def take(conn: Connection[Any]) -> list[dict[str, Any]]:
    """The fingerprint of the database ``conn`` reaches: one record per month."""
    row = conn.execute(SQL).fetchone()
    found: list[dict[str, Any]] = (row[0] if row else None) or []
    return [{"month": str(m["month"]), **{p: m.get(p) for p in PARTS}} for m in found]


def compare(reference: Sequence[dict[str, Any]], found: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Month by month: which parts differ. A month on one side only differs in all of them."""
    ours = {m["month"]: m for m in reference}
    theirs = {m["month"]: m for m in found}
    differences = []
    for month in sorted(ours.keys() | theirs.keys()):
        if month not in ours or month not in theirs:
            parts = list(PARTS)
        else:
            parts = [p for p in PARTS if ours[month].get(p) != theirs[month].get(p)]
        if parts:
            differences.append({"month": month, "parts": parts})
    return {
        "identical": not differences,
        "months": len(ours.keys() | theirs.keys()),
        "first": differences[0] if differences else None,
        "missing_in_photo": sorted(ours.keys() - theirs.keys()),
        "missing_in_reference": sorted(theirs.keys() - ours.keys()),
        "differences": differences,
    }


def summary(comparison: dict[str, Any]) -> str:
    """One line for the log and the summary of the run."""
    if comparison["identical"]:
        return f"fingerprint: identical to the rehearsal over {comparison['months']} months"
    first = comparison["first"]
    return (
        f"fingerprint: differs from the rehearsal in {len(comparison['differences'])} of "
        f"{comparison['months']} months, first {first['month']} in {', '.join(first['parts'])}"
    )


def record(found: list[dict[str, Any]], reference: Path, out: Path) -> int:
    """Compare ``found`` with the fingerprint at ``reference``, keep both files under
    ``out`` and say what it found: 0 when every month is equal, 1 otherwise (T68.3)."""
    comparison = compare(json.loads(reference.read_text()), found)
    out.mkdir(parents=True, exist_ok=True)
    (out / FOUND).write_text(json.dumps(found, indent=1))
    (out / COMPARISON).write_text(json.dumps(comparison, indent=1))
    line = summary(comparison)
    if comparison["identical"]:
        log.info(line)
        return 0
    log.error(line)
    return 1


def main(argv: list[str] | None = None) -> int:  # pragma: no cover - the workflow (T68.4)
    parser = argparse.ArgumentParser(description="The fingerprint of the system's decisions.")
    parser.add_argument("--reference", type=Path, default=REFERENCE)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    with psycopg.connect(Settings().postgres_conninfo()) as conn:
        found = take(conn)
    return record(found, args.reference, args.out)


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
