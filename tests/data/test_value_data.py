"""T60.9: every resolved loan of the real file gets its cash flows and a finite annual
return (E-109). Approved by Juan on 2026-12-12.

The reconstruction of D-301 was tested by hand on made-up loans; the real file had 8,965
loans paid off in their month of issue that the made-up ones never had, and the business
value of 2018-01 failed on them in the local rehearsal. This runs the reconstruction on
every resolved loan, cleaned as the system cleans them, so no shape of the real data is
left untried.

Needs ``data/raw/accepted_2007_to_2018Q4.csv.gz`` (``make data``), so it does not run in
CI. Run with ``make test-data``.
"""

import math
from pathlib import Path

import polars as pl
import pytest

from credit_risk.cleaning import LISTING_RULES, clean, clean_outcomes
from credit_risk.contracts import OUTCOME_COLUMNS
from credit_risk.simulator.publish import load_prepared
from credit_risk.value import annual, monthly_irr, note_flows, portfolio_flows

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data" / "raw" / "accepted_2007_to_2018Q4.csv.gz"
CACHE = ROOT / "data" / "simulator"
LISTING = ("id", "issue_d", "int_rate", "term")

pytestmark = pytest.mark.data


# T60.9
def test_every_resolved_loan_of_the_real_file_gets_flows_and_a_finite_return() -> None:
    if not SOURCE.exists():
        pytest.fail(f"{SOURCE} is missing: run 'make data' first")
    resolved = load_prepared(SOURCE, CACHE).loans.filter(pl.col("resolution_period").is_not_null())
    listings = clean(resolved.select(LISTING).collect(), {c: LISTING_RULES[c] for c in LISTING})
    outcomes = clean_outcomes(resolved.select(OUTCOME_COLUMNS).collect())
    loans = listings.join(outcomes, on="id", how="inner")
    assert loans.height == outcomes.height > 1_300_000

    failed: list[str] = []
    for r in loans.iter_rows(named=True):
        try:
            flows = note_flows(
                issue_d=r["issue_d"], int_rate=r["int_rate"], term=int(r["term"]),
                funded_amnt=r["funded_amnt"], total_pymnt=r["total_pymnt"],
                recoveries=r["recoveries"] or 0.0,
                collection_recovery_fee=r["collection_recovery_fee"] or 0.0,
                last_pymnt_d=r["last_pymnt_d"],
            )  # fmt: skip
            rate = annual(monthly_irr(portfolio_flows([flows], {})))
            if not math.isfinite(rate):
                failed.append(f"{r['id']}: annual return {rate}")
        except ValueError as error:
            failed.append(f"{r['id']}: {error}")
    assert failed == [], f"{len(failed)} loans fail, the first: {failed[:5]}"
