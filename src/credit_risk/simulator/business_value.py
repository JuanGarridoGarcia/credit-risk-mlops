"""The single measurement of the business value (F7b: D-300 to D-311), ``make business-value``.

It is the analyst of 2019, outside the system: it reads what the system decided month by
month (the purchases of ``serving.purchases``, the thresholds of ``serving.thresholds``,
the scores of ``monitoring.business_scores``) and the outcomes of the final file, the
snapshot of 2019-03 that the system never saw. That is why it lives with the simulator,
which alone may read the source (T1.11).

The steps, in the order pre-registered in ``docs/business_value.md``:

1. the shortfall of K (D-310), from counts only: if it fails, it stops there, with no
   return computed, and says so (T66.1);
2. the ladder of the four investors on the holdout 2015-02 to 2015-10 (D-305): the model
   investor is what the system bought, and the threshold of each month gives exactly
   those loans again (checked); the grade and random investors buy with their own
   thresholds; the oracle is the ceiling (D-300);
3. the headline, model against grade, with its bootstrap interval and the months won
   (D-306), in dollars on 100,000 (D-301);
4. the months after the holdout, "observed so far", each month on its own (D-305);
5. ``reports/business_value/result.json`` with a fixed schema, and one MLflow run with
   the same numbers (D-311). A result already there is never overwritten (T66.4); a
   failed shortfall check writes no result, only its MLflow run.

It runs once, in the workflow ``business-value`` (D-315): a runner of GitHub restores the
system's database of the photo of 2018-10 into a Postgres of its own and measures there,
refusing a photo built before the new buy rule (T67.3). Its MLflow is thrown away with the
runner, so ``result.json`` in the repository is the single source of the numbers.
"""

import argparse
import json
import logging
import math
import re
import subprocess
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any, Final

import numpy as np
import polars as pl
import psycopg
from psycopg import Connection

from credit_risk import logs
from credit_risk.business import NOTE, previous
from credit_risk.cleaning import clean_outcomes
from credit_risk.contracts import OUTCOME_COLUMNS
from credit_risk.settings import Settings
from credit_risk.simulator import pair_change
from credit_risk.simulator.pair_change import LISTS, PairChangeError
from credit_risk.snapshot import git_commit
from credit_risk.value import (
    AIM,
    GRADE,
    MODEL,
    ORACLE,
    RANDOM,
    REFERENCE,
    RESAMPLES,
    Comparison,
    Market,
    annual,
    buy_by_threshold,
    headline,
    monthly_irr,
    months_won,
    note_flows,
    oracle,
    portfolio_flows,
    share_of_ceiling,
    shortfall,
    threshold,
)

log = logging.getLogger(__name__)

#: The holdout of D-305: 36 month loans listed 2015-02 to 2015-10, all resolved by 2019-03.
WINDOW: Final = tuple(date(2015, m, 1) for m in range(2, 11))
#: The months after it, observed so far (D-305).
LATER_FIRST: Final = date(2015, 11, 1)
LATER_LAST: Final = date(2018, 12, 1)
TERM: Final = 36
RESULT: Final = Path("reports/business_value/result.json")
#: The client name of the simulated investor's API key (D-118).
INVESTOR: Final = "replayer"
SCHEMA: Final = 1
SEED: Final = 0
EXPERIMENT: Final = "business_value"
#: The merge of the new buy rule into main (pull request 60, D-312 to D-314): the photo
#: measured must have been built by it or by a later commit (D-315, T67.3).
RULE_COMMIT: Final = "78ee6c9f8f2ec4310868f7fb5ac911b83559d05a"
#: The commit that aims the system's threshold at 1.4 x K (D-317, D-319): a photo built by
#: it or by a later commit stored thresholds at that aim, an older one at K (T66.10).
AIM_COMMIT: Final = "34e1eed8a40065c898c74f18dd4520ff575e2af8"


class AlreadyMeasuredError(Exception):
    """The result exists: the measurement is run once (D-305, T66.4)."""


class NotBuiltWithRuleError(Exception):
    """The photo was built by code without the new buy rule: it is not measured (T67.3)."""


