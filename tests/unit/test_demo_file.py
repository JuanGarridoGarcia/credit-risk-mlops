"""T69.9, T69.12 to T69.15 and T69.18: the file of the demo and its workflow (step 8.2,
D-244, D-245, D-247).

The export itself runs on the made-up system the clock story leaves
(``tests/integration/test_clock.py``, T69.4, T69.5 and T69.9 to T69.12) and in its
workflow on the photo of 2018-10; here the rules that need no system: the sample, the
directions, the closed list of fields, the size, and how the workflow is wired.
"""

from datetime import date
from pathlib import Path
from typing import Any

import polars as pl
import pytest
import yaml

from credit_risk import value
from credit_risk.api.demo import EDITABLE, Changes
from credit_risk.features import FEATURES
from credit_risk.simulator import demo_file
from credit_risk.simulator.demo_file import ExportError

ROOT = Path(__file__).parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "demo-file.yml"
#: What a job needs besides its steps (setting up, and saving the cache of uv at the end).
OVERHEAD = 10


def _frame(n: int = 600) -> pl.DataFrame:
    """A made-up holdout: grade, outcome and the two decisions spread unevenly."""
    rows = []
    for i in range(n):
        rows.append(
            {
                "id": 1000 + i,
                "listed": date(2015, 2 + i % 9, 1),
                "grade": "ABCDEFG"[min(i % 11, 6)],
                "outcome": "defaulted" if i % 7 == 0 else "paid",
                "model_buys": i % 3 == 0,
                "grade_buys": i % 4 == 0,
                "label": "x",
                "note_gain": 1.0,
                "annual_return": 0.05,
            }
        )
    return pl.DataFrame(rows)


# T69.9
def test_the_sample_follows_a_fixed_rule_and_its_seed() -> None:
    frame = _frame()
    chosen = demo_file.sample(frame, size=120, floor=1, seed=8)
    assert chosen == demo_file.sample(
        frame.sample(fraction=1.0, shuffle=True, seed=1), size=120, floor=1, seed=8
    )
    assert chosen != demo_file.sample(frame, size=120, floor=1, seed=9)
    # Floors are kept even past the size: here they make more than 120 loans.
    floors = frame.group_by(demo_file.STRATA).len()["len"].clip(upper_bound=3).sum()
    assert floors > 120
    assert len(demo_file.sample(frame, size=120, floor=3, seed=8)) == floors
    assert len(chosen) == 120
    assert len(set(chosen)) == 120
    picked = frame.filter(pl.col("id").is_in(chosen))
    strata = frame.group_by(demo_file.STRATA).len()
    got = picked.group_by(demo_file.STRATA).len()
    # Every stratum is there, with at least min(its size, 1) loans.
    joined = strata.join(got, on=list(demo_file.STRATA), how="left", suffix="_picked")
    assert (joined["len_picked"].fill_null(0) >= joined["len"].clip(upper_bound=1)).all()
    # The rest goes in proportion to the size: the biggest stratum gets the most.
    biggest = joined.sort("len", descending=True).row(0, named=True)
    assert biggest["len_picked"] == joined["len_picked"].max()
    # The allocation: floors, then largest remainders, never more than a stratum has.
    assert demo_file.allocation({"a": 2, "b": 10, "c": 30}, 12, 3) == {"a": 2, "b": 4, "c": 6}
    assert demo_file.allocation({"a": 2, "b": 1}, 50, 3) == {"a": 2, "b": 1}
    # The proportions are those of the frame given.
    shares = demo_file.proportions(frame)
    assert sum(shares["outcome"].values()) == pytest.approx(1.0)
    assert shares["outcome"]["defaulted"] == pytest.approx(frame["outcome"].eq("defaulted").mean())


# T69.12
def test_a_curve_against_its_guaranteed_direction_stops_the_export() -> None:
    assert demo_file.against_direction([1, 2, 3], [0.3, 0.2, 0.2], -1) == []
    assert demo_file.against_direction([1, 2, 3], [0.3, 0.2, 0.25], -1) == [3]
    assert demo_file.against_direction([1, 2, 3], [0.1, None, 0.05], 1) == []  # not covered
    good = {n: [{"value": v, "pd": 0.1} for v in (1, 2)] for n in EDITABLE}
    champion = {n: [0.1, 0.1] for n in EDITABLE}
    demo_file.directions(7, good, champion)
    # The amount has no guarantee: any shape passes.
    demo_file.directions(
        7, {**good, "loan_amnt": [{"value": 1, "pd": 0.2}, {"value": 2, "pd": 0.1}]}, champion
    )
    with pytest.raises(ExportError, match="fico now"):
        demo_file.directions(7, good, {**champion, "fico": [0.1, 0.2]})
    with pytest.raises(ExportError, match="annual_inc then"):
        demo_file.directions(
            7, {**good, "annual_inc": [{"value": 1, "pd": 0.1}, {"value": 2, "pd": 0.2}]}, champion
        )
    # The points of a curve: the grid and the loan's own value, inside the limits of the API.
    assert demo_file.points("fico", 692.0)[:4] == [640.0, 660.0, 680.0, 692.0]
    assert demo_file.points("dti", 120.0) == [float(v) for v in demo_file.GRID["dti"]]
    assert all(isinstance(v, int) for v in demo_file.points("inq_last_6mths", 2.0))
    for name, (low, high) in demo_file.LIMITS.items():
        field = Changes.model_fields[name]
        bounds = {type(m).__name__: m for m in field.metadata}
        assert (bounds["Ge"].ge, bounds["Le"].le) == (low, high), name
        assert all(low <= v <= high for v in demo_file.GRID[name])


