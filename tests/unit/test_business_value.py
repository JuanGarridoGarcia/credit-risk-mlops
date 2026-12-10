"""T66.4 and T66.5: the single measurement is written once, and the README says what it
found, or that it is pending (D-305, D-311)."""

import json
from pathlib import Path

import pytest

from credit_risk.simulator import business_value as bv

RESULT = {
    "schema": 1,
    "status": "measured",
    "verdict": "no evidence of improvement",
    "window": ["2015-02-01", "2015-10-01"],
    "headline": {"difference": 0.004, "low": -0.003, "high": 0.011, "dollars": 400.0,
                 "reference": 100_000.0, "months_won": 5, "months": 9},
    "investors": {
        name: {"name": name, "notes": 100 + i, "invested": 25.0 * (100 + i),
               "annual_return": 0.05 + 0.01 * i, "dollars": 5_000.0 + 1_000 * i}
        for i, name in enumerate(("random", "grade", "model", "oracle"))
    },
    "share_of_ceiling": 0.4,
    "ratio": float("nan"),
}  # fmt: skip


# T66.4
def test_the_result_is_written_once_and_never_overwritten(tmp_path: Path) -> None:
    path = tmp_path / "result.json"
    bv.write(RESULT, path)
    written = json.loads(path.read_text())
    assert written["ratio"] is None, "JSON has no NaN"
    assert written["headline"] == RESULT["headline"]
    with pytest.raises(bv.AlreadyMeasuredError, match="runs once"):
        bv.write({**RESULT, "verdict": "wins"}, path)
    assert json.loads(path.read_text())["verdict"] == RESULT["verdict"]


# T66.5
def test_the_readme_says_pending_until_the_result_exists_then_its_numbers(
    tmp_path: Path,
) -> None:
    readme = Path("README.md").read_text()
    # The repository as it is: the README block is exactly what the result file gives.
    assert bv.published(readme) == bv.readme_block(bv.read_result())
    if bv.read_result() is None:
        assert "pending" in bv.published(readme)
    # With a result, every number comes from it.
    copy = tmp_path / "README.md"
    copy.write_text(readme)
    bv.update_readme(RESULT, copy)
    block = bv.published(copy.read_text())
    assert "pending" not in block
    for text in ("no evidence of improvement", "+0.40 points", "-0.30 to +1.10", "+400 dollars",
                 "100,000", "5 of 9", "| model | 102 | +7.00% |", "40%"):  # fmt: skip
        assert text in block, text
    assert copy.read_text().replace(block, "") == readme.replace(bv.published(readme), "")