def _is_ancestor(old: str, new: str) -> bool:  # pragma: no cover - git (T67.3 on the runner)
    found = subprocess.run(  # noqa: S603 - fixed arguments
        ["git", "merge-base", "--is-ancestor", old, new],  # noqa: S607 - git of the runner
        capture_output=True, check=False,
    )  # fmt: skip
    if found.returncode not in (0, 1):
        raise NotBuiltWithRuleError(f"git does not know the commit {new}: fetch the history")
    return found.returncode == 0


def built_with_rule(commit: str, is_ancestor: Callable[[str, str], bool] = _is_ancestor) -> None:
    """Refuse a photo whose commit is not the merge of the new rule or one after it."""
    if not re.fullmatch(r"[0-9a-f]{7,40}", commit):
        raise NotBuiltWithRuleError(f"not a commit: {commit!r}")
    if not is_ancestor(RULE_COMMIT, commit):
        raise NotBuiltWithRuleError(
            f"the photo was built with {commit}, before the new buy rule ({RULE_COMMIT[:7]})"
        )


def photo_aim(commit: str, is_ancestor: Callable[[str, str], bool] = _is_ancestor) -> float:
    """The aim the photo's system stored its thresholds at: 1.4 once built with D-317,
    K before (T66.10)."""
    if not re.fullmatch(r"[0-9a-f]{7,40}", commit):
        raise NotBuiltWithRuleError(f"not a commit: {commit!r}")
    return AIM if is_ancestor(AIM_COMMIT, commit) else 1.0


def months_between(first: date, last: date) -> list[date]:
    out, m = [], first
    while m <= last:
        out.append(m)
        m = date(m.year + 1, 1, 1) if m.month == 12 else date(m.year, m.month + 1, 1)
    return out


# ---------------------------------------------------------------- what the system decided


def decisions(
    conn: Connection[Any], months: Sequence[date], term: int | None = TERM
) -> pl.DataFrame:
    """Every eligible loan of ``months`` of ``term`` months (of every term with ``None``):
    its listing, its three scores, whether the system bought it."""
    rows = conn.execute(
        """
        SELECT b.month, b.loan_id, b.model, b.grade, b.random, l.int_rate, l.term,
               b.pd_version, b.lgd_version, b.rule_version,
               EXISTS (SELECT 1 FROM serving.purchases AS p
                       JOIN serving.predictions AS s ON s.prediction_id = p.prediction_id
                       WHERE p.client = %(client)s AND p.loan_id = b.loan_id
                         AND s.listed = b.month) AS bought
        FROM monitoring.business_scores AS b
        JOIN clean.listings AS l ON l.id = b.loan_id
        WHERE b.month = ANY(%(months)s)
          AND (%(term)s::integer IS NULL OR l.term = %(term)s::integer)
        ORDER BY b.month, b.loan_id
        """,
        {"client": INVESTOR, "months": list(months), "term": term},
    ).fetchall()
    # The types are given, never guessed from the first rows (E-107).
    schema = {
        "issue_d": pl.Date, "id": pl.Int64, MODEL: pl.Float64, GRADE: pl.Float64,
        RANDOM: pl.Float64, "int_rate": pl.Float64, "term": pl.Int64, "pd_version": pl.String,
        "lgd_version": pl.String, "rule_version": pl.String, "bought": pl.Boolean,
    }  # fmt: skip
    return pl.DataFrame(rows, schema=schema, orient="row")


Cuts = dict[str, dict[date, float]]


def cuts(conn: Connection[Any], loans: pl.DataFrame) -> tuple[Cuts, dict[date, int]]:
    """The threshold of each investor and the K of each month, for the pair that served it."""
    pairs = loans.select("issue_d", "pd_version", "lgd_version", "rule_version").unique()
    out: dict[str, dict[date, float]] = {MODEL: {}, GRADE: {}, RANDOM: {}}
    k: dict[date, int] = {}
    for month, pd_v, lgd_v, rule_v in pairs.iter_rows():
        if month in k:
            raise ValueError(f"{month}: more than one pair served the month")
        for investor, cut, size in conn.execute(
            "SELECT investor, threshold, k FROM serving.thresholds WHERE month = %s"
            " AND pd_version = %s AND lgd_version = %s AND rule_version = %s",
            (month, pd_v, lgd_v, rule_v),
        ):
            out[investor][month] = float(cut)
            k[month] = int(size)
    return out, k


