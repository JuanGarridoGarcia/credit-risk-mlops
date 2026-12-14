"""Business value: how much the models earn against not using them (F7b, D-300 to D-311).

Four investors play by the same rules (D-300, D-302): each month every one of them buys K
notes of 25 dollars, the ones it scores best. A loan is decided when it is listed (D-008):
the threshold of a month is the score that would have let K loans through in the month
before (D-304); loans at or above it are bought in listing order (ids) until K. The oracle,
a ceiling only, takes the K best of the month directly.

Results are given as an annual return, the internal rate of return of the monthly cash
flows, and in dollars on a reference portfolio (D-301). The data has no payment history,
so the cash flows of each note are reconstructed from its totals and the date of its last
payment. The uncertainty of the headline, model against grade, is a paired bootstrap of the
loans within each month, with the months won; the verdict is fixed in advance (D-306).
"""

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from typing import Any, Final

import numpy as np
import numpy.typing as npt
import polars as pl

from credit_risk.business import NOTE, scheduled_interest
from credit_risk.compare import percentiles
from credit_risk.validation.contract import CHARGE_OFF_LAG_MONTHS

#: The reference portfolio of the headline, in dollars (D-301).
REFERENCE: Final = 100_000.0
#: Resamples of the bootstrap (D-306).
RESAMPLES: Final = 1_000
#: Shortfall of K allowed (D-310): mean monthly shortfall of each investor, and the gap of
#: money invested between the model and the grade.
MAX_SHORTFALL: Final = 0.05
MAX_INVESTED_GAP: Final = 0.02
#: The threshold aims at this many times K and buying still stops at K (D-317; it replaces
#: the fallback of 1.1 of D-310, which the check of the golden photo showed too small).
AIM: Final = 1.4
#: The verdicts of D-306.
WINS: Final = "wins"
NO_EVIDENCE: Final = "no evidence of improvement"
#: The investors of the ladder (D-300).
RANDOM, GRADE, MODEL, ORACLE = "random", "grade", "model", "oracle"

Array = npt.NDArray[np.float64]


def month_index(d: date) -> int:
    """Months since year 0: consecutive months differ by one."""
    return d.year * 12 + d.month - 1


# ---------------------------------------------------------------------------------------
# Cash flows and the internal rate of return (D-301)
# ---------------------------------------------------------------------------------------


def instalment(int_rate: float, term: int) -> float:
    """Monthly payment of a fully amortised loan of 1 dollar; ``int_rate`` in percent a year."""
    rate = int_rate / 1200
    return rate / (1 - (1 + rate) ** -term) if rate > 0 else 1 / term


def note_flows(
    *,
    issue_d: date,
    int_rate: float,
    term: int,
    funded_amnt: float,
    total_pymnt: float,
    recoveries: float,
    collection_recovery_fee: float,
    last_pymnt_d: date | None,
) -> dict[int, float]:
    """The reconstructed cash flows of one 25 dollar note, by month index (D-301).

    Minus 25 dollars in the month of issue. The borrower's payments (``total_pymnt`` less
    ``recoveries``) come as the scheduled instalment every month from the next one up to
    ``last_pymnt_d``, the last month taking the rest; when they fall short of the scheduled
    instalments they are spread evenly over those months. Recoveries less the collection fee,
    which have no date, come in the estimated charge-off month: ``last_pymnt_d`` + 5, or the
    month of issue + 5 for a loan that never paid (data audit, section 4.2). A loan paid off
    in its month of issue is paid in the next one (E-109). The total received equals
    :func:`credit_risk.business.received`.
    """
    share = NOTE / funded_amnt
    start = month_index(issue_d)
    flows: dict[int, float] = {start: -NOTE}
    payments = share * (total_pymnt - recoveries)
    recovered = share * (recoveries - collection_recovery_fee)
    if last_pymnt_d is None:
        last = start
        if payments:
            raise ValueError("a loan with payments has no date of last payment")
    else:
        if month_index(last_pymnt_d) < start:
            raise ValueError("the last payment is before the month of issue")
        # A loan paid off in its month of issue (0.66% of the resolved loans): its payment
        # counts in the next month, the first a monthly calendar allows (E-109).
        last = max(month_index(last_pymnt_d), start + 1)
        months = last - start
        scheduled = NOTE * instalment(int_rate, term)
        if payments >= (months - 1) * scheduled:
            for m in range(start + 1, last):
                flows[m] = scheduled
            flows[last] = payments - (months - 1) * scheduled
        else:
            for m in range(start + 1, last + 1):
                flows[m] = payments / months
    if recovered:
        when = last + CHARGE_OFF_LAG_MONTHS
        flows[when] = flows.get(when, 0.0) + recovered
    return flows


