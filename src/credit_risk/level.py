"""The level of the PD, corrected with the first year of the recent cohorts (D-166 to D-172).

A retrained PD learns only from matured loans, listed more than 41 months before; the
exam of 2014 to 2018 showed that it ranks the borrowers well but puts their level too low
(``docs/thresholds.md``, 6.1). What the first year of the recent cohorts says is known
much sooner, so every retraining (D-168) corrects the level of the champion with it:

1. **The window** (D-169): the six newest cohorts whose first year is known in the month
   ``M`` of the retraining, the ones listed from ``M - 22`` to ``M - 17``.
2. **The factor** (D-166): the model to correct scores those loans again; the factor
   ``c`` multiplies its odds of default so that the first-year defaults it expects
   (``PD x the share of defaults that come in the first year``, as the early warning
   counts them, D-143) are the ones observed. Its interval is the 95% Wilson interval of
   the observed rate, turned into factors the same way. On the odds, so that every PD
   stays between 0 and 1 and the order of the loans, hence the AUC, does not change.
3. **When** (D-170): only if the interval excludes 1, up or down; otherwise the factor
   is 1.
4. **How it reaches production** (D-171): the retrained model is judged by the usual
   rules first; the champion that comes out gets its factor and, if it applies, a new
   version (the same model with the factor) is registered and promoted by the rule of
   the level, with its evidence in MLflow.
5. **The trigger** (D-165, D-167, D-172): out of the quarterly months, an early warning
   or a drop of real performance in the month starts the retraining only if the factor
   of the current champion applies; an alert about a cohort that an older model scored,
   and that the champion already corrects, starts nothing.

On the odds the factor is the same as adding ``log c`` to the intercept of the Platt
scaling (D-076), so a corrected model is an ordinary :class:`~credit_risk.model.PDModel`.
"""

import json
import logging
import math
from collections.abc import Callable
from dataclasses import asdict, dataclass, replace
from datetime import date
from typing import Any, Final

import numpy as np
import numpy.typing as npt
import polars as pl

from credit_risk.model import PDModel, logit, sigmoid
from credit_risk.monitoring.outcomes import EARLY_AFTER, FirstYear, wilson

log = logging.getLogger(__name__)

Array = npt.NDArray[np.float64]

#: D-169: cohorts in the window, the newest with a known first year.
WINDOW: Final = 6
#: The rule of a level version (D-171), and the one that it is built on the champion.
CLEAR: Final = "level clear of the noise"
ON_CHAMPION: Final = "built on the champion"
#: The alerts that may start a retraining out of turn (D-167).
TRIGGERS: Final = ("early_warning", "performance_drop")
#: Bounds of ``log c`` for the search: factors from about 1/22,000 to 22,000.
_BOUND: Final = 10.0
#: The PD is kept this far from 0 and 1 before taking its log-odds.
_EPSILON: Final = 1e-9