def scores_before(
    conn: Connection[Any], month: date, pair: pair_change.Pair, lists: Path = LISTS
) -> pl.DataFrame:
    """The scores of the eligible loans of the month before ``month`` as ``pair``, the pair
    that served ``month``, gives them: from ``monitoring.business_scores`` when that pair
    also served the month before, else from the file of the month (D-318, T66.9)."""
    if pair_change.pair_of(conn, previous(month)) == pair:
        rows = conn.execute(
            "SELECT loan_id, model, grade, random FROM monitoring.business_scores"
            " WHERE month = %s ORDER BY loan_id",
            (previous(month),),
        ).fetchall()
        # The types are given, never guessed from the first rows (E-107, T48.1).
        schema = {"id": pl.Int64, MODEL: pl.Float64, GRADE: pl.Float64, RANDOM: pl.Float64}
        return pl.DataFrame(rows, schema=schema, orient="row")
    return pair_change.read(month, pair, lists)


def rounded(loans: pl.DataFrame) -> pl.DataFrame:
    """The scores of the three investors rounded to ``DECIMALS``: the measurement decides
    on these (E-206, T66.12)."""
    return loans.with_columns(pl.col(n).round(pair_change.DECIMALS) for n in (MODEL, GRADE, RANDOM))


def remeasured(
    before: Mapping[date, pl.DataFrame],
    kept: Mapping[date, Mapping[str, tuple[float, int, int]]],
    photo: float,
    aim: float = AIM,
) -> Cuts:
    """The threshold of each investor at ``aim`` x K (D-317), from the scores of the month
    before; they must first give back, at the aim of the photo, the threshold and the
    eligible loans the system stored, or nothing is measured (T66.8)."""
    out: Cuts = {MODEL: {}, GRADE: {}, RANDOM: {}}
    for month in sorted(before):
        scores = before[month]
        if not pair_change.gives_back(scores, dict(kept[month]), photo):
            raise PairChangeError(
                f"{month}: the scores of the month before do not give back the threshold"
                " the system stored"
            )
        for name in out:
            values = rounded(scores)[name].drop_nulls().to_numpy().astype(np.float64)
            out[name][month] = threshold(values, kept[month][name][1], aim)
    return out


def aimed(conn: Connection[Any], loans: pl.DataFrame, photo: float, lists: Path = LISTS) -> Cuts:
    """The thresholds the measurement buys with, for every month of ``loans`` (D-318)."""
    pairs = loans.select("issue_d", "pd_version", "lgd_version", "rule_version").unique()
    before, kept = {}, {}
    for month, pd_v, lgd_v, rule_v in pairs.iter_rows():
        pair = (str(pd_v), str(lgd_v), str(rule_v))
        before[month] = scores_before(conn, month, pair, lists)
        kept[month] = pair_change.stored(conn, month, pair)
    return remeasured(before, kept, photo)


def counts(loans: pl.DataFrame, cut: Mapping[str, Mapping[date, float]],
           k: Mapping[date, int]) -> dict[str, dict[date, int]]:  # fmt: skip
    """Notes each investor buys each month with the thresholds of the measurement, from
    counts only, on the rounded scores."""
    out = {}
    for name in (MODEL, GRADE, RANDOM):
        scored = rounded(loans).select("id", "issue_d", pl.col(name).alias("score"))
        out[name] = dict(
            buy_by_threshold(scored, cut[name], k).group_by("issue_d").len().iter_rows()
        )
    return out