def monthly_irr(flows: Array) -> float:
    """The monthly rate that sets the present value of ``flows`` (one per month) to zero.

    Newton's method from 1% a month, checked, with bisection on (-100%, +100%) a month as the
    fallback. Nothing ever received gives -100%.
    """
    flows = np.asarray(flows, dtype=np.float64)
    if not np.any(flows > 0):
        return -1.0
    t = np.arange(len(flows), dtype=np.float64)

    def npv(rate: float) -> float:
        return float(flows @ (1 + rate) ** -t)

    rate = 0.01
    for _ in range(50):
        slope = float(-(t * flows) @ (1 + rate) ** (-t - 1))
        if slope == 0 or not math.isfinite(slope):
            break
        step = npv(rate) / slope
        rate -= step
        if not -0.999_999 < rate < 1.0:
            break
        if abs(step) < 1e-14:
            return rate
    low, high = -0.999_999, 1.0
    f_low = npv(low)
    if f_low * npv(high) > 0:
        raise ValueError("the cash flows have no rate of return in range")
    for _ in range(100):
        mid = (low + high) / 2
        f_mid = npv(mid)
        if f_low * f_mid <= 0:
            high = mid
        else:
            low, f_low = mid, f_mid
    return (low + high) / 2


def annual(monthly: float) -> float:
    """``(1 + monthly)^12 - 1``."""
    return float((1 + monthly) ** 12 - 1)


def portfolio_flows(notes: Sequence[Mapping[int, float]], idle: Mapping[int, float]) -> Array:
    """The flows of a portfolio, month by month from its first month.

    ``idle`` is the money left uninvested by a shortfall of K, by month: it goes out in its
    month and comes back unchanged in the last month of the portfolio, so it earns zero
    (D-302).
    """
    months = [m for flows in notes for m in flows] + [m for m, v in idle.items() if v]
    if not months:
        return np.zeros(0)
    first, last = min(months), max(months)
    out = np.zeros(last - first + 1)
    for flows in notes:
        for m, v in flows.items():
            out[m - first] += v
    for m, v in idle.items():
        out[m - first] -= v
        out[last - first] += v
    return out


def annual_return(notes: Sequence[Mapping[int, float]], idle: Mapping[int, float]) -> float:
    """Annual return of a portfolio of notes and idle money (D-301)."""
    flows = portfolio_flows(notes, idle)
    return annual(monthly_irr(flows)) if flows.size else 0.0


def dollars(annual_rate: float) -> float:
    """What a year at ``annual_rate`` earns on the reference portfolio."""
    return REFERENCE * annual_rate


def headline(model: float, grade: float) -> float:
    """Dollars a year the model earns over the grade on the reference portfolio (D-301)."""
    return REFERENCE * (model - grade)


# ---------------------------------------------------------------------------------------
# The cap and the four investors (D-302, D-304)
# ---------------------------------------------------------------------------------------