def _answer(pd_: float = 0.1) -> dict[str, Any]:
    return {
        "covered": True,
        "note": None,
        "pd": pd_,
        "lgd": 0.6,
        "ead": 10000.0,
        "expected_loss": 600.0,
        "el_rate": 0.06,
        "expected_return": 0.05,
        "reasons": [{"feature": f, "contribution": 0.1, "value": 1.0} for f in FEATURES[:4]],
        "versions": {"pd": "49", "lgd": "28", "buy_rule": "23"},
    }


def _loan(i: int) -> dict[str, Any]:
    curve = {
        n: [
            {"value": float(v), **dict.fromkeys(demo_file.POINT, 0.123456789012345)}
            for v in demo_file.GRID[n]
        ]
        for n in EDITABLE
    }
    return {
        "id": 40_000_000 + i,
        "listed": "2015-03-01",
        "loan": dict.fromkeys(demo_file.LOAN_FIELDS, 12345.678901),
        "inputs": dict.fromkeys(EDITABLE, 12345.0),
        "decision": {
            "model_buys": True,
            "grade_buys": False,
            "outcome": "paid",
            "label": "good_buy",
            "versus_grade": "model_better",
            "note_gain": 3.123456789,
            "annual_return": 0.0712345678901,
        },
        "at_the_time": _answer(),
        "champion": {**_answer(0.2), "seen_in_training": {"pd": False, "lgd": False}},
        "what_if": curve,
        "rivals": {
            "model": {"expected_return": 0.11043, "bar": 0.10412, "reason": "bought"},
            "grade": {
                "pd": 0.1312345678,
                "lgd": 0.6412345678,
                "expected_return": 0.09121,
                "bar": 0.09544,
                "reason": "below_bar",
            },
        },
    }


def _document(loans: int = demo_file.SAMPLE) -> dict[str, Any]:
    result = {
        "window": ["2015-02-01", "2015-10-01"],
        "investors": {
            n: {"name": n, "notes": 1, "invested": 25.0, "annual_return": 0.04, "dollars": 4000.0}
            for n in ("model", "grade")
        },
        "headline": {
            "difference": 0.01,
            "low": 0.0,
            "high": 0.02,
            "dollars": 883.0,
            "reference": 100000.0,
            "months_won": 9,
            "months": 9,
        },
        "verdict": "wins",
    }
    frame = _frame(1200).with_columns(
        pl.when(pl.col("model_buys"))
        .then(pl.lit("good_buy"))
        .otherwise(pl.lit("good_skip"))
        .alias("label")
    )
    return demo_file.document(
        {"version": "v1", "commit": "c", "month": "2018-10"},
        result,
        frame,
        frame["id"].to_list()[:loans],
        [_loan(i) for i in range(loans)],
    )


# T69.13
def test_the_file_holds_only_fields_of_a_closed_list(tmp_path: Path) -> None:
    document = _document(5)
    assert demo_file.write(document, tmp_path / "ok.json").exists()
    assert not demo_file.keys(document) & demo_file.FREE_TEXT
    for extra in ("emp_title", "desc", "title", "zip_code", "comment"):
        bad = _document(5)
        bad["loans"][0]["loan"][extra] = "Teacher at a school in Sevilla"
        with pytest.raises(ExportError, match=r"closed list|free text"):
            demo_file.write(bad, tmp_path / "bad.json")
    reason = _document(5)
    reason["loans"][1]["at_the_time"]["reasons"][0]["feature"] = "emp_title"
    with pytest.raises(ExportError, match="not features"):
        demo_file.write(reason, tmp_path / "bad.json")
    # Every text column of the listing that is not a feature is named as free text or is
    # never read by the model (so never in an answer).
    assert {"emp_title", "desc", "title", "url", "zip_code", "addr_state"} <= demo_file.FREE_TEXT
    assert not set(demo_file.LOAN_FIELDS) - set(FEATURES)