def check_purchases(conn: Connection[Any], months: Sequence[date]) -> None:
    """The thresholds the system stored give back exactly what it bought, on the exact
    scores of every eligible loan of each month, of both terms: the system buys among all
    of them, the investors of the measurement among the 36 month loans (T66.2, T66.13)."""
    every = decisions(conn, months, term=None)
    system, k = cuts(conn, every)
    scored = every.select("id", "issue_d", pl.col(MODEL).alias("score"))
    mine = every.filter(pl.col("bought"))["id"].to_list()
    if sorted(buy_by_threshold(scored, system[MODEL], k)["id"].to_list()) != sorted(mine):
        raise ValueError("the thresholds of the system do not give back what it bought")


@dataclass(frozen=True)
class Decided:
    """The 36 month loans of some months, the thresholds the measurement buys with and K:
    everything the measurement needs before it reads an outcome."""

    loans: pl.DataFrame
    cut: Cuts
    k: dict[date, int]


def prepare(
    conn: Connection[Any], months: Sequence[date], photo: float, lists: Path = LISTS
) -> Decided | None:
    """Every check that needs no outcome, for ``months``: the purchases of the system, the
    scores of the month before against the photo, the thresholds at 1.4 x K (T66.14)."""
    loans = decisions(conn, months)
    if loans.height == 0:
        return None
    _, k = cuts(conn, loans)
    cut = aimed(conn, loans, photo, lists)
    check_purchases(conn, months)
    return Decided(loans, cut, k)


def checks(
    conn: Connection[Any],
    window: Sequence[date],
    later: Sequence[date],
    photo: float,
    lists: Path = LISTS,
) -> tuple[Decided, Decided | None, Any]:
    """Every check of the measurement, for the holdout and the months after it, before any
    outcome is read: they fail here or not at all (T66.14)."""
    found = prepare(conn, window, photo, lists)
    missing = [m for m in window if found is None or m not in found.k]
    if found is None or missing:
        raise ValueError(f"the system has no thresholds for {missing}")
    after = prepare(conn, later, photo, lists) if later else None
    return found, after, shortfall(counts(found.loans, found.cut, found.k), found.k)


def decide(
    loans: pl.DataFrame, cut: Mapping[str, Mapping[date, float]], k: Mapping[date, int]
) -> dict[str, list[int]]:
    """The loans each investor buys with the thresholds of the measurement, decided on every
    eligible 36 month loan as the system did, on the rounded scores."""
    out = {}
    for name in (MODEL, GRADE, RANDOM):
        scored = rounded(loans).select("id", "issue_d", pl.col(name).alias("score"))
        out[name] = buy_by_threshold(scored, cut[name], k)["id"].to_list()
    return out


def compare(
    market: Market,
    bought: Mapping[str, pl.DataFrame],
    cut: Mapping[str, Mapping[date, float]],
    resamples: int,
    seed: int,
) -> Comparison:
    """The headline (D-306): the difference of what model and grade bought, its interval by
    the bootstrap of the loans whose outcome is known, and the months won."""
    difference = market.rate(bought[MODEL]) - market.rate(bought[GRADE])
    draws = market.bootstrap(cut, resamples, seed)
    low, high = (float(q) for q in np.percentile(draws, [2.5, 97.5]))
    won = months_won(market.by_month(bought[MODEL]), market.by_month(bought[GRADE]))
    return Comparison(difference, low, high, won, len(market.months), headline(difference, 0.0))


# ---------------------------------------------------------------- the final outcomes


def final_outcomes(prepared: pl.LazyFrame, ids: Sequence[int]) -> pl.DataFrame:
    """The outcome of each loan in the final file, cleaned as the system cleans them."""
    raw = (
        prepared.filter(pl.col("id").cast(pl.Int64).is_in(list(ids)))
        .filter(pl.col("resolution_period").is_not_null())
        .select(OUTCOME_COLUMNS)
        .collect()
    )
    return clean_outcomes(raw)


Flows = dict[int, dict[int, float]]