def threshold(previous: Array, k: int, aim: float = 1.0) -> float:
    """The score that would have let ``ceil(aim x k)`` loans through in the month before.

    ``previous`` holds the scores of the eligible loans of the month before. With fewer
    loans than that, everything passes.
    """
    # Rounded first: 1.1 x 50 is 55.00000000000001 in floating point, and its ceiling 56 (E-204).
    wanted = math.ceil(round(aim * k, 9))
    scores = np.sort(np.asarray(previous, dtype=np.float64)[~np.isnan(previous)])[::-1]
    if wanted == 0:
        return math.inf
    if len(scores) < wanted:
        return -math.inf
    return float(scores[wanted - 1])


def fill(month: pl.DataFrame, cut: float, k: int) -> pl.DataFrame:
    """The loans of one month bought: score at or above ``cut``, in id order, at most ``k``.

    ``month`` has ``id`` and ``score``; a missing score is never bought.
    """
    return (
        month.filter(pl.col("score").is_not_null() & ~pl.col("score").is_nan())
        .filter(pl.col("score") >= cut)
        .sort("id", maintain_order=True)
        .head(k)
    )


def thresholds(
    scored: pl.DataFrame, months: Sequence[date], k: Mapping[date, int], aim: float = 1.0
) -> dict[date, float]:
    """The threshold of each month, from the scores of the month before (D-304).

    ``scored`` has ``issue_d`` (first of the month) and ``score`` for the eligible loans of
    the months and of the month before the first.
    """
    out = {}
    for m in months:
        before = date(m.year - 1, 12, 1) if m.month == 1 else date(m.year, m.month - 1, 1)
        prev = scored.filter(pl.col("issue_d") == before)["score"].to_numpy()
        out[m] = threshold(np.asarray(prev, dtype=np.float64), k[m], aim)
    return out


def buy_by_threshold(
    scored: pl.DataFrame, cuts: Mapping[date, float], k: Mapping[date, int]
) -> pl.DataFrame:
    """Every month of ``cuts``: the loans bought with that month's threshold, up to K."""
    parts = [fill(scored.filter(pl.col("issue_d") == m), cut, k[m]) for m, cut in cuts.items()]
    return pl.concat(parts) if parts else scored.head(0)


def random_scores(ids: pl.Series, seed: int) -> pl.Series:
    """A random score for each loan, the same for the same seed (D-300)."""
    rng = np.random.default_rng(seed)
    order = np.argsort(ids.to_numpy(), kind="stable")
    scores = np.empty(len(ids))
    scores[order] = rng.random(len(ids))
    return pl.Series("score", scores)


def oracle(realised: pl.DataFrame, months: Sequence[date], k: Mapping[date, int]) -> pl.DataFrame:
    """The ceiling: the K loans of each month with the highest realised return.

    ``realised`` has ``id``, ``issue_d`` and ``score`` = the note's realised annual return.
    """
    parts = [
        realised.filter(pl.col("issue_d") == m)
        .sort(["score", "id"], descending=[True, False])
        .head(k[m])
        for m in months
    ]
    return pl.concat(parts) if parts else realised.head(0)


@dataclass(frozen=True)
class Shortfall:
    """The check of D-310, from counts only."""

    mean: dict[str, float]
    invested_gap: float

    @property
    def passed(self) -> bool:
        return (
            all(v <= MAX_SHORTFALL for v in self.mean.values())
            and self.invested_gap <= MAX_INVESTED_GAP
        )


def shortfall(bought: Mapping[str, Mapping[date, int]], k: Mapping[date, int]) -> Shortfall:
    """Mean monthly shortfall ``(K - bought) / K`` of each investor, and the gap of money
    invested between model and grade, over the grade's (D-310). Counts only, no outcomes."""
    months = [m for m in k if k[m] > 0]
    mean = {
        name: float(np.mean([(k[m] - counts.get(m, 0)) / k[m] for m in months])) if months else 0.0
        for name, counts in bought.items()
    }
    gap = 0.0
    if MODEL in bought and GRADE in bought:
        model, grade = sum(bought[MODEL].values()), sum(bought[GRADE].values())
        gap = abs(model - grade) / grade if grade else (0.0 if model == 0 else math.inf)
    return Shortfall(mean, gap)


