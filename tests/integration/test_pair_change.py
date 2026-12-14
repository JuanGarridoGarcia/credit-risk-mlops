"""T66.9: where the measurement takes the scores of the month before from (D-318), on a
migrated Postgres. Approved by Juan on 2026-12-13.

The threshold of a month comes from the scores of the month before as the pair that served
the month gives them. When that pair also served the month before, the scores are in
``monitoring.business_scores``; when the pair changed, they come from the file taken on the
rehearsal, which must name that pair and hold decisions only.
"""

import json
from datetime import date
from pathlib import Path

import numpy as np
import polars as pl
import pytest
from psycopg import Connection as PgConnection

from credit_risk import value
from credit_risk.simulator import business_value, pair_change

pytestmark = pytest.mark.integration

OLD = ("pd-1", "lgd-1", "1")
NEW = ("pd-2", "lgd-2", "2")
FIRST, SAME, CHANGED = date(2015, 2, 1), date(2015, 3, 1), date(2015, 4, 1)
K = 4


@pytest.fixture
def bdb(db: PgConnection) -> PgConnection:
    """The migrated database with the tables of the business value emptied too."""
    db.execute(
        "TRUNCATE serving.purchases, serving.predictions, serving.requests, "
        "serving.thresholds, monitoring.business, monitoring.business_scores"
    )
    return db


def _scores(seed: int, n: int = 12) -> pl.DataFrame:
    rng = np.random.default_rng(seed)
    return pl.DataFrame(
        {
            "id": np.arange(seed * 100, seed * 100 + n, dtype=np.int64),
            "model": rng.normal(0.05, 0.02, n),
            "grade": rng.normal(0.04, 0.01, n),
            "random": rng.uniform(0, 1, n),
        }
    )


def _store(conn: PgConnection, month: date, pair: tuple[str, str, str], scores: pl.DataFrame,
           *, listed: bool = True) -> None:  # fmt: skip
    """``scores`` as the business scores of ``month`` under ``pair`` (and its listings)."""
    for row in scores.iter_rows(named=True):
        if listed:
            load = conn.execute(
                "INSERT INTO ops.ingest_log (stream, layer, period, status, rows_in_file,"
                " rows_loaded) VALUES ('listings', 'clean', %s, 'loaded', 0, 0)"
                " RETURNING load_id",
                (month,),
            ).fetchone()
            assert load is not None
            conn.execute(
                "INSERT INTO clean.listings (period, load_id, id, term, int_rate, grade,"
                " issue_d) VALUES (%s, %s, %s, 36, 0.12, 'B', %s)",
                (month, load[0], row["id"], month),
            )
        conn.execute(
            "INSERT INTO monitoring.business_scores (month, loan_id, pd_version, lgd_version,"
            " rule_version, model, grade, random) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (month, row["id"], *pair, row["model"], row["grade"], row["random"]),
        )


def _thresholds(conn: PgConnection, month: date, pair: tuple[str, str, str],
                before: pl.DataFrame, aim: float) -> None:  # fmt: skip
    """The thresholds the system stored for ``month`` at ``aim``, from ``before``."""
    for investor in ("model", "grade", "random"):
        values = before[investor].drop_nulls().to_numpy()
        conn.execute(
            "INSERT INTO serving.thresholds (month, investor, pd_version, lgd_version,"
            " rule_version, threshold, k, eligible) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (month, investor, *pair, value.threshold(values, K, aim), K, len(values)),
        )


def _file(lists: Path, month: date, pair: tuple[str, str, str], scores: pl.DataFrame) -> Path:
    lists.mkdir(parents=True, exist_ok=True)
    path = lists / pair_change.file_name(month)
    scores.write_parquet(path)
    entries = [{"month": month.isoformat(), "investor": i, "file": path.name, "pair": list(pair)}
               for i in ("model", "grade", "random")]  # fmt: skip
    (lists / pair_change.SUMMARY).write_text(json.dumps(entries))
    return path


def _loans(month: date, pair: tuple[str, str, str]) -> pl.DataFrame:
    """One loan of ``month`` served by ``pair``, its scores far from any threshold."""
    return pl.DataFrame(
        [(month, *pair, 10.0, 10.0, 0.999)],
        schema={"issue_d": pl.Date, "pd_version": pl.String, "lgd_version": pl.String,
                "rule_version": pl.String, "model": pl.Float64, "grade": pl.Float64,
                "random": pl.Float64},
        orient="row",
    )  # fmt: skip


# T66.9
def test_the_scores_of_the_month_before_come_from_the_system_or_from_the_file_of_the_pair(
    bdb: PgConnection, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    first, same, changed = _scores(1), _scores(2), _scores(3)
    _store(bdb, FIRST, OLD, first)
    _store(bdb, SAME, OLD, same)
    _store(bdb, CHANGED, NEW, changed)
    rescored = same.with_columns(pl.col("model") + 0.01, pl.col("grade") - 0.005)
    _thresholds(bdb, SAME, OLD, first, 1.0)
    _thresholds(bdb, CHANGED, NEW, rescored, 1.0)
    lists = tmp_path / "lists"

    # The same pair served the month before: its business scores, nothing else read.
    assert pair_change.changed(bdb, [SAME, CHANGED]) == [CHANGED]
    got = business_value.scores_before(bdb, SAME, OLD, lists)
    assert got.sort("id").equals(first.sort("id"))
    cut = business_value.aimed(bdb, _loans(SAME, OLD), photo=1.0, lists=lists)
    # The measurement decides on scores rounded to 5 decimals (E-206).
    assert cut["model"][SAME] == value.threshold(first["model"].round(5).to_numpy(), K, value.AIM)

    # The pair changed and there is no file: the measurement stops before any outcome.
    with pytest.raises(pair_change.PairChangeError, match="no "):
        business_value.aimed(bdb, _loans(CHANGED, NEW), photo=1.0, lists=lists)

    def never(*_: object) -> object:
        raise AssertionError("an outcome was read")

    monkeypatch.setattr(business_value, "final_outcomes", never)
    with pytest.raises(pair_change.PairChangeError):
        business_value.measure(bdb, pl.LazyFrame(), resamples=2, window=[SAME, CHANGED],
                               photo=1.0, lists=lists)  # fmt: skip

    # With the file of the new pair: its scores, checked against what the system stored.
    _file(lists, CHANGED, NEW, rescored)
    cut = business_value.aimed(bdb, _loans(CHANGED, NEW), photo=1.0, lists=lists)
    for investor in ("model", "grade", "random"):
        values = rescored[investor].round(5).to_numpy()
        assert cut[investor][CHANGED] == value.threshold(values, K, value.AIM), investor

    # A file of another pair, or one holding more than decisions, is refused.
    _file(lists, CHANGED, OLD, rescored)
    with pytest.raises(pair_change.PairChangeError, match="pair"):
        business_value.aimed(bdb, _loans(CHANGED, NEW), photo=1.0, lists=lists)
    _file(lists, CHANGED, NEW, rescored.with_columns(pl.lit(1000.0).alias("total_pymnt")))
    with pytest.raises(pair_change.PairChangeError, match="decisions"):
        business_value.aimed(bdb, _loans(CHANGED, NEW), photo=1.0, lists=lists)

    # A file that does not give back the stored threshold stops the measurement.
    _file(lists, CHANGED, NEW, same)
    with pytest.raises(pair_change.PairChangeError, match="give back"):
        business_value.aimed(bdb, _loans(CHANGED, NEW), photo=1.0, lists=lists)