def note_frame(loans: pl.DataFrame, outcomes: pl.DataFrame) -> tuple[pl.DataFrame, Flows]:
    """The loans with an outcome, their realised return and their note flows."""
    known = loans.join(outcomes, on="id", how="inner")
    flows = {
        int(r["id"]): note_flows(
            issue_d=r["issue_d"], int_rate=r["int_rate"], term=int(r["term"]),
            funded_amnt=r["funded_amnt"], total_pymnt=r["total_pymnt"],
            recoveries=r["recoveries"] or 0.0,
            collection_recovery_fee=r["collection_recovery_fee"] or 0.0,
            last_pymnt_d=r["last_pymnt_d"],
        )
        for r in known.iter_rows(named=True)
    }  # fmt: skip
    realised = [annual(monthly_irr(portfolio_flows([flows[int(i)]], {}))) for i in known["id"]]
    return known.with_columns(pl.Series(ORACLE, realised, dtype=pl.Float64)), flows


# ---------------------------------------------------------------- the measurement


@dataclass(frozen=True)
class Ladder:
    """The four investors of the holdout (D-300): the loans whose outcome the final file
    knows (with their realised return and note flows), the market, the ids each investor
    decided to buy and the notes each holds."""

    known: pl.DataFrame
    flows: Flows
    market: Market
    decided: dict[str, list[int]]
    bought: dict[str, pl.DataFrame]


def ladder(prepared: pl.LazyFrame, found: Decided, window: Sequence[date]) -> Ladder:
    """The ladder of the holdout, as the measurement takes it; the demo labels its loans
    with these very decisions (D-244)."""
    loans, cut, k = found.loans, found.cut, found.k
    known, flows = note_frame(rounded(loans), final_outcomes(prepared, loans["id"].to_list()))
    market = Market(known.select("id", "issue_d", MODEL, GRADE, RANDOM, ORACLE), flows,
                    window, k)  # fmt: skip
    decided = decide(loans, cut, k)
    bought = {name: market.holding(ids, name) for name, ids in decided.items()}
    bought[ORACLE] = oracle(market.scored(ORACLE), window, k)
    return Ladder(known, flows, market, decided, bought)


def measure(
    conn: Connection[Any],
    prepared: pl.LazyFrame,
    *,
    resamples: int = RESAMPLES,
    seed: int = SEED,
    later: Sequence[date] = (),
    window: Sequence[date] = WINDOW,
    photo: float = AIM,
    lists: Path = LISTS,
) -> dict[str, Any]:
    """The whole measurement (see the module); the shortfall check first. ``window`` is
    the holdout of D-305; the tests give the months of a made-up system. ``photo`` is the
    aim the system stored its thresholds at (T66.10)."""
    window = tuple(window)
    found, after, check = checks(conn, window, later, photo, lists)
    loans, cut, k = found.loans, found.cut, found.k
    result: dict[str, Any] = {
        "schema": SCHEMA,
        "aim": {"measured": AIM, "photo": photo},
        "window": [window[0].isoformat(), window[-1].isoformat()],
        "shortfall": {"mean": check.mean, "invested_gap": check.invested_gap,
                      "passed": check.passed},
    }  # fmt: skip
    if not check.passed:
        log.warning("the shortfall check failed (D-310): no return is measured")
        return {**result, "status": "shortfall_failed"}
    four = ladder(prepared, found, window)
    known, market, bought = four.known, four.market, four.bought
    unresolved = loans.height - known.height
    investors = {name: asdict(market.investor(name, b)) for name, b in bought.items()}
    comparison = compare(market, bought, cut, resamples, seed)
    by_month = {name: market.by_month(bought[name]) for name in (MODEL, GRADE)}
    return {
        **result,
        "status": "measured",
        "verdict": comparison.verdict,
        "headline": {
            "difference": comparison.difference,
            "low": comparison.low,
            "high": comparison.high,
            "dollars": comparison.dollars,
            "reference": REFERENCE,
            "months_won": comparison.months_won,
            "months": comparison.months,
        },
        "investors": investors,
        "share_of_ceiling": share_of_ceiling(
            investors[MODEL]["annual_return"],
            investors[RANDOM]["annual_return"],
            investors[ORACLE]["annual_return"],
        ),
        "by_month": {n: {m.isoformat(): v for m, v in r.items()} for n, r in by_month.items()},
        "k": {m.isoformat(): v for m, v in k.items()},
        "loans": {"eligible": loans.height, "unresolved": unresolved, "note": NOTE},
        "later": observed(prepared, after, later),
        "resamples": resamples,
        "seed": seed,
    }