# ---------------------------------------------------------------------------------------
# Uncertainty and the verdict (D-306)
# ---------------------------------------------------------------------------------------


def verdict(low: float, months_won: int, months: int) -> str:
    """The model wins only if the 95% interval of the annual difference against the grade
    is above zero and it wins more than half of the months (D-306)."""
    return WINS if low > 0 and months_won > months / 2 else NO_EVIDENCE


def months_won(model: Mapping[date, float], grade: Mapping[date, float]) -> int:
    """Months in which the annual return of the model's purchases beats the grade's; a tie
    is not a win."""
    return sum(1 for m in model if model[m] > grade[m])


@dataclass(frozen=True)
class Comparison:
    """The headline: the model against the grade, with its verdict (D-306)."""

    difference: float
    low: float
    high: float
    months_won: int
    months: int
    dollars: float

    @property
    def verdict(self) -> str:
        return verdict(self.low, self.months_won, self.months)


@dataclass(frozen=True)
class Investor:
    """What one investor's purchases realised (descriptive, no verdict)."""

    name: str
    notes: int
    invested: float
    annual_return: float
    dollars: float


class Market:
    """The eligible loans of the window, their note flows and the scores of each investor.

    ``loans`` has ``id``, ``issue_d`` (first of the month) and one score column per
    investor. ``flows`` maps each id to its note's cash flows (:func:`note_flows`); they are
    held as one row per loan over the months of the window, so a portfolio is a sum of rows.
    """

    def __init__(
        self,
        loans: pl.DataFrame,
        flows: Mapping[int, Mapping[int, float]],
        months: Sequence[date],
        k: Mapping[date, int],
    ) -> None:
        self.loans = loans.sort("id").with_columns(row=pl.int_range(pl.len()))
        self.months = list(months)
        self.k = dict(k)
        ids = self.loans["id"].to_list()
        span = [m for i in ids for m in flows[i]] + [month_index(m) for m in self.months]
        self.first = min(span)
        self.matrix = np.zeros((len(ids), max(span) - self.first + 1))
        for row, i in enumerate(ids):
            for m, v in flows[i].items():
                self.matrix[row, m - self.first] += v

    def scored(self, name: str, loans: pl.DataFrame | None = None) -> pl.DataFrame:
        source = self.loans if loans is None else loans
        return source.select("id", "issue_d", "row", pl.col(name).alias("score"))

    def bought(self, name: str, cuts: Mapping[date, float]) -> pl.DataFrame:
        return buy_by_threshold(self.scored(name), cuts, self.k)

    def holding(self, ids: Sequence[int], name: str = MODEL) -> pl.DataFrame:
        """The loans of the market among ``ids``, as :meth:`bought` gives them: the notes
        bought that the market knows the outcome of. A note bought whose outcome is not
        known counts as idle money (D-314)."""
        return self.scored(name).filter(pl.col("id").is_in(list(ids)))

    def rate(self, bought: pl.DataFrame, months: Sequence[date] | None = None) -> float:
        """Annual return of ``bought`` with the idle money of ``months`` (all by default)."""
        months = self.months if months is None else months
        rows = bought["row"].to_numpy()
        flows = self.matrix[rows].sum(axis=0) if rows.size else np.zeros(self.matrix.shape[1])
        counts = dict(bought.group_by("issue_d").len().iter_rows()) if rows.size else {}
        last = int(np.flatnonzero(flows)[-1]) if np.any(flows) else 0
        for m in months:
            idle = NOTE * (self.k[m] - counts.get(m, 0))
            if idle:
                at = month_index(m) - self.first
                flows[at] -= idle
                last = max(last, at)
                flows[last] += idle
        nonzero = np.flatnonzero(flows)
        if not nonzero.size:
            return 0.0
        return annual(monthly_irr(flows[nonzero[0] :]))

    def investor(self, name: str, bought: pl.DataFrame) -> Investor:
        rate = self.rate(bought)
        return Investor(name, bought.height, NOTE * bought.height, rate, dollars(rate))

    def by_month(self, bought: pl.DataFrame) -> dict[date, float]:
        """Annual return of each month's purchases, with that month's idle money."""
        return {m: self.rate(bought.filter(pl.col("issue_d") == m), [m]) for m in self.months}

    def compare(
        self,
        cuts: Mapping[str, Mapping[date, float]],
        resamples: int = RESAMPLES,
        seed: int = 0,
    ) -> Comparison:
        """Model against grade: the annual difference, its 95% bootstrap interval, the
        months won (D-306). The thresholds and K stay fixed in every resample."""
        model, grade = self.bought(MODEL, cuts[MODEL]), self.bought(GRADE, cuts[GRADE])
        difference = self.rate(model) - self.rate(grade)
        draws = self.bootstrap(cuts, resamples, seed)
        low, high = (float(q) for q in np.percentile(draws, [2.5, 97.5]))
        won = months_won(self.by_month(model), self.by_month(grade))
        return Comparison(difference, low, high, won, len(self.months), headline(difference, 0.0))

    def resample(self, rng: np.random.Generator) -> pl.DataFrame:
        """The loans drawn with replacement within each month, each month keeping its count."""
        parts = []
        for m in self.months:
            month = self.loans.filter(pl.col("issue_d") == m)
            picks = rng.integers(0, month.height, month.height)
            parts.append(month[picks].with_columns(draw=pl.Series(np.arange(month.height))))
        return pl.concat(parts).sort(["id", "draw"])

    def bootstrap(
        self, cuts: Mapping[str, Mapping[date, float]], resamples: int, seed: int
    ) -> Array:
        """The annual difference model minus grade in each resample."""
        rng = np.random.default_rng(seed)
        out = np.empty(resamples)
        for r in range(resamples):
            sample = self.resample(rng)
            model = buy_by_threshold(self.scored(MODEL, sample), cuts[MODEL], self.k)
            grade = buy_by_threshold(self.scored(GRADE, sample), cuts[GRADE], self.k)
            out[r] = self.rate(model) - self.rate(grade)
        return out


