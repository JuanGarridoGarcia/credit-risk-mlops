"""The fixed features of the model, the same in training, in the API and in monitoring.

Fixed means they learn nothing from the data (D-062): every value depends only on its own
row. What is learned (filling gaps, encoding categories, scaling) lives inside the model
and is fitted on the training split only (F3). v1 has 30 features (D-063): the listing
columns proven visible at listing (D-014) and filled since 2007 (D-016), without free text
(D-015), state or zip code (D-018) or ``installment`` (funded-amount leak, decided in F3),
plus two transformations a model needs to read the data:

- ``credit_history_months``: months from ``earliest_cr_line`` to ``issue_d``;
- ``fico``: the midpoint of ``fico_range_low`` and ``fico_range_high``.

Missing values stay missing.

The engineered features (D-159) are fixed transformations too, computed from the 30: a
closed list of seven, chosen because each has a meaning a credit analyst can explain.
They reach a model only once the experiment of :mod:`credit_risk.selection` chose them
at T0 and the confirmation on validation accepted them (D-160 to D-164); the ones that
did are :data:`ENGINEERED`, part of :data:`FEATURES`.
"""

from collections.abc import Mapping
from typing import Final

import polars as pl

from credit_risk.cleaning import DTYPES, LISTING_RULES

#: Listing columns used as they are, in this order.
NUMERIC: Final = (
    "loan_amnt",
    "term",
    "int_rate",
    "emp_length",
    "annual_inc",
    "dti",
    "delinq_2yrs",
    "inq_last_6mths",
    "mths_since_last_delinq",
    "mths_since_last_record",
    "open_acc",
    "pub_rec",
    "revol_bal",
    "revol_util",
    "total_acc",
    "collections_12_mths_ex_med",
    "acc_now_delinq",
    "chargeoff_within_12_mths",
    "delinq_amnt",
    "tax_liens",
)
CATEGORICAL: Final = (
    "grade",
    "sub_grade",
    "home_ownership",
    "verification_status",
    "purpose",
    "initial_list_status",
    "application_type",
    "disbursement_method",
)
FICO: Final = "fico"
HISTORY: Final = "credit_history_months"

#: D-159: the candidates of the experiment, each from columns visible at listing.
INSTALMENT: Final = "instalment"  # monthly payment by the amortisation formula
PAYMENT_TO_INCOME: Final = "payment_to_income"  # instalment over monthly income
LOAN_TO_INCOME: Final = "loan_to_income"  # amount over annual income
LOG_INCOME: Final = "log_income"  # natural logarithm of the annual income
REVOLVING_TO_INCOME: Final = "revolving_to_income"  # revolving balance over annual income
DTI_AFTER_LOAN: Final = "dti_after_loan"  # dti with this loan's instalment added, in %
SUB_GRADE_NUMBER: Final = "sub_grade_number"  # A1 = 1 ... G5 = 35
CANDIDATES: Final = (
    INSTALMENT,
    PAYMENT_TO_INCOME,
    LOAN_TO_INCOME,
    LOG_INCOME,
    REVOLVING_TO_INCOME,
    DTI_AFTER_LOAN,
    SUB_GRADE_NUMBER,
)
#: The candidates chosen at T0 and accepted on validation (D-164): none until then.
ENGINEERED: Final[tuple[str, ...]] = ()

#: The features, in the order the model receives them.
FEATURES: Final = (*NUMERIC, FICO, HISTORY, *ENGINEERED, *CATEGORICAL)

#: The listing columns each candidate is computed from.
CANDIDATE_SOURCES: Final[Mapping[str, tuple[str, ...]]] = {
    INSTALMENT: ("loan_amnt", "int_rate", "term"),
    PAYMENT_TO_INCOME: ("loan_amnt", "int_rate", "term", "annual_inc"),
    LOAN_TO_INCOME: ("loan_amnt", "annual_inc"),
    LOG_INCOME: ("annual_inc",),
    REVOLVING_TO_INCOME: ("revol_bal", "annual_inc"),
    DTI_AFTER_LOAN: ("dti", "loan_amnt", "int_rate", "term", "annual_inc"),
    SUB_GRADE_NUMBER: ("sub_grade",),
}
#: The listing columns each feature is computed from.
SOURCES: Final[Mapping[str, tuple[str, ...]]] = {
    **{c: (c,) for c in (*NUMERIC, *CATEGORICAL)},
    FICO: ("fico_range_low", "fico_range_high"),
    HISTORY: ("issue_d", "earliest_cr_line"),
    **{c: CANDIDATE_SOURCES[c] for c in ENGINEERED},
}
#: Every column the features read, plus the key.
INPUTS: Final = ("id", *sorted({c for cols in SOURCES.values() for c in cols}))