def observed(
    prepared: pl.LazyFrame, after: Decided | None, months: Sequence[date]
) -> dict[str, Any]:
    """The months after the holdout, each on its own, with what the final file knows:
    loans still running at the snapshot are left out, and counted (D-305). The same
    thresholds as the holdout's (D-318), checked before any outcome was read."""
    if after is None:
        return {}
    loans, cut, k = after.loans, after.cut, after.k
    known, flows = note_frame(rounded(loans), final_outcomes(prepared, loans["id"].to_list()))
    found = [m for m in months if m in k]
    market = Market(known.select("id", "issue_d", MODEL, GRADE, RANDOM, ORACLE), flows,
                    found, k)  # fmt: skip
    out: dict[str, Any] = {}
    for name, ids in decide(loans, cut, k).items():
        rates = market.by_month(market.holding(ids, name))
        out[name] = {m.isoformat(): v for m, v in rates.items()}
    left = loans.group_by("issue_d").len().join(known.group_by("issue_d").len(), on="issue_d",
                                                 how="left", suffix="_known")  # fmt: skip
    out["unresolved"] = {
        m.isoformat(): int(n - (n_known or 0)) for m, n, n_known in left.sort("issue_d").iter_rows()
    }
    return out


def _clean(value: Any) -> Any:
    """JSON has no NaN or infinity."""
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, dict):
        return {str(k): _clean(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [_clean(v) for v in value]
    return value


def write(result: dict[str, Any], path: Path = RESULT) -> Path:
    """Write the result once; refuse to overwrite one already there (T66.4)."""
    if path.exists():
        raise AlreadyMeasuredError(f"{path} exists: the measurement runs once (D-305)")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_clean(result), indent=2, sort_keys=True) + "\n")
    return path


def log_mlflow(result: dict[str, Any], commit: str) -> str:  # pragma: no cover - T66.6
    """One MLflow run with the numbers of the result (D-311)."""
    import mlflow

    mlflow.set_experiment(EXPERIMENT)
    with mlflow.start_run(run_name=f"business value {result['window'][0]} to "
                          f"{result['window'][1]}") as run:  # fmt: skip
        mlflow.set_tags({"commit": commit, "status": result["status"]})
        metrics = {f"shortfall.{k}": v for k, v in result["shortfall"]["mean"].items()}
        metrics["shortfall.invested_gap"] = result["shortfall"]["invested_gap"]
        if result["status"] == "measured":
            metrics |= {f"headline.{k}": v for k, v in result["headline"].items()}
            metrics |= {f"{n}.annual_return": i["annual_return"]
                        for n, i in result["investors"].items()}  # fmt: skip
            mlflow.set_tag("verdict", result["verdict"])
        mlflow.log_metrics({k: float(v) for k, v in metrics.items() if v is not None})
        mlflow.log_dict(_clean(result), "result.json")
        return str(run.info.run_id)


# ---------------------------------------------------------------- the README (T66.5)

README: Final = Path("README.md")
BEGIN: Final = "<!-- business-value:begin -->"
END: Final = "<!-- business-value:end -->"


