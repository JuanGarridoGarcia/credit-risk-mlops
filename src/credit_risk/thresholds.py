"""The threshold of each month, computed by the monthly flow (F7b: D-304, D-312).

Each investor of the business value (D-300) buys, in the month ``m``, the loans whose
score reaches the score that would have let K loans through in the month before (D-304).
The investor of the simulation acts on ``m`` before the flow of ``m`` runs (D-123), so the
threshold of ``m`` is computed at the end of the flow of ``m - 1``, from the listings of
``m - 1``, scored by the champion pair and the buy rule then in force (D-312):

- ``model``: the corrected expected return of the pair (D-303, D-309), what the API
  answers;
- ``grade``: the same score with the grade-only baseline of the rule (D-313);
- ``random``: a random score per loan, seeded by the month (D-300).

All three are taken over the same eligible loans: those the pair covers (D-070). K is
10% of every loan listed in ``m - 1``, rounded down (D-085). The rows land in
``serving.thresholds`` with the pair and the rule, and are never changed: a new pair
gets rows of its own (T64.2). No outcome is read (T64.3).
"""

import logging
from dataclasses import dataclass
from datetime import date
from typing import Any, Final

import numpy as np
import polars as pl
from psycopg import Connection

from credit_risk import alerts, buy_rule, files, registry, value
from credit_risk.api.scoring import Champions, cleaning_errors, risk
from credit_risk.business import CAP, caps, previous
from credit_risk.contracts import LISTINGS
from credit_risk.features import build_features
from credit_risk.ingest import raw_frame
from credit_risk.model import LGDModel, PDModel
from credit_risk.snapshot import ROOT, git_commit, read_evaluation, read_features
from credit_risk.storage import store_for
from credit_risk.value import month_index, random_scores, threshold

log = logging.getLogger(__name__)

#: The investors that have a threshold; the oracle has none (D-300).
INVESTORS: Final = ("model", "grade", "random")
#: The share of K the threshold aims at (D-317): the same as the measurement's.
AIM: Final = value.AIM


def next_month(m: date) -> date:
    return date(m.year + 1, 1, 1) if m.month == 12 else date(m.year, m.month + 1, 1)


def champions(prefix: str = "") -> Champions | None:
    """The champion pair with its champion rule, or None while one is missing or the rule
    was not fitted with this pair."""
    pd_version = registry.champion(f"{prefix}pd")
    lgd_version = registry.champion(f"{prefix}lgd")
    rule_version = registry.champion(f"{prefix}{buy_rule.NAME}")
    if pd_version is None or lgd_version is None or rule_version is None:
        return None
    pd_model = registry.load(f"{prefix}pd", pd_version)
    lgd_model = registry.load(f"{prefix}lgd", lgd_version)
    if not isinstance(pd_model, PDModel) or not isinstance(lgd_model, LGDModel):
        raise TypeError("the registry returned something that is not a model")
    rule = buy_rule.load(f"{prefix}{buy_rule.NAME}", rule_version)
    found = Champions(pd_model, lgd_model, pd_version, lgd_version, rule, rule_version)
    return found if found.threshold is not None else None


def scores(listings: pl.DataFrame, found: Champions, month: date) -> pl.DataFrame:
    """``id`` and the three scores of cleaned listings; null where the pair does not cover
    the loan, so that the three investors share the eligible set (T61.6)."""
    if listings.height == 0:
        return pl.DataFrame(schema={"id": pl.Int64, **dict.fromkeys(INVESTORS, pl.Float64)})
    features = build_features(listings)
    _, _, model = risk(found, features)
    rule = found.threshold
    if rule is None:
        raise ValueError("the rule was not fitted with this pair")
    covered = ~np.isnan(model)
    ids = listings["id"].cast(pl.Int64)
    grade = np.where(covered, rule.grade_score(features), np.nan)
    chance = np.where(covered, random_scores(ids, month_index(month)).to_numpy(), np.nan)
    return pl.DataFrame({"id": ids, "model": model, "grade": grade, "random": chance}).with_columns(
        pl.col(i).fill_nan(None) for i in INVESTORS
    )


def month_scores(conn: Connection[Any], month: date, found: Champions) -> tuple[pl.DataFrame, int]:
    """The scores of the listings of ``month`` as delivered, and how many were listed."""
    raw = raw_frame(conn, LISTINGS, month)
    if raw.height == 0:
        return scores(raw, found, month), 0
    typed, errors = cleaning_errors(raw)
    keep = pl.Series([not e for e in errors])
    if not keep.all():
        log.warning("%s: %d listings do not clean, left out", month, int((~keep).sum()))
    return scores(typed.filter(keep), found, month), raw.height