def share_of_ceiling(model: float, random: float, ceiling: float) -> float:
    """``(model - random) / (oracle - random)`` (D-300)."""
    return (model - random) / (ceiling - random) if ceiling != random else math.nan


# ---------------------------------------------------------------------------------------
# The corrected score (D-303, D-309)
# ---------------------------------------------------------------------------------------

#: Grades with few loans share one cell of the corrections, as the segments of D-081.
POOLED: Final = {"F": "FG", "G": "FG"}
#: Columns the corrections are estimated from: the closed loans of a training set.
CORRECTION_COLUMNS: Final = ("id", "term", "grade", "int_rate", "label", "funded_amnt",
                             "total_rec_int")  # fmt: skip


def cell(grade: str) -> str:
    """The cell of the corrections a grade belongs to."""
    return POOLED.get(grade, grade)


@dataclass(frozen=True)
class Share:
    """One estimated share of the scheduled interest, with its 95% bootstrap interval."""

    value: float
    low: float
    high: float
    loans: int


@dataclass(frozen=True)
class Corrections:
    """``a`` and ``c`` by term and cell of grade (D-309).

    ``a``: the share of the scheduled interest collected by loans that paid (prepayments
    cut it); ``c``: the share collected by loans that defaulted, before defaulting. Each
    term also has a pooled value, used for a grade its training set did not hold.
    """

    paid: Mapping[tuple[int, str], Share]
    defaulted: Mapping[tuple[int, str], Share]
    paid_by_term: Mapping[int, Share]
    defaulted_by_term: Mapping[int, Share]

    def shares(self, term: int, grade: str) -> tuple[float, float]:
        key = (int(term), cell(grade))
        a = self.paid.get(key) or self.paid_by_term.get(int(term))
        c = self.defaulted.get(key) or self.defaulted_by_term.get(int(term))
        return (a.value if a else 1.0, c.value if c else 0.0)

    def expected_return(
        self, pd_: Array, lgd: Array, int_rate: Array, term: Array, grade: Sequence[str]
    ) -> Array:
        """``I x [(1 - PD) x a + PD x c] - PD x LGD`` for each loan (D-309); NaN where the
        PD or the LGD is missing."""
        interest = scheduled_interest(np.asarray(int_rate, np.float64), np.asarray(term))
        pairs = [self.shares(int(t), str(g)) for t, g in zip(term, grade, strict=True)]
        a = np.array([p[0] for p in pairs], dtype=np.float64)
        c = np.array([p[1] for p in pairs], dtype=np.float64)
        return corrected_return(np.asarray(pd_, np.float64), np.asarray(lgd, np.float64),
                                interest, a, c)  # fmt: skip