def readme_block(result: dict[str, Any] | None) -> str:
    """What the README says of the business value: pending until the result exists, then
    its numbers, all from ``result.json``."""
    if result is None:
        text = (
            "Result: pending. It is measured once, after the golden photo of the system is "
            "built with the new rule (D-305, D-308)."
        )
    else:
        h = result["headline"]
        i = result["investors"]
        text = (
            f"Result ({result['window'][0][:7]} to {result['window'][1][:7]}, loans nobody had "
            f"looked at): **{result['verdict']}**. Model against grade: "
            f"{100 * h['difference']:+.2f} points of annual return (95% interval "
            f"{100 * h['low']:+.2f} to {100 * h['high']:+.2f}), {h['dollars']:+,.0f} dollars a "
            f"year on {h['reference']:,.0f}; months won {h['months_won']} of {h['months']}.\n\n"
            f"| Investor | Notes | Annual return | Dollars a year on {h['reference']:,.0f} |\n"
            "|---|---|---|---|\n"
            + "".join(
                f"| {name} | {i[name]['notes']} | {100 * i[name]['annual_return']:+.2f}% "
                f"| {i[name]['dollars']:,.0f} |\n"
                for name in (GRADE, MODEL)
            )
            + "\nBoth buy the same number of notes each month. The measurement shows only what "
            "the model adds over buying by grade, the usual rule; returns are not adjusted for "
            "risk ([D-320](docs/decisions.md#d-320), the reference investors in "
            "[business value](docs/business_value.md#12-result))."
        )
    return f"{BEGIN}\n{text.rstrip()}\n{END}"


def published(document: str) -> str:
    """The block of the README between its markers."""
    start = document.index(BEGIN)
    return document[start : document.index(END, start) + len(END)]


def read_result(path: Path = RESULT) -> dict[str, Any] | None:
    return json.loads(path.read_text()) if path.exists() else None


def update_readme(result: dict[str, Any] | None, path: Path = README) -> None:
    document = path.read_text()
    path.write_text(document.replace(published(document), readme_block(result)))


def main(argv: list[str] | None = None) -> int:  # pragma: no cover - thin command line
    from credit_risk.simulator.clock import WorldSettings
    from credit_risk.simulator.publish import load_prepared

    parser = argparse.ArgumentParser(description="The single measurement of D-305.")
    parser.add_argument("--out", type=Path, default=RESULT)
    parser.add_argument("--resamples", type=int, default=RESAMPLES)
    parser.add_argument("--photo-version", default="", help="the photo measured (D-315)")
    parser.add_argument("--photo-commit", default="", help="refused before the new rule")
    parser.add_argument("--checks-only", action="store_true",
                        help="every check, no outcome read, nothing written (T66.14)")  # fmt: skip
    args = parser.parse_args(argv)
    logs.setup()
    if args.checks_only:
        photo = photo_aim(args.photo_commit) if args.photo_commit else AIM
        later = months_between(LATER_FIRST, LATER_LAST)
        with psycopg.connect(Settings().postgres_conninfo()) as conn:
            found, after, check = checks(conn, WINDOW, later, photo)
        log.info("business value: checks passed up to the outcomes; photo aim %s; shortfall %s;"
                 " holdout %d loans, later %d loans", photo,
                 json.dumps(_clean(asdict(check))), found.loans.height,
                 0 if after is None else after.loans.height)  # fmt: skip
        return 0 if check.passed else 1
    if args.out.exists():
        raise AlreadyMeasuredError(f"{args.out} exists: the measurement runs once (D-305)")
    photo = AIM
    if args.photo_commit:
        built_with_rule(args.photo_commit)
        photo = photo_aim(args.photo_commit)
    world = WorldSettings().world()
    prepared = load_prepared(world.source, world.cache, world.source_sha256)
    later = months_between(LATER_FIRST, LATER_LAST)
    with psycopg.connect(Settings().postgres_conninfo()) as conn:
        result = measure(conn, prepared.loans, resamples=args.resamples, later=later, photo=photo)
    commit = git_commit()
    result["measured_at"] = datetime.now(UTC).isoformat(timespec="seconds")
    result["commit"] = commit
    if args.photo_commit:
        result["photo"] = {"version": args.photo_version, "commit": args.photo_commit}
    result["mlflow_run"] = log_mlflow(result, commit)
    if result["status"] != "measured":
        # Nothing is written: the failure is studied, from counts only, before anything
        # else (as E-203 was, which led to D-317).
        log.error("business value: %s, %s", result["status"],
                  json.dumps(_clean(result["shortfall"])))  # fmt: skip
        return 1
    write(result, args.out)
    update_readme(read_result(args.out))
    log.info("business value: %s, written to %s", result["verdict"], args.out)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