@dataclass(frozen=True)
class Row:
    """One row of ``serving.thresholds``."""

    month: date
    investor: str
    pd_version: str
    lgd_version: str
    rule_version: str
    threshold: float
    k: int
    eligible: int


def rows(month: date, scored: pl.DataFrame, listed: int, found: Champions) -> list[Row]:
    """The thresholds of ``month`` from the scores of the month before (D-304)."""
    k = caps({previous(month): listed}, [month], CAP)[month]
    out = []
    for investor in INVESTORS:
        values = scored[investor].drop_nulls().to_numpy().astype(np.float64)
        out.append(
            Row(month, investor, found.pd_version, found.lgd_version, str(found.rule_version),
                threshold(values, k, AIM), k, len(values))
        )  # fmt: skip
    return out


def write(conn: Connection[Any], found: list[Row]) -> int:
    """Insert the rows not there yet; return how many were inserted."""
    inserted = 0
    with conn.transaction():
        for r in found:
            cursor = conn.execute(
                "INSERT INTO serving.thresholds (month, investor, pd_version, lgd_version,"
                " rule_version, threshold, k, eligible) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
                " ON CONFLICT DO NOTHING",
                (r.month, r.investor, r.pd_version, r.lgd_version, r.rule_version, r.threshold,
                 r.k, r.eligible),
            )  # fmt: skip
            inserted += cursor.rowcount
    return inserted


def ensure(conn: Connection[Any], period: date, prefix: str = "") -> list[Row]:
    """The thresholds of the month after ``period`` for the champions now (T64.1).

    Nothing while there is no champion pair with its rule. Rows already stored for this
    month, pair and rule are left as they are (T64.2).
    """
    found = champions(prefix)
    if found is None:
        log.info("thresholds: no champion pair with its rule at %s", period)
        return []
    scored, listed = month_scores(conn, period, found)
    out = rows(next_month(period), scored, listed, found)
    write(conn, out)
    log.info("thresholds of %s: %s", next_month(period), out)
    return out


def latest_month(conn: Connection[Any]) -> date | None:
    """The newest month with thresholds: the month the investor acts on next."""
    row = conn.execute("SELECT max(month) FROM serving.thresholds").fetchone()
    return None if row is None else row[0]


def after_change(conn: Connection[Any], prefix: str = "") -> list[Row]:
    """The thresholds of the newest month for the champions now, after a champion changed
    outside the monthly flow (D-225, E-121): a rollback.

    The flow writes the thresholds of the next month at its end, for the champions then;
    a champion moved after that leaves that month with no threshold for the pair the API
    now serves, and the investor would buy nothing. The newest month with thresholds is
    the next one, so the system does not read the clock of the world (D-043). Nothing
    before the first thresholds.
    """
    month = latest_month(conn)
    if month is None:
        log.info("thresholds: none yet, nothing to recompute")
        return []
    return ensure(conn, previous(month), prefix)


def rollback(
    conn: Connection[Any], model: str, prefix: str = "", training_sets: str | None = None
) -> tuple[str, str, list[Row]]:
    """``make rollback`` (D-090): put back the champion before the current one of
    ``model``, record the alert, make the buy rule match the new pair, and write the
    thresholds of the next month for that pair (D-225, E-121).

    Without the last two steps the API would serve a pair with no rule and no threshold
    until the next monthly flow: no loan could pass and the investor would buy nothing.
    ``training_sets`` is where the training sets are, as for the monthly flow.
    """
    name = f"{prefix}{model}"
    rule_name = f"{prefix}{buy_rule.NAME}"
    before_rule = registry.champion(rule_name)
    current, before = registry.rollback(
        name, notify=lambda c, p: alerts.record(alerts.rolled_back(name, c, p))
    )
    where = training_sets or files.location(ROOT.name)
    rule, moved = _rule_for_pair(conn, prefix, before_rule, where)
    if moved and rule is not None and before_rule is not None:
        # The rule follows the pair back: the same kind of alert, so that it is never
        # merged with the promotion the rule may have had before (D-108).
        alerts.record(alerts.rolled_back(rule_name, before_rule, rule))
    return current, before, after_change(conn, prefix)


def _rule_for_pair(
    conn: Connection[Any], prefix: str, current: str | None, training_sets: str
) -> tuple[str | None, bool]:
    """The rule of the champion pair: one already registered (D-101), or else fitted on
    the training set of the rule it replaces, as the monthly flow would (D-120)."""
    rule, moved = buy_rule.reuse(prefix)
    if rule is not None or current is None:
        return rule, moved
    training_set = buy_rule.load(f"{prefix}{buy_rule.NAME}", current).training_set
    store = store_for(training_sets)
    return buy_rule.update(
        training_set,
        read_features(conn, store, training_set),
        read_evaluation(conn, store, training_set),
        prefix=prefix,
        commit=git_commit(),
    )