def _add_months(month: date, months: int) -> date:
    index = month.year * 12 + month.month - 1 + months
    return date(index // 12, index % 12 + 1, 1)


def window(period: date) -> tuple[date, ...]:
    """D-169: the cohorts whose first year fits the factor of ``period``, oldest first."""
    newest = _add_months(period, -EARLY_AFTER)
    return tuple(_add_months(newest, -k) for k in range(WINDOW - 1, -1, -1))


@dataclass(frozen=True)
class Fit:
    """The factor of one model on the window of one month, and whether it applies."""

    loans: int
    defaults: int
    #: First-year defaults the model expects before the factor.
    expected: float
    #: Observed over expected first-year defaults, before the factor.
    ratio: float | None
    #: The factor on the odds that matches the observed defaults, and its 95% interval.
    estimate: float
    low: float
    high: float

    @property
    def applies(self) -> bool:
        """D-170: the interval excludes 1, up or down."""
        return self.low > 1.0 or self.high < 1.0

    @property
    def factor(self) -> float:
        """The factor to apply: the estimate if it applies, else 1."""
        return self.estimate if self.applies else 1.0


#: No loans in the window: nothing to correct.
EMPTY: Final = Fit(0, 0, 0.0, None, 1.0, 1.0, 1.0)


def _solve(z: Array, weights: Array, target: float) -> float:
    """The factor ``c`` with ``sum(weights * sigmoid(z + log c)) = target``."""
    low, high = -_BOUND, _BOUND
    total = float(weights.sum())
    if target <= 0:
        return math.exp(low)
    if target >= total:
        return math.exp(high)
    for _ in range(200):
        middle = (low + high) / 2
        if float(np.sum(weights * sigmoid(z + middle))) < target:
            low = middle
        else:
            high = middle
        if high - low < 1e-12:
            break
    return math.exp((low + high) / 2)


def fit(pd_: Array, weights: Array, early: Array) -> Fit:
    """D-166, D-170: the factor of a model from its PD of the loans of the window, the
    share of first-year defaults of each (its term and grade) and whether each stopped
    paying within its first year."""
    pd_ = np.asarray(pd_, np.float64)
    weights = np.asarray(weights, np.float64)
    early = np.asarray(early, np.float64)
    if not pd_.size == weights.size == early.size:
        raise ValueError("one PD, one share and one outcome per loan")
    n = int(pd_.size)
    if n == 0:
        return EMPTY
    z = logit(np.clip(pd_, _EPSILON, 1 - _EPSILON))
    expected = float(np.sum(weights * pd_))
    k = int(early.sum())
    low, high = wilson(k, n)
    return Fit(
        loans=n,
        defaults=k,
        expected=expected,
        ratio=k / expected if expected > 0 else None,
        estimate=_solve(z, weights, k),
        low=_solve(z, weights, low * n),
        high=_solve(z, weights, high * n),
    )


def corrected(model: PDModel, factor: float) -> PDModel:
    """``model`` with its odds of default multiplied by ``factor``: the same ranking."""
    if factor <= 0:
        raise ValueError("a factor of the odds is positive")
    a, b = model.platt
    params = {**model.params, "level": factor * model.params.get("level", 1.0)}
    return replace(model, platt=(a, b + math.log(factor)), params=params)


def measure(model: PDModel, loans: pl.DataFrame, shares: FirstYear) -> Fit:
    """The factor of ``model`` on ``loans``: the 30 features, ``term``, ``grade`` and
    ``early`` of the loans of the window. Loans of a term it does not cover, or of a
    term and grade with no known share, are left out."""
    if loans.height == 0:
        return EMPTY
    pd_ = model.predict_pd(loans).to_numpy()
    weights = np.array(
        [shares.share(int(t), str(g)) if t is not None else None
         for t, g in zip(loans["term"].to_list(), loans["grade"].to_list(), strict=True)],
        dtype=np.float64,
    )  # fmt: skip
    keep = ~np.isnan(pd_) & ~np.isnan(weights)
    return fit(pd_[keep], weights[keep], loans["early"].to_numpy().astype(np.float64)[keep])


def evidence(fit_: Fit, period: date, base: str) -> dict[str, Any]:
    """What a level version records about its factor (D-171)."""
    return {
        **asdict(fit_),
        "applies": fit_.applies,
        "factor": fit_.factor,
        "period": f"{period:%Y-%m}",
        "cohorts": [f"{c:%Y-%m}" for c in window(period)],
        "base_version": base,
    }


# ---------------------------------------------------------------- in the system


def fit_of(conn: Any, name: str, version: str, period: date) -> Fit:
    """The factor of the registered ``version`` of ``name`` on the window of ``period``,
    with the shares of first-year defaults known at its training cutoff (D-143)."""
    from credit_risk import registry
    from credit_risk.monitoring import store

    shares = store.first_year_shares(conn, store.cutoff(conn, name, version))
    loans = store.window_loans(conn, window(period), period)
    return measure(registry.load(name, version), loans, shares)


@dataclass(frozen=True)
class Trigger:
    """Whether the outcome alerts of a month start a retraining out of turn (D-172)."""

    #: The kinds of outcome alert recorded for the month, of :data:`TRIGGERS`.
    alerts: tuple[str, ...]
    champion: str | None
    #: The factor of the champion, measured only when an outcome alert was recorded.
    fit: Fit | None

    @property
    def fires(self) -> bool:
        return bool(self.alerts) and self.fit is not None and self.fit.applies


def trigger(conn: Any, period: date, prefix: str = "") -> Trigger:
    """D-165, D-167, D-172: an outcome alert of ``period``, and the champion's own factor
    out of the noise, start a retraining."""
    from credit_risk import registry

    rows = conn.execute(
        "SELECT DISTINCT kind FROM ops.alerts WHERE period = %s AND kind = ANY(%s) ORDER BY kind",
        (period, list(TRIGGERS)),
    ).fetchall()
    kinds = tuple(str(r[0]) for r in rows)
    name = f"{prefix}pd"
    current = registry.champion(name)
    if not kinds or current is None:
        return Trigger(kinds, current, None)
    found = Trigger(kinds, current, fit_of(conn, name, current, period))
    log.info("trigger %s: %s, champion %s factor %s", f"{period:%Y-%m}", kinds, current, found.fit)
    return found


@dataclass(frozen=True)
class Update:
    """What the level step of one retraining did (D-171)."""

    #: The champion the factor was measured on, after the usual promotion.
    base: str | None
    fit: Fit
    #: The level version registered, if the factor applies.
    version: str | None
    promoted: bool


#: Tags of a level version: the version it corrects and the month of its factor.
BASE: Final = "level.base"
PERIOD: Final = "level.period"


def _existing(name: str, base: str, period: date) -> str | None:
    from mlflow import MlflowClient

    for v in MlflowClient().search_model_versions(f"name='{name}'"):
        if v.tags.get(BASE) == base and v.tags.get(PERIOD) == f"{period:%Y-%m}":
            return str(v.version)
    return None


def _log(
    name: str, base: str, model: PDModel, fit_: Fit, period: date, commit: str,
    validation: pl.DataFrame, seed: int,
) -> str:  # fmt: skip
    """One MLflow run for a level version, with the tags of its base and the factor."""
    from mlflow import MlflowClient

    from credit_risk import registry
    from credit_risk.compare import interval
    from credit_risk.features import build_features
    from credit_risk.snapshot import LABEL
    from credit_risk.tracking import Interval, RunRecord, library_versions, log_run

    client = MlflowClient()
    source = client.get_run(str(client.get_model_version(name, base).run_id)).data
    features = build_features(validation)
    keep = features["term"].is_in(list(model.covered_terms)).to_numpy()
    y = validation[LABEL].cast(pl.Float64).to_numpy()[keep]
    p = model.predict_pd(features).to_numpy()[keep]
    metrics = {m: Interval(*interval(y, p, m, seed=seed)) for m in ("auc", "brier")}
    copied = ("model", "cutoff", "covered_terms", "removed_features", "monotone")
    counts = {k: v for k, v in source.tags.items() if k.startswith(("rows.", "defaults."))}
    run_id = log_run(
        RunRecord(
            experiment=name,
            name=f"pd level {period:%Y-%m} on version {base}",
            commit=commit,
            snapshot=source.tags["snapshot"],
            seed=seed,
            versions=library_versions(),
            metrics=metrics,
            params={k: v for k, v in model.params.items() if k != "removed"},
            tags={
                **{k: source.tags[k] for k in copied if k in source.tags},
                **counts,
                "chosen": "True",
                "platt": json.dumps(model.platt),
                BASE: base,
                PERIOD: f"{period:%Y-%m}",
                "level.factor": f"{fit_.factor:.6f}",
                "level.low": f"{fit_.low:.6f}",
                "level.high": f"{fit_.high:.6f}",
            },
        )
    )
    registry.log_model(run_id, model)
    return run_id


def update(
    conn: Any,
    name: str,
    period: date,
    validation_of: Callable[[str], pl.DataFrame],
    *,
    commit: str,
    seed: int = 0,
) -> Update:
    """D-168, D-171: after the usual promotion of a retraining in ``period``, correct the
    level of the champion of ``name``. ``validation_of(training_set)`` gives the
    validation listings of a training set version, read only when a level version is
    registered, for its run and its card.

    Idempotent (D-101): run again in the same month, it finds the level version it
    registered and only finishes its promotion.
    """
    from credit_risk import card, registry

    base = registry.champion(name)
    if base is None:
        return Update(None, EMPTY, None, False)
    tags = _version_tags(name, base)
    if tags.get(PERIOD) == f"{period:%Y-%m}":
        # A retried task: the champion is already the level version of this month.
        return Update(tags.get(BASE), _stored_fit(name, base), base, True)
    done = _existing(name, base, period)
    fit_ = fit_of(conn, name, base, period)
    if done is None and not fit_.applies:
        log.info("%s %s: level of version %s within the noise: %s", name, f"{period:%Y-%m}",
                 base, fit_)  # fmt: skip
        return Update(base, fit_, None, False)
    validation = validation_of(tags.get(registry.TRAINING_SET, ""))
    if done is None:
        model = corrected(registry.load(name, base), fit_.factor)
        run_id = _log(name, base, model, fit_, period, commit, validation, seed)
        source = f"runs:/{run_id}/{registry.MODEL_DIR}"
        key = registry.key_tags(tags.get(registry.TRAINING_SET, ""), commit, "level")
        done = registry.register(
            name, run_id, source, {**key, BASE: base, PERIOD: f"{period:%Y-%m}"}
        )
    verdict = registry.Verdict(
        rules={CLEAR: fit_.applies, ON_CHAMPION: registry.champion(name) == base},
        metrics={"level.factor": fit_.factor, "level.low": fit_.low, "level.high": fit_.high},
        evidence={"level": evidence(fit_, period, base)},
    )
    verdict = registry.promote_level(name, done, verdict)
    card.write(name, done, "pd", validation)
    return Update(base, fit_, done, verdict.passed)


def _version_tags(name: str, version: str) -> dict[str, str]:
    from mlflow import MlflowClient

    return dict(MlflowClient().get_model_version(name, version).tags)


def _stored_fit(name: str, version: str) -> Fit:
    """The factor recorded in the evidence of a level version."""
    import mlflow
    from mlflow import MlflowClient

    from credit_risk.registry import EVIDENCE

    run = MlflowClient().get_run(str(MlflowClient().get_model_version(name, version).run_id))
    found = mlflow.artifacts.load_dict(f"{run.info.artifact_uri}/{EVIDENCE}")["level"]
    return Fit(**{f: found[f] for f in Fit.__dataclass_fields__})