SCHEMA: Final[Mapping[str, pl.DataType]] = {
    "id": pl.Int64(),
    **{c: DTYPES[LISTING_RULES[c]] for c in NUMERIC},
    FICO: pl.Float64(),
    HISTORY: pl.Int32(),
    **{c: (pl.Int32() if c == SUB_GRADE_NUMBER else pl.Float64()) for c in ENGINEERED},
    **{c: DTYPES[LISTING_RULES[c]] for c in CATEGORICAL},
}


def _months(column: str) -> pl.Expr:
    date = pl.col(column)
    return date.dt.year().cast(pl.Int32) * 12 + date.dt.month().cast(pl.Int32)


def build_features(listings: pl.DataFrame) -> pl.DataFrame:
    """``id`` and the features of cleaned listings, one row per listing, same order.

    Works the same on one listing (the API) and on a whole set (training). Columns that
    are not inputs, such as the label, the split or any outcome, never reach the output.
    """
    missing = [c for c in INPUTS if c not in listings.columns]
    if missing:
        raise ValueError(f"listings lack the columns {', '.join(missing)}")
    base = listings.select(
        pl.col("id"),
        *(pl.col(c) for c in NUMERIC),
        ((pl.col("fico_range_low") + pl.col("fico_range_high")) / 2).alias(FICO),
        (_months("issue_d") - _months("earliest_cr_line")).alias(HISTORY),
        *(pl.col(c) for c in CATEGORICAL),
    )
    return with_candidates(base, ENGINEERED).select("id", *FEATURES).cast(pl.Schema(SCHEMA))


def _positive(column: str) -> pl.Expr:
    """The column where it is above zero, else missing: a ratio over it is never infinite."""
    return pl.when(pl.col(column) > 0).then(pl.col(column).cast(pl.Float64))


def _instalment() -> pl.Expr:
    """Monthly payment of ``loan_amnt`` at ``int_rate`` (% a year) over ``term`` months, in
    cents, as Lending Club states it.

    In cents also because polars' ``pow`` can differ in the last digit between one listing
    and a whole month (seen on 652 of 2,000 loans); rounded, both give the same value.
    """
    amount = pl.col("loan_amnt").cast(pl.Float64)
    rate = pl.col("int_rate").cast(pl.Float64) / 1200
    months = pl.col("term").cast(pl.Float64)
    annuity = amount * rate / (1 - (1 + rate).pow(-months))
    return pl.when(rate == 0).then(amount / months).otherwise(annuity).round(2)


def candidate_expressions() -> dict[str, pl.Expr]:
    """The expression of each candidate (D-159), over the columns of the 30 features."""
    # Over the annual income and times 12, never over ``annual_inc / 12``: polars divides a
    # whole column by a number in another way than one row, a last-digit difference.
    income = _positive("annual_inc")
    letter = pl.col("sub_grade").str.slice(0, 1)
    digit = pl.col("sub_grade").str.slice(1, 1).cast(pl.Int32, strict=False)
    letters = {g: i for i, g in enumerate("ABCDEFG")}
    grade_index = letter.replace_strict(letters, default=None, return_dtype=pl.Int32)
    number = grade_index * 5 + digit
    return {
        INSTALMENT: _instalment(),
        PAYMENT_TO_INCOME: 12 * _instalment() / income,
        LOAN_TO_INCOME: pl.col("loan_amnt").cast(pl.Float64) / income,
        LOG_INCOME: income.log(),
        REVOLVING_TO_INCOME: pl.col("revol_bal").cast(pl.Float64) / income,
        DTI_AFTER_LOAN: pl.col("dti").cast(pl.Float64) + 1200 * _instalment() / income,
        SUB_GRADE_NUMBER: pl.when(digit.is_between(1, 5)).then(number).cast(pl.Int32),
    }


def with_candidates(features: pl.DataFrame, names: tuple[str, ...] = CANDIDATES) -> pl.DataFrame:
    """``features`` with the candidates ``names`` added, computed row by row."""
    expressions = candidate_expressions()
    return features.with_columns(expressions[n].alias(n) for n in names)