# T69.14
def test_a_full_file_stays_under_five_megabytes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # 300 loans, every point of every curve, numbers with all their digits.
    full = demo_file.encode(_document())
    assert len(full) < demo_file.MAX_BYTES
    assert demo_file.MAX_BYTES == 5_000_000
    # A file over the limit is refused, and not written.
    monkeypatch.setattr(demo_file, "MAX_BYTES", len(full))
    with pytest.raises(ExportError, match="under"):
        demo_file.write(_document(), tmp_path / "big.json")
    assert not (tmp_path / "big.json").exists()
    # The same document is the same bytes.
    assert demo_file.encode(_document(3)) == demo_file.encode(_document(3))


def _job() -> dict[str, Any]:
    loaded: dict[Any, Any] = yaml.safe_load(WORKFLOW.read_text())
    loaded["on"] = loaded.pop(True, loaded.get("on"))
    assert set(loaded["on"]) == {"workflow_dispatch"}, "by hand only, never on a schedule"
    assert loaded["permissions"] == {"contents": "read"}
    assert loaded["concurrency"] == {"group": "aws-system", "cancel-in-progress": False}
    job: dict[str, Any] = loaded["jobs"]["export"]
    return job


# T69.15
def test_the_workflow_only_reads_aws_and_only_the_file_leaves_the_runner() -> None:
    job = _job()
    assert "refs/heads/main" in job["if"]
    assert job["env"]["AWS_ROLE_NAME"] == "credit-risk-github-plan"
    assert job["permissions"] == {"contents": "read", "id-token": "write"}
    steps = job["steps"]
    text = "\n".join(f"{s.get('name', '')}\n{s.get('run', '')}" for s in steps)
    for never in (
        "terraform",
        "make ",
        "aws s3",
        "aws-session",
        "github-apply",
        "aws-up",
        "golden save",
        "promote",
        "prune",
        "git push",
        "gh api",
    ):
        assert never not in text, never
    # Every step has its limit, and together they fit in the job's.
    limits = [step.get("timeout-minutes", 0) for step in steps]
    assert all(limits)
    assert sum(limits) + OVERHEAD <= job["timeout-minutes"]
    # The services listen on the runner only, and the export refuses any other API.
    assert job["services"]["postgres"]["ports"] == ["127.0.0.1:5432:5432"]
    assert job["env"]["API"].startswith("http://127.0.0.1:")
    with pytest.raises(ExportError, match="only an API on this machine"):
        demo_file.Api("https://example.com")
    # The photo comes with its hashes; the export runs after the API is healthy.
    order = [s.get("name", "") for s in steps]
    download = next(i for i, n in enumerate(order) if n.startswith("The databases"))
    served = next(i for i, n in enumerate(order) if n.startswith("The system's MLflow"))
    export = next(i for i, n in enumerate(order) if n.startswith("The file,"))
    assert download < served < export
    assert "download-demo" in steps[download]["run"]
    assert "credit_risk.simulator.demo_file" in steps[export]["run"]
    # Only the file and its log leave the runner.
    uploads = [s for s in steps if str(s.get("uses", "")).startswith("actions/upload-artifact@")]
    assert len(uploads) == 1
    paths = [p.strip() for p in uploads[0]["with"]["path"].splitlines() if p.strip()]
    assert paths == ["${{ runner.temp }}/demo/loans.json", "${{ runner.temp }}/demo/export.log"]


# T69.18
def test_each_investor_says_why_it_bought_or_skipped(monkeypatch: pytest.MonkeyPatch) -> None:
    month = date(2015, 3, 1)
    # K = 3 and a bar of 0.10: five loans reach it (loan 4 exactly), and in id order the
    # first three are bought; the other two are skipped because the month's money is spent.
    scored = pl.DataFrame(
        {
            "id": [5, 1, 4, 2, 3, 6, 7],
            "issue_d": [month] * 7,
            "score": [0.2, 0.15, 0.10, 0.3, 0.11, 0.05, None],
        },
        schema={"id": pl.Int64, "issue_d": pl.Date, "score": pl.Float64},
    )
    why = demo_file.reasons(scored, {month: 0.10}, {month: 3})
    assert why == {
        1: "bought", 2: "bought", 3: "bought", 4: "budget_spent", 5: "budget_spent",
        6: "below_bar", 7: "below_bar",
    }  # fmt: skip
    # Exactly the purchases of the measurement's own function.
    bought = value.buy_by_threshold(scored, {month: 0.10}, {month: 3})["id"].to_list()
    assert sorted(i for i, w in why.items() if w == "bought") == sorted(bought)
    # A loan exactly at the bar reaches it: with money left it is bought.
    assert demo_file.reasons(scored, {month: 0.10}, {month: 10})[4] == "bought"
    # The reasons come from that function, not from a copy of it.
    monkeypatch.setattr(value, "buy_by_threshold", lambda s, c, k: s.head(0))
    assert "bought" not in demo_file.reasons(scored, {month: 0.10}, {month: 3}).values()
    # Every reason is a field the file may hold.
    assert set(demo_file.REASONS) <= demo_file.KEYS
