"""T60 to T62: the business value of F7b (D-300 to D-311), by hand and on made-up loans."""

import inspect
import math
from datetime import date

import numpy as np
import polars as pl
import pytest

from credit_risk import value
from credit_risk.business import NOTE, expected_return, received, scheduled_interest
from credit_risk.value import (
    GRADE,
    MODEL,
    NO_EVIDENCE,
    ORACLE,
    RANDOM,
    WINS,
    Comparison,
    Investor,
    Market,
    annual,
    annual_return,
    buy_by_threshold,
    dollars,
    fill,
    headline,
    instalment,
    month_index,
    monthly_irr,
    months_won,
    note_flows,
    oracle,
    portfolio_flows,
    random_scores,
    share_of_ceiling,
    shortfall,
    threshold,
    thresholds,
    verdict,
)


def _add(d: date, months: int) -> date:
    i = month_index(d) + months
    return date(i // 12, i % 12 + 1, 1)


def _irr_by_roots(flows: list[float]) -> float:
    """Monthly IRR from the one real root in (0, 1.5] of the polynomial in x = 1 / (1 + r)."""
    roots = np.roots(flows[::-1])
    real = [x.real for x in roots if abs(x.imag) < 1e-12 and 0 < x.real <= 1.5]
    assert len(real) == 1
    return float(1 / real[0] - 1)


ISSUE = date(2015, 2, 1)


# T60.1
def test_a_loan_paid_on_schedule_returns_its_rate() -> None:
    p = instalment(12.0, 36)
    flows = note_flows(
        issue_d=ISSUE,
        int_rate=12.0,
        term=36,
        funded_amnt=10_000.0,
        total_pymnt=36 * p * 10_000,
        recoveries=0.0,
        collection_recovery_fee=0.0,
        last_pymnt_d=_add(ISSUE, 36),
    )
    start = month_index(ISSUE)
    assert flows[start] == -NOTE
    assert [flows[start + m] for m in range(1, 37)] == pytest.approx([NOTE * p] * 36)
    assert sum(v for v in flows.values() if v > 0) == pytest.approx(36 * p * NOTE)
    vector = portfolio_flows([flows], {})
    assert monthly_irr(vector) == pytest.approx(0.01, abs=1e-9)
    assert annual(monthly_irr(vector)) == pytest.approx(1.01**12 - 1, abs=1e-8)


# T60.2
def test_a_prepaid_loan() -> None:
    r, p = 0.01, instalment(12.0, 36)
    balance = (1 + r) ** 10 - p * ((1 + r) ** 10 - 1) / r  # owed after 10 instalments of 1 dollar
    total = (10 * p + balance * (1 + r)) * 10_000  # pays it all off in month 11
    flows = note_flows(
        issue_d=ISSUE,
        int_rate=12.0,
        term=36,
        funded_amnt=10_000.0,
        total_pymnt=total,
        recoveries=0.0,
        collection_recovery_fee=0.0,
        last_pymnt_d=_add(ISSUE, 11),
    )
    start = month_index(ISSUE)
    assert [flows[start + m] for m in range(1, 11)] == pytest.approx([NOTE * p] * 10)
    assert flows[start + 11] == pytest.approx(NOTE * balance * (1 + r))
    assert sum(v for v in flows.values() if v > 0) == pytest.approx(NOTE * total / 10_000)
    # Paying exactly what was owed earns the loan's rate, prepaid or not.
    assert monthly_irr(portfolio_flows([flows], {})) == pytest.approx(r, abs=1e-9)


# T60.3
def test_a_defaulted_loan_with_recoveries() -> None:
    p = instalment(12.0, 36)
    flows = note_flows(
        issue_d=ISSUE,
        int_rate=12.0,
        term=36,
        funded_amnt=10_000.0,
        total_pymnt=5 * p * 10_000 + 1_000,
        recoveries=1_000.0,
        collection_recovery_fee=100.0,
        last_pymnt_d=_add(ISSUE, 5),
    )
    start = month_index(ISSUE)
    by_hand = [-NOTE] + [NOTE * p] * 5 + [0.0] * 4 + [NOTE * 900 / 10_000]
    vector = portfolio_flows([flows], {})
    assert vector.tolist() == pytest.approx(by_hand)
    assert flows[start + 10] == pytest.approx(2.25)  # recoveries in last payment + 5
    assert monthly_irr(vector) == pytest.approx(_irr_by_roots(by_hand), abs=1e-9)
    assert annual(monthly_irr(vector)) < 0


# T60.4
def test_a_loan_that_never_paid() -> None:
    def never_paid(recoveries: float, fee: float) -> dict[int, float]:
        return note_flows(
            issue_d=ISSUE,
            int_rate=12.0,
            term=36,
            funded_amnt=10_000.0,
            total_pymnt=recoveries,
            recoveries=recoveries,
            collection_recovery_fee=fee,
            last_pymnt_d=None,
        )

    flows = never_paid(500.0, 50.0)
    start = month_index(ISSUE)
    assert flows == {start: -NOTE, start + 5: pytest.approx(NOTE * 450 / 10_000)}
    rate = annual(monthly_irr(portfolio_flows([flows], {})))
    assert rate == pytest.approx((1.125 / 25) ** (12 / 5) - 1, abs=1e-9)
    nothing = never_paid(0.0, 0.0)
    assert annual(monthly_irr(portfolio_flows([nothing], {}))) == -1.0


# T60.8
def test_a_loan_paid_off_in_its_month_of_issue() -> None:
    def paid_off(total: float, recoveries: float, fee: float, last: date) -> dict[int, float]:
        return note_flows(
            issue_d=ISSUE,
            int_rate=12.39,
            term=36,
            funded_amnt=5_500.0,
            total_pymnt=total,
            recoveries=recoveries,
            collection_recovery_fee=fee,
            last_pymnt_d=last,
        )

    start = month_index(ISSUE)
    # As in the real file (loan 33641416): 5,500 lent, 5,528.39 paid back in the same month.
    flows = paid_off(5_528.39, 0.0, 0.0, ISSUE)
    assert flows == {start: -NOTE, start + 1: pytest.approx(NOTE * 5_528.39 / 5_500)}
    rate = annual(monthly_irr(portfolio_flows([flows], {})))
    assert math.isfinite(rate)
    assert rate == pytest.approx((5_528.39 / 5_500) ** 12 - 1, abs=1e-9)
    # Charged off after a payment in its month of issue: recoveries 5 months after it.
    charged = paid_off(1_100.0, 1_000.0, 100.0, ISSUE)
    assert charged == {
        start: -NOTE,
        start + 1: pytest.approx(NOTE * 100 / 5_500),
        start + 6: pytest.approx(NOTE * 900 / 5_500),
    }
    assert math.isfinite(annual(monthly_irr(portfolio_flows([charged], {}))))
    # A last payment before the month of issue is impossible: refused.
    with pytest.raises(ValueError, match="before the month of issue"):
        paid_off(5_528.39, 0.0, 0.0, _add(ISSUE, -1))


# T60.5
def test_a_portfolio_adds_notes_by_month_and_idle_money_earns_zero() -> None:
    a = {10: -25.0, 11: 13.0, 12: 13.0}
    b = {11: -25.0, 12: 26.5}
    idle = {10: 25.0}  # one note not bought in month 10
    by_hand = [-25.0 - 25.0, 13.0 - 25.0, 13.0 + 26.5 + 25.0]
    assert portfolio_flows([a, b], idle).tolist() == pytest.approx(by_hand)
    assert annual_return([a, b], idle) == pytest.approx(annual(_irr_by_roots(by_hand)), abs=1e-9)
    # Idle money pulls the return towards zero.
    assert 0 < annual_return([a, b], idle) < annual_return([a, b], {})


# T60.6
def test_dollars_on_the_reference_portfolio() -> None:
    assert dollars(0.05) == pytest.approx(5_000.0)
    assert headline(0.07, 0.05) == pytest.approx(2_000.0)
    assert headline(0.05, 0.07) == pytest.approx(-2_000.0)


def _loans(n: int, seed: int, months: list[date]) -> tuple[pl.DataFrame, pl.DataFrame]:
    """Made-up 36-month loans: a true PD, the rate a little above the risk, outcomes drawn
    from it; good loans pay on schedule, bad ones stop after 1 to 20 instalments."""
    rng = np.random.default_rng(seed)
    true_pd = rng.uniform(0.02, 0.45, n)
    rate = np.clip(6 + 30 * true_pd + rng.normal(0, 3, n), 5, 28)
    bad = rng.random(n) < true_pd
    paid = rng.integers(1, 21, n)
    issue = [months[i % len(months)] for i in range(n)]
    p = np.array([instalment(float(x), 36) for x in rate])
    funded = np.full(n, 10_000.0)
    recoveries = np.where(bad, funded * rng.uniform(0.0, 0.2, n), 0.0)
    total = np.where(bad, paid * p * funded + recoveries, 36 * p * funded)
    loans = pl.DataFrame(
        {
            "id": np.arange(n),
            "issue_d": issue,
            "int_rate": rate,
            "true_pd": true_pd,
            "label": bad.astype(int),
            "funded_amnt": funded,
            "total_pymnt": total,
            "recoveries": recoveries,
            "collection_recovery_fee": recoveries * 0.1,
            "last_pymnt_d": [
                _add(d, int(k) if b else 36) for d, k, b in zip(issue, paid, bad, strict=True)
            ],
        }
    )
    outcomes = loans.select("id", "label", "funded_amnt", "total_pymnt", "collection_recovery_fee")
    return loans, outcomes


def _flows(loans: pl.DataFrame) -> dict[int, dict[int, float]]:
    return {
        row["id"]: note_flows(
            issue_d=row["issue_d"],
            int_rate=row["int_rate"],
            term=36,
            funded_amnt=row["funded_amnt"],
            total_pymnt=row["total_pymnt"],
            recoveries=row["recoveries"],
            collection_recovery_fee=row["collection_recovery_fee"],
            last_pymnt_d=row["last_pymnt_d"],
        )
        for row in loans.iter_rows(named=True)
    }


# T60.7
def test_the_reconstructed_flows_add_up_to_what_f3_received() -> None:
    loans, outcomes = _loans(500, 7, [date(2015, m, 1) for m in range(2, 5)])
    flows = _flows(loans)
    values, _ = received(loans.select("id"), outcomes)
    totals = [sum(flows[i].values()) + NOTE for i in loans["id"]]
    assert totals == pytest.approx(values.tolist())


# T61.1
def test_the_threshold_comes_from_the_month_before() -> None:
    previous = np.array([0.5, 0.1, np.nan, 0.9, 0.3])
    assert threshold(previous, 2) == 0.5
    assert threshold(previous, 2, aim=1.1) == 0.3  # ceil(2.2) = 3 loans
    assert threshold(previous, 5) == -math.inf  # fewer eligible loans than K: all pass
    assert threshold(previous, 0) == math.inf
    jan, feb, mar = date(2015, 1, 1), date(2015, 2, 1), date(2015, 3, 1)
    scored = pl.DataFrame(
        {
            "id": [1, 2, 3, 4, 5, 6],
            "issue_d": [jan, jan, jan, feb, feb, mar],
            "score": [0.2, 0.8, 0.5, 0.1, 0.7, 0.9],
        }
    )
    cuts = thresholds(scored, [feb, mar], {feb: 2, mar: 1})
    assert cuts == {feb: 0.5, mar: 0.7}


# T61.2
def test_buying_in_listing_order_up_to_k_and_never_looking_ahead() -> None:
    feb, mar = date(2015, 2, 1), date(2015, 3, 1)
    month = pl.DataFrame({"id": [9, 3, 7, 1, 5], "score": [0.6, 0.6, 0.1, 0.6, None]})
    assert fill(month, 0.5, 2)["id"].to_list() == [1, 3]
    assert fill(month, 0.5, 10)["id"].to_list() == [1, 3, 9]
    loans = pl.DataFrame(
        {
            "id": [1, 2, 3, 4, 5, 6],
            "issue_d": [feb, feb, feb, mar, mar, mar],
            "score": [0.3, 0.9, 0.6, 0.2, 0.8, 0.4],
        }
    )
    cuts, k = {feb: 0.5}, {feb: 1, mar: 1}
    bought = buy_by_threshold(loans, cuts, k)
    assert bought["id"].to_list() == [2]
    later = loans.with_columns(
        score=pl.when(pl.col("issue_d") == mar).then(-pl.col("score")).otherwise(pl.col("score"))
    )
    assert buy_by_threshold(later, cuts, k)["id"].to_list() == [2]
    jan = date(2015, 1, 1)
    history = pl.concat([pl.DataFrame({"id": [0], "issue_d": [jan], "score": [0.5]}), loans])
    assert thresholds(history, [feb], k) == thresholds(
        pl.concat([history, later.filter(pl.col("issue_d") == mar)]), [feb], k
    )


# T61.3
def test_the_random_investor() -> None:
    ids = pl.Series("id", np.arange(1_000))
    assert random_scores(ids, 1).equals(random_scores(ids, 1))
    assert not random_scores(ids, 1).equals(random_scores(ids, 2))
    assert random_scores(ids.reverse(), 1).reverse().equals(random_scores(ids, 1))
    months = [date(2015, m, 1) for m in range(1, 11)]
    loans, _ = _loans(20_000, 3, months)
    scored = loans.select("id", "issue_d", score=random_scores(loans["id"], 5))
    k = dict.fromkeys(months, 500)
    bought = buy_by_threshold(scored, thresholds(scored, months[1:], k), k)
    population = loans.filter(pl.col("issue_d").is_in(months[1:]))["label"].mean()
    rate = loans.filter(pl.col("id").is_in(bought["id"].implode()))["label"].mean()
    assert isinstance(rate, float)
    assert isinstance(population, float)
    error = math.sqrt(population * (1 - population) / bought.height)
    assert abs(rate - population) < 3 * error


def _market(n: int, seed: int) -> tuple[Market, list[date], dict[str, dict[date, float]]]:
    """A made-up market: the model knows the true PD, the grade a blurred one."""
    months = [date(2015, m, 1) for m in range(1, 11)]
    loans, _ = _loans(n, seed, months)
    rng = np.random.default_rng(seed + 100)
    interest = scheduled_interest(loans["int_rate"].to_numpy(), np.full(loans.height, 36))
    lgd = np.full(loans.height, 0.6)
    true_pd = loans["true_pd"].to_numpy()
    blurred = np.clip(true_pd + rng.normal(0, 0.15, loans.height), 0.01, 0.9)
    flows = _flows(loans)
    realised = [annual(monthly_irr(portfolio_flows([flows[i]], {}))) for i in loans["id"]]
    scored = loans.select("id", "issue_d").with_columns(
        pl.Series(MODEL, expected_return(true_pd, lgd, interest)),
        pl.Series(GRADE, expected_return(blurred, lgd, interest)),
        random_scores(loans["id"], 9).alias(RANDOM),
        pl.Series(ORACLE, realised),
    )
    window = months[1:]
    k = dict.fromkeys(months, n // len(months) // 10)
    market = Market(scored.filter(pl.col("issue_d").is_in(window)), flows, window, k)
    cuts = {
        name: thresholds(scored.select("id", "issue_d", score=name), window, k)
        for name in (MODEL, GRADE, RANDOM)
    }
    return market, window, cuts


# T61.4
def test_the_oracle_is_a_ceiling() -> None:
    market, window, cuts = _market(10_000, 4)
    best = oracle(market.scored(ORACLE), window, market.k)
    assert best.group_by("issue_d").len()["len"].to_list() == [market.k[window[0]]] * len(window)
    ceiling = market.by_month(best)
    for name in (MODEL, GRADE, RANDOM):
        others = market.by_month(market.bought(name, cuts[name]))
        assert all(ceiling[m] >= others[m] for m in window)


# T61.5
def test_grade_and_model_play_by_the_same_rules() -> None:
    market, window, cuts = _market(6_000, 5)
    # The same scores and thresholds buy the same loans, whoever the investor is.
    copy = market.loans.with_columns(pl.col(MODEL).alias(GRADE))
    a = buy_by_threshold(copy.select("id", "issue_d", "row", score=MODEL), cuts[MODEL], market.k)
    b = buy_by_threshold(copy.select("id", "issue_d", "row", score=GRADE), cuts[MODEL], market.k)
    assert a["id"].to_list() == b["id"].to_list()
    # Every investor buys only from the one set of eligible loans.
    eligible = set(market.loans["id"].to_list())
    for name in (MODEL, GRADE, RANDOM):
        assert set(market.bought(name, cuts[name])["id"].to_list()) <= eligible
    assert set(oracle(market.scored(ORACLE), window, market.k)["id"].to_list()) <= eligible


# T61.6
def test_the_shortfall_of_k_uses_counts_only() -> None:
    assert list(inspect.signature(shortfall).parameters) == ["bought", "k"]
    m1, m2 = date(2015, 2, 1), date(2015, 3, 1)
    k = {m1: 10, m2: 10}
    ok = shortfall({MODEL: {m1: 10, m2: 9}, GRADE: {m1: 10, m2: 10}}, k)
    assert ok.mean == {MODEL: pytest.approx(0.05), GRADE: 0.0}
    assert ok.invested_gap == pytest.approx(1 / 20)
    assert not ok.passed  # 5% gap of money invested > 2%
    close = shortfall({MODEL: {m1: 50, m2: 49}, GRADE: {m1: 50, m2: 50}}, {m1: 50, m2: 50})
    assert close.invested_gap == pytest.approx(0.01)
    assert close.passed
    short = shortfall({MODEL: {m1: 8, m2: 9}, GRADE: {m1: 8, m2: 9}}, k)
    assert short.mean[MODEL] == pytest.approx(0.15)
    assert not short.passed
    # The threshold aims at 1.4 x K (D-317) and still stops at K.
    assert value.AIM == 1.4
    month = pl.DataFrame({"id": list(range(20)), "score": [float(i) for i in range(20)]})
    cut = threshold(month["score"].to_numpy(), 10, aim=value.AIM)
    assert cut == 6.0  # the 14th best score of 19 down to 0
    assert fill(month, cut, 10).height == 10
    assert threshold(month["score"].to_numpy(), 10, aim=1.0) == 10.0  # the 10th best
    # 1.1 x 50 is 55.00000000000001 in floating point: still the 55th best, not the 56th (E-204).
    assert 1.1 * 50 != 55
    hundred = np.arange(100, dtype=np.float64)
    assert threshold(hundred, 50, aim=1.1) == 45.0


# T61.7
def test_the_ladder_on_made_up_loans() -> None:
    market, window, cuts = _market(20_000, 6)
    rates = {name: market.rate(market.bought(name, cuts[name])) for name in (MODEL, RANDOM)}
    rates[ORACLE] = market.rate(oracle(market.scored(ORACLE), window, market.k))
    assert rates[ORACLE] > rates[MODEL] > rates[RANDOM]
    assert share_of_ceiling(0.06, 0.02, 0.12) == pytest.approx(0.4)
    assert math.isnan(share_of_ceiling(0.06, 0.02, 0.02))


# T62.1
def test_the_bootstrap_resamples_within_each_month() -> None:
    assert value.RESAMPLES == 1_000
    market, _window, cuts = _market(5_000, 8)
    counts = dict(market.loans.group_by("issue_d").len().iter_rows())
    sample = market.resample(np.random.default_rng(0))
    assert dict(sample.group_by("issue_d").len().iter_rows()) == counts
    assert sample["id"].n_unique() < sample.height  # drawn with replacement
    first = market.bootstrap(cuts, 20, seed=3)
    assert np.array_equal(first, market.bootstrap(cuts, 20, seed=3))
    assert not np.array_equal(first, market.bootstrap(cuts, 20, seed=4))


# T62.2
def test_thresholds_and_k_stay_fixed_in_every_resample(monkeypatch: pytest.MonkeyPatch) -> None:
    market, _window, cuts = _market(3_000, 9)
    seen: list[tuple[object, object]] = []
    real = value.buy_by_threshold

    def spy(scored: pl.DataFrame, given: object, k: object) -> pl.DataFrame:
        seen.append((given, k))
        return real(scored, given, k)  # type: ignore[arg-type]

    monkeypatch.setattr(value, "buy_by_threshold", spy)
    market.bootstrap(cuts, 5, seed=1)
    assert len(seen) == 10
    assert all(given in (cuts[MODEL], cuts[GRADE]) and k == market.k for given, k in seen)


# T62.3
def test_the_interval_of_the_difference() -> None:
    market, window, cuts = _market(8_000, 10)
    equal = Market(
        market.loans.drop("row").with_columns(pl.col(MODEL).alias(GRADE)),
        _flows_of(market),
        window,
        market.k,
    )
    tied = equal.compare({MODEL: cuts[MODEL], GRADE: cuts[MODEL]}, resamples=50)
    assert tied.low <= 0 <= tied.high
    better = market.compare(cuts, resamples=200)
    assert better.difference > 0
    assert better.low > 0


def _flows_of(market: Market) -> dict[int, dict[int, float]]:
    return {
        int(i): {market.first + j: float(v) for j, v in enumerate(market.matrix[row]) if v}
        for row, i in enumerate(market.loans["id"])
    }


# T62.4
def test_months_won_by_hand() -> None:
    a, b, c = date(2015, 2, 1), date(2015, 3, 1), date(2015, 4, 1)
    assert months_won({a: 0.05, b: 0.04, c: 0.03}, {a: 0.04, b: 0.04, c: 0.05}) == 1


# T62.5
def test_the_verdict_by_hand() -> None:
    assert verdict(0.001, 5, 9) == WINS
    assert verdict(0.001, 4, 9) == NO_EVIDENCE
    assert verdict(0.0, 9, 9) == NO_EVIDENCE
    assert verdict(-0.01, 9, 9) == NO_EVIDENCE
    assert verdict(-0.01, 3, 9) == NO_EVIDENCE
    assert Comparison(0.01, 0.002, 0.02, 6, 9, 1_000.0).verdict == WINS


# T62.6
def test_only_model_against_grade_has_a_verdict() -> None:
    market, window, cuts = _market(3_000, 11)
    for name in (MODEL, GRADE, RANDOM):
        result = market.investor(name, market.bought(name, cuts[name]))
        assert isinstance(result, Investor)
        assert not hasattr(result, "verdict")
    best = market.investor(ORACLE, oracle(market.scored(ORACLE), window, market.k))
    assert not hasattr(best, "verdict")
    assert "verdict" not in set(Investor.__dataclass_fields__)
    assert list(inspect.signature(Market.compare).parameters)[:2] == ["self", "cuts"]
