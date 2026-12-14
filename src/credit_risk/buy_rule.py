"""The buy rule as a registered policy (D-112, D-120, F7b: D-303, D-304, D-309, D-313).

A rule belongs to one pair of models, the PD and the LGD. It holds what is needed to score
a loan and to rank it against the others (D-303, D-309): the shares ``a`` and ``c`` of the
scheduled interest collected by loans that paid and by loans that defaulted, by term and
grade, estimated on the closed loans of the training set; and the grade-only baseline
fitted on that same training set, which the investor by grade of the business value uses
(D-300, D-313). The threshold of each month does not live here: it comes from the month
before (D-304, D-312, :mod:`credit_risk.thresholds`).

It is stored as a small object of its own in the MLflow registry, ``buy_rule``, with the
alias ``champion``. The flow fits a new one whenever the champion of the PD or of the LGD
changes; the API scores with it only when it matches the pair it is using (T18.10).

Like the models, a rule is registered once per key (D-101): asking again for the same
pair finds the registered rule and only moves the alias.
"""

import json
import logging
import math
import tempfile
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

import numpy as np
import numpy.typing as npt
import polars as pl
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException

from credit_risk import registry
from credit_risk.business import CAP
from credit_risk.features import build_features
from credit_risk.lgd import fit_baseline, fit_level, lgd_rows
from credit_risk.model import BASELINE_FEATURES, LGDModel, PDModel
from credit_risk.snapshot import LABEL, SPLIT
from credit_risk.tracking import Interval, RunRecord, library_versions, log_run
from credit_risk.train import calibrate, fit_logistic, prepare_frame
from credit_risk.value import CORRECTION_COLUMNS, Corrections, Share, estimate

log = logging.getLogger(__name__)

NAME: Final = "buy_rule"
#: Tags of a registered rule that make up its key (D-101).
PD_VERSION: Final = "pd_version"
LGD_VERSION: Final = "lgd_version"
RESAMPLES: Final = 1_000

Array = npt.NDArray[np.float64]


@dataclass(frozen=True)
class BuyRule:
    """How a loan is scored and ranked under one pair of models (D-303, D-309, D-313).

    ``pd_version`` and ``lgd_version`` are the registered versions the rule was fitted
    with; it holds only for that pair. ``grade_pd`` and ``grade_lgd`` are the grade-only
    baseline fitted on the same training set, for the investor by grade.
    """

    corrections: Corrections
    grade_pd: PDModel
    grade_lgd: LGDModel
    pd_version: str
    lgd_version: str
    training_set: str
    cap: float = CAP

    def matches(self, pd_version: str, lgd_version: str) -> bool:
        """Whether the rule was fitted with exactly this pair of models."""
        return (self.pd_version, self.lgd_version) == (pd_version, lgd_version)

    def score(self, pd_: Array, lgd: Array, features: pl.DataFrame) -> Array:
        """The corrected expected return of each loan (D-309); NaN where PD or LGD is missing."""
        return self.corrections.expected_return(
            pd_,
            lgd,
            features["int_rate"].cast(pl.Float64).to_numpy(),
            features["term"].to_numpy(),
            [str(g) for g in features["grade"].to_list()],
        )

    def grade_score(self, features: pl.DataFrame) -> Array:
        """The same score with the grade-only baseline: the investor by grade (D-300)."""
        pd_ = self.grade_pd.predict_pd(features).to_numpy().astype(np.float64)
        lgd = self.grade_lgd.predict_lgd(features).to_numpy().astype(np.float64)
        return self.score(pd_, lgd, features)


def score_models(
    pd_model: PDModel, lgd_model: LGDModel, rule: BuyRule, listings: pl.DataFrame
) -> Array:
    """The corrected expected return of ``listings`` under a pair and its rule."""
    features = build_features(listings)
    pd_ = pd_model.predict_pd(features).to_numpy().astype(np.float64)
    lgd = lgd_model.predict_lgd(features).to_numpy().astype(np.float64)
    pd_ = np.where(np.isnan(lgd), np.nan, pd_)
    lgd = np.where(np.isnan(pd_), np.nan, lgd)
    return rule.score(pd_, lgd, features)