def corrected_return(pd_: Array, lgd: Array, interest: Array, a: Array, c: Array) -> Array:
    """``I x [(1 - PD) x a + PD x c] - PD x LGD`` (D-309); D-084 is ``a = 1``, ``c = 0``."""
    return np.asarray(interest * ((1 - pd_) * a + pd_ * c) - pd_ * lgd, dtype=np.float64)


def _share(collected: Array, owed: Array, rng: np.random.Generator, resamples: int) -> Share:
    """Ratio of sums ``collected / owed`` with a bootstrap interval over the loans."""
    n = len(owed)
    value = float(collected.sum() / owed.sum()) if n and owed.sum() else math.nan
    if n == 0:
        return Share(math.nan, math.nan, math.nan, 0)
    draws = np.empty(resamples)
    for r in range(resamples):
        picks = rng.integers(0, n, n)
        total = owed[picks].sum()
        draws[r] = collected[picks].sum() / total if total else math.nan
    low, high = percentiles(draws, [2.5, 97.5], "a share of interest")
    return Share(value, low, high, n)


def estimate(loans: pl.DataFrame, *, seed: int = 0, resamples: int = RESAMPLES) -> Corrections:
    """Estimate ``a`` and ``c`` from closed loans (D-309): ratio of sums of the interest
    collected over the interest scheduled, by term and cell, F and G together.

    ``loans`` has the columns of :data:`CORRECTION_COLUMNS`; ``label`` is 1 for a default,
    0 for a loan that paid, null for one still open (left out).
    """
    closed = loans.filter(pl.col("label").is_not_null())
    interest = scheduled_interest(closed["int_rate"].to_numpy(), closed["term"].to_numpy())
    closed = closed.with_columns(
        cell=pl.col("grade").replace(POOLED),
        owed=pl.col("funded_amnt") * pl.Series(interest),
    )
    rng = np.random.default_rng(seed)

    def shares(frame: pl.DataFrame, keys: list[str]) -> dict[Any, Share]:
        out: dict[Any, Share] = {}
        for key, group in sorted(frame.group_by(keys), key=lambda kv: tuple(map(str, kv[0]))):
            k = tuple(int(x) if isinstance(x, int) else str(x) for x in key)
            out[k if len(k) > 1 else k[0]] = _share(
                group["total_rec_int"].to_numpy().astype(np.float64),
                group["owed"].to_numpy().astype(np.float64),
                rng,
                resamples,
            )
        return out

    paid, bad = closed.filter(pl.col("label") == 0), closed.filter(pl.col("label") == 1)
    return Corrections(
        paid=shares(paid, ["term", "cell"]),
        defaulted=shares(bad, ["term", "cell"]),
        paid_by_term=shares(paid, ["term"]),
        defaulted_by_term=shares(bad, ["term"]),
    )