@dataclass(frozen=True)
class Fitted:
    """What fitting a rule on a training set produced, before registering it."""

    corrections: Corrections
    grade_pd: PDModel
    grade_lgd: LGDModel


def grade_baseline(training_set: pl.DataFrame, terms: Sequence[int]) -> tuple[PDModel, LGDModel]:
    """The grade-only baseline (D-004, D-005) fitted on ``training_set`` for ``terms``:
    the PD calibrated and the LGD levelled on validation, as when it is trained (D-076,
    D-094)."""
    frame = prepare_frame(training_set)
    train = frame.filter(pl.col(SPLIT) == "train")
    validation = frame.filter(pl.col(SPLIT) == "validation")
    covered = tuple(int(t) for t in terms)
    prepare, estimator, _ = fit_logistic(train, math.inf, BASELINE_FEATURES)
    pd_model = calibrate(
        PDModel("baseline", prepare, estimator, covered, params={"C": math.inf}), validation
    )
    rows = lgd_rows(frame)
    lgd_train = rows.filter(pl.col(SPLIT) == "train")
    lgd_validation = rows.filter(
        (pl.col(SPLIT) == "validation") & pl.col("term").is_in(list(covered))
    )
    lgd_model = fit_level(fit_baseline(lgd_train, covered), lgd_validation)
    return pd_model, lgd_model


def correction_loans(training_set: pl.DataFrame, evaluation: pl.DataFrame) -> pl.DataFrame:
    """The loans of a training set with what the corrections need (D-309)."""
    return (
        training_set.select("id", "term", "grade", "int_rate", LABEL)
        .join(evaluation.select("id", "funded_amnt", "total_rec_int"), on="id")
        .select(CORRECTION_COLUMNS)
    )


def fit(
    training_set: pl.DataFrame,
    evaluation: pl.DataFrame,
    terms: Sequence[int],
    *,
    seed: int = 0,
    resamples: int = RESAMPLES,
) -> Fitted:
    """Fit a rule on ``training_set`` and its outcomes ``evaluation`` (D-309, D-313).

    Only the training set is read: its closed loans for ``a`` and ``c`` (T63.2), and its
    train and validation splits for the grade baseline.
    """
    corrections = estimate(
        correction_loans(training_set, evaluation), seed=seed, resamples=resamples
    )
    grade_pd, grade_lgd = grade_baseline(training_set, terms)
    return Fitted(corrections, grade_pd, grade_lgd)


def _metrics(corrections: Corrections) -> dict[str, Interval]:
    """Every share with its interval, named ``a.36.B``, ``c.36.FG``, ``a.36.all`` (T63.6)."""
    out: dict[str, Interval] = {}
    for letter, cells, by_term in (
        ("a", corrections.paid, corrections.paid_by_term),
        ("c", corrections.defaulted, corrections.defaulted_by_term),
    ):
        items: list[tuple[str, Share]] = [(f"{t}.{g}", v) for (t, g), v in cells.items()]
        items += [(f"{t}.all", v) for t, v in by_term.items()]
        for key, share in items:
            if not math.isnan(share.value):
                out[f"{letter}.{key}"] = Interval(share.value, share.low, share.high)
    return out


def _counts(corrections: Corrections) -> dict[str, int]:
    out = {f"loans.a.{t}.{g}": v.loans for (t, g), v in corrections.paid.items()}
    out |= {f"loans.c.{t}.{g}": v.loans for (t, g), v in corrections.defaulted.items()}
    return out


def _registered(name: str, pd_version: str, lgd_version: str) -> str | None:
    """The registered rule of this pair, if any (newest when repeated)."""
    client = MlflowClient()
    try:
        client.get_registered_model(name)
    except MlflowException:
        return None
    found = client.search_model_versions(
        f"name='{name}' and tags.{PD_VERSION}='{pd_version}' and tags.{LGD_VERSION}='{lgd_version}'"
    )
    versions = sorted((int(v.version) for v in found), reverse=True)
    return str(versions[0]) if versions else None


def register(rule: BuyRule, *, prefix: str, commit: str, seed: int) -> str:
    """Log the rule as a run with every required field (D-079) and register it."""
    name = f"{prefix}{NAME}"
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "corrections.json"
        table = {
            "paid": {f"{t}.{g}": v.__dict__ for (t, g), v in rule.corrections.paid.items()},
            "defaulted": {
                f"{t}.{g}": v.__dict__ for (t, g), v in rule.corrections.defaulted.items()
            },
        }
        path.write_text(json.dumps(table, indent=1))
        run_id = log_run(
            RunRecord(
                experiment=name,
                name=f"buy rule pd v{rule.pd_version} lgd v{rule.lgd_version}",
                commit=commit,
                snapshot=rule.training_set,
                seed=seed,
                versions=library_versions(),
                metrics=_metrics(rule.corrections),
                params={"cap": rule.cap, **_counts(rule.corrections)},
                tags={PD_VERSION: rule.pd_version, LGD_VERSION: rule.lgd_version},
                files={"corrections": path},
            )
        )
    registry.log_model(run_id, rule)
    source = f"runs:/{run_id}/{registry.MODEL_DIR}"
    tags = {PD_VERSION: rule.pd_version, LGD_VERSION: rule.lgd_version}
    return registry.register(name, run_id, source, tags)


def update(
    training_set_version: str,
    training_set: pl.DataFrame,
    evaluation: pl.DataFrame,
    *,
    prefix: str = "",
    commit: str,
    seed: int = 0,
) -> tuple[str | None, bool]:
    """Make the champion rule match the champion pair; return (its version, whether the
    alias moved).

    Nothing changes while the champion rule already matches the pair. A pair that already
    has a registered rule reuses it (D-101); otherwise it is fitted on ``training_set``
    (D-309, D-313) and registered. With no champion PD or LGD yet there is no rule.
    """
    name = f"{prefix}{NAME}"
    pd_version = registry.champion(f"{prefix}pd")
    lgd_version = registry.champion(f"{prefix}lgd")
    if pd_version is None or lgd_version is None:
        return None, False
    current = registry.champion(name)
    if current is not None and load(name, current).matches(pd_version, lgd_version):
        return current, False
    version = _registered(name, pd_version, lgd_version)
    if version is None:
        pd_model: PDModel = registry.load(f"{prefix}pd", pd_version)
        fitted = fit(training_set, evaluation, pd_model.covered_terms, seed=seed)
        rule = BuyRule(
            fitted.corrections, fitted.grade_pd, fitted.grade_lgd, pd_version, lgd_version,
            training_set_version,
        )  # fmt: skip
        version = register(rule, prefix=prefix, commit=commit, seed=seed)
        log.info("%s v%s fitted for pd v%s, lgd v%s", name, version, pd_version, lgd_version)
    MlflowClient().set_registered_model_alias(name, registry.CHAMPION, version)
    return version, True


def reuse(prefix: str = "") -> tuple[str | None, bool]:
    """Make the champion rule match the champion pair from the rules already registered,
    with no fitting (D-225); return (the matching champion rule or None, whether the
    alias moved). None when no rule of this pair was ever registered."""
    name = f"{prefix}{NAME}"
    pd_version = registry.champion(f"{prefix}pd")
    lgd_version = registry.champion(f"{prefix}lgd")
    if pd_version is None or lgd_version is None:
        return None, False
    current = registry.champion(name)
    if current is not None and load(name, current).matches(pd_version, lgd_version):
        return current, False
    version = _registered(name, pd_version, lgd_version)
    if version is not None:
        MlflowClient().set_registered_model_alias(name, registry.CHAMPION, version)
    return version, version is not None


def load(name: str, version: str) -> BuyRule:
    """A registered rule."""
    rule: Any = registry.load(name, version)
    if not isinstance(rule, BuyRule):
        raise registry.RegistryError(f"{name} v{version} is not a buy rule")
    return rule
