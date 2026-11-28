"""The experiment of engineered features at T0 (D-159 to D-164).

The candidates are the closed list of :data:`credit_risk.features.CANDIDATES`, written
before anything was measured and chosen because each has a meaning a credit analyst can
explain (D-159). For the PD and for the LGD apart:

1. **Selection, on the training rows only** (D-160). Inside them, the last six listing
   months of each term are the inner validation (the split of D-073); the procedure of
   the target (D-067 for the PD, D-087 for the LGD), search included, is trained on the
   earlier months and scored on those six.
2. **Forward selection** (D-161). From the features of today, every candidate left is
   added in turn; the one that improves the score most enters, provided the 80% paired
   bootstrap interval of its improvement is above zero (D-162); this repeats until no
   candidate passes. Every step is kept.
3. **Confirmation, once, on validation** (D-160). The procedure with the chosen features
   against the procedure of today, on the real split, by the rule of every decision
   (D-075: the 95% interval of the improvement above zero). With nothing chosen there is
   nothing to confirm.

The new features of the PD keep the directions of D-080 (D-163). The experiment runs once,
at T0; what it accepts becomes :data:`credit_risk.features.ENGINEERED`, fixed for every
retraining after (D-164). The AUC scores the PD, the RMSE the LGD.
"""

import json
import logging
import time
from collections.abc import Callable, Iterable, Mapping
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import Any, Final

import numpy as np
import numpy.typing as npt
import polars as pl

from credit_risk import lgd as lgd_models
from credit_risk.compare import HIGHER_IS_BETTER, paired_bootstrap
from credit_risk.features import CANDIDATES, FEATURES, with_candidates
from credit_risk.model import covered_terms
from credit_risk.snapshot import LABEL, LGD, SPLIT, VALIDATION_MONTHS
from credit_risk.train import LIGHTGBM_TRIALS, SEED, Seen, inner_split, train_pd

log = logging.getLogger(__name__)

Array = npt.NDArray[np.float64]
#: The rows scored and the predictions on them of a procedure trained on ``features``.
Evaluate = Callable[[tuple[str, ...]], tuple[Array, Array]]

#: D-162: the interval a step of the selection asks for; the confirmation asks for 95%.
STEP_LEVEL: Final = 0.80
#: The score of each target, and whether its bootstrap keeps the number of defaults.
METRICS: Final = {"pd": "auc", "lgd": "rmse"}
STRATIFY: Final = {"pd": True, "lgd": False}


@dataclass(frozen=True)
class Trial:
    """One candidate tried at one step: the score without and with it, and the interval
    of the improvement."""

    candidate: str
    current: float
    new: float
    low: float
    high: float
    passed: bool


@dataclass(frozen=True)
class Step:
    """The candidates tried at one step and the one that entered (``None``: the end)."""

    added: str | None
    trials: tuple[Trial, ...]


@dataclass(frozen=True)
class Confirmation:
    """The procedure with the chosen features against the one of today, on validation."""

    features: tuple[str, ...]
    current: float
    new: float
    low: float
    high: float
    accepted: bool


@dataclass(frozen=True)
class Outcome:
    """What the experiment found for one target."""

    target: str
    metric: str
    steps: tuple[Step, ...]
    chosen: tuple[str, ...]
    confirmation: Confirmation | None

    @property
    def accepted(self) -> tuple[str, ...]:
        """The features that enter: the chosen ones, if the confirmation accepted them."""
        return self.chosen if self.confirmation and self.confirmation.accepted else ()


def _improvement(metric: str, new: float, current: float) -> float:
    return (new - current) if HIGHER_IS_BETTER[metric] else (current - new)


def forward(
    candidates: Iterable[str],
    base: tuple[str, ...],
    evaluate: Evaluate,
    metric: str,
    *,
    seed: int = SEED,
    stratify: bool = True,
) -> tuple[tuple[Step, ...], tuple[str, ...]]:
    """D-161, D-162: forward selection of ``candidates`` on top of ``base``.

    At each step every candidate left is added in turn; among those whose 80% interval
    of improvement is above zero, the one with the largest improvement enters (ties: the
    first in ``candidates``). It stops when none passes or none is left.
    """
    left = list(candidates)
    chosen: list[str] = []
    y, current = evaluate(base)
    steps: list[Step] = []
    while left:
        trials: list[Trial] = []
        predictions: dict[str, Array] = {}
        for candidate in left:
            scored, new = evaluate((*base, *chosen, candidate))
            if not np.array_equal(scored, y):
                raise ValueError("every trial must be scored on the same rows")
            found = paired_bootstrap(
                y, new, current, metric, seed=seed, stratify=stratify, level=STEP_LEVEL
            )
            predictions[candidate] = new
            trials.append(
                Trial(candidate, found.current, found.new, found.low, found.high, found.low > 0)
            )
        passed = [t for t in trials if t.passed]
        if not passed:
            steps.append(Step(None, tuple(trials)))
            break
        best = max(passed, key=lambda t: _improvement(metric, t.new, t.current))
        log.info("%s: %s enters (%.4f to %.4f)", metric, best.candidate, best.current, best.new)
        steps.append(Step(best.candidate, tuple(trials)))
        chosen.append(best.candidate)
        left.remove(best.candidate)
        current = predictions[best.candidate]
    return tuple(steps), tuple(chosen)


# ---------------------------------------------------------------- the procedures


def _add_months(month: date, n: int) -> date:
    index = month.year * 12 + month.month - 1 + n
    return date(index // 12, index % 12 + 1, 1)


def inner_frame(frame: pl.DataFrame, cutoff: date) -> tuple[pl.DataFrame, date]:
    """The training rows as a whole procedure sees a training set (D-160).

    The inner training months become ``train`` and the inner validation months
    ``validation``; the cutoff moves back by the six months of the inner validation, so
    that the procedure's own inner split (D-073) falls inside the inner training months.
    No validation row of ``frame`` is in the result.
    """
    train = frame.filter(pl.col(SPLIT) == "train")
    inner_train, inner_validation = inner_split(train, cutoff)
    relabelled = pl.concat(
        [
            inner_train.with_columns(pl.lit("train").alias(SPLIT)),
            inner_validation.with_columns(pl.lit("validation").alias(SPLIT)),
        ]
    )
    return relabelled, _add_months(cutoff, -VALIDATION_MONTHS)


def _scored(frame: pl.DataFrame, terms: tuple[int, ...]) -> pl.DataFrame:
    return frame.filter((pl.col(SPLIT) == "validation") & pl.col("term").is_in(list(terms)))


def pd_evaluate(
    frame: pl.DataFrame,
    cutoff: date,
    *,
    seed: int = SEED,
    trials: int = LIGHTGBM_TRIALS,
    seen: Seen | None = None,
) -> Evaluate:
    """The PD procedure trained on the training rows of ``frame`` with some features,
    scored on its validation rows of the covered terms."""

    def evaluate(features: tuple[str, ...]) -> tuple[Array, Array]:
        training = train_pd(frame, cutoff, seed, seen=seen, trials=trials, features=features)
        rows = _scored(frame, training.covered_terms)
        if seen is not None:
            seen(rows["id"])
        y = rows[LABEL].cast(pl.Float64).to_numpy()
        return y, training.chosen.predict_pd(rows).to_numpy().astype(np.float64)

    return evaluate


def lgd_evaluate(
    frame: pl.DataFrame,
    cutoff: date,
    terms: tuple[int, ...],
    *,
    seed: int = SEED,
    trials: int = LIGHTGBM_TRIALS,
    seen: Seen | None = None,
) -> Evaluate:
    """The LGD procedure trained on the defaults with a known LGD of the training rows
    of ``frame``, scored on those of its validation rows of the terms the PD covers."""
    rows = lgd_models.lgd_rows(frame)

    def evaluate(features: tuple[str, ...]) -> tuple[Array, Array]:
        training = lgd_models.train_lgd(
            rows, cutoff, terms, seed, seen=seen, trials=trials, features=features
        )
        scored = _scored(rows, terms)
        if seen is not None:
            seen(scored["id"])
        y = scored[LGD].cast(pl.Float64).to_numpy()
        return y, training.chosen.predict_lgd(scored).to_numpy().astype(np.float64)

    return evaluate


def confirm(
    target: str, evaluate: Evaluate, chosen: tuple[str, ...], *, seed: int = SEED
) -> Confirmation:
    """D-160: the procedure with ``chosen`` added against the one of today, at 95%."""
    y, current = evaluate(FEATURES)
    scored, new = evaluate((*FEATURES, *chosen))
    if not np.array_equal(scored, y):
        raise ValueError("both procedures must be scored on the same rows")
    found = paired_bootstrap(y, new, current, METRICS[target], seed=seed, stratify=STRATIFY[target])
    return Confirmation(chosen, found.current, found.new, found.low, found.high, found.better)


def outcome(
    target: str,
    on_inner: Evaluate,
    on_split: Evaluate,
    candidates: tuple[str, ...] = CANDIDATES,
    *,
    seed: int = SEED,
) -> Outcome:
    """One target: forward selection on the training rows (``on_inner``), then, only if
    it chose something, the one confirmation on validation (``on_split``)."""
    metric = METRICS[target]
    steps, chosen = forward(
        candidates, FEATURES, on_inner, metric, seed=seed, stratify=STRATIFY[target]
    )
    confirmation = confirm(target, on_split, chosen, seed=seed) if chosen else None
    return Outcome(target, metric, steps, chosen, confirmation)


def run(
    frame: pl.DataFrame,
    cutoff: date,
    *,
    seed: int = SEED,
    trials: int = LIGHTGBM_TRIALS,
    candidates: tuple[str, ...] = CANDIDATES,
    seen: Seen | None = None,
) -> dict[str, Outcome]:
    """The whole experiment on a training set at ``cutoff`` (from
    :func:`credit_risk.train.prepare_frame`): selection on the training rows, then one
    confirmation on validation for each target that chose something.

    ``seen`` is called with the ids of every set the selection fits or scores on (T35.4).
    """
    frame = with_candidates(frame, candidates)
    inner, inner_cutoff = inner_frame(frame, cutoff)
    # The PD's covered terms at the cutoff (D-070), which the LGD of the pipeline uses.
    split = pl.col(SPLIT)
    terms = covered_terms(frame.filter(split == "train"), frame.filter(split == "validation"))
    evaluators = {
        "pd": (
            pd_evaluate(inner, inner_cutoff, seed=seed, trials=trials, seen=seen),
            pd_evaluate(frame, cutoff, seed=seed, trials=trials),
        ),
        "lgd": (
            lgd_evaluate(inner, inner_cutoff, terms, seed=seed, trials=trials, seen=seen),
            lgd_evaluate(frame, cutoff, terms, seed=seed, trials=trials),
        ),
    }
    out: dict[str, Outcome] = {}
    for target, (on_inner, on_split) in evaluators.items():
        start = time.perf_counter()
        out[target] = outcome(target, on_inner, on_split, candidates, seed=seed)
        log.info("%s: %s in %.0f s", target, out[target], time.perf_counter() - start)
    return out


# ---------------------------------------------------------------- what is published

#: Where the result is committed, and the document that publishes it.
REPORT: Final = Path("reports/features/selection.json")
DOCUMENT: Final = Path("docs/features.md")
BEGIN: Final = "<!-- selection tables: generated by make features, do not edit -->"
END: Final = "<!-- end of the selection tables -->"


def _rounded(value: Any) -> Any:
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, dict):
        return {k: _rounded(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [_rounded(v) for v in value]
    return value


def report(found: Mapping[str, Outcome], cutoff: date) -> dict[str, Any]:
    """The result as committed: every step, the chosen features and the confirmation."""
    return {
        "cutoff": f"{cutoff:%Y-%m}",
        "candidates": list(CANDIDATES),
        "step_level": STEP_LEVEL,
        **{
            target: _rounded({**asdict(o), "accepted": list(o.accepted)})
            for target, o in found.items()
        },
    }


def _row(*cells: object) -> str:
    return "| " + " | ".join(str(c) for c in cells) + " |"


def tables(result: Mapping[str, Any]) -> str:
    """The tables of docs/features.md, in Markdown (T35.7 checks the published ones)."""
    lines = [f"Training set at {result['cutoff']}; a step asks for its {result['step_level']:.0%} "
             "interval above zero, the confirmation for 95%.", ""]  # fmt: skip
    for target in METRICS:
        outcome = result[target]
        lines += [
            f"**{target.upper()}** ({outcome['metric']}, on the inner validation):",
            "",
            _row("Step", "Candidate", "Without", "With", "Low", "High", "Passes", "Enters"),
            _row(*["---"] * 8),
        ]
        for n, step in enumerate(outcome["steps"], start=1):
            for t in step["trials"]:
                enters = "yes" if t["candidate"] == step["added"] else ""
                lines.append(
                    _row(n, t["candidate"], t["current"], t["new"], t["low"], t["high"],
                         "yes" if t["passed"] else "", enters)
                )  # fmt: skip
        c = outcome["confirmation"]
        if c is None:
            lines += ["", "Nothing was chosen, so there is nothing to confirm.", ""]
        else:
            verdict = "accepted" if c["accepted"] else "rejected"
            lines += [
                "",
                f"Confirmation on validation of {', '.join(c['features'])}: "
                f"{c['current']} without, {c['new']} with, improvement interval "
                f"[{c['low']}, {c['high']}]: {verdict}.",
                "",
            ]
    return "\n".join(lines)


def published(document: str) -> str:
    """The tables between the markers of the document."""
    start = document.index(BEGIN) + len(BEGIN)
    return document[start : document.index(END)].strip("\n") + "\n"


def publish(document: str, result: Mapping[str, Any]) -> str:
    """The document with the tables of ``result`` between its markers, the rest as it was."""
    head, rest = document.split(BEGIN)
    tail = rest.split(END)[1]
    return f"{head}{BEGIN}\n{tables(result)}{END}{tail}"


def save(result: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")


def at_t0(conn: Any, *, trials: int = LIGHTGBM_TRIALS) -> dict[str, Any]:
    """The experiment on the training set at T0, read from ``conn`` as the system builds
    it (inside a transaction of its own), as committed by :func:`report`."""
    from credit_risk.monitoring.calibrate import REAL
    from credit_risk.snapshot import build_frames
    from credit_risk.train import prepare_frame

    with conn.transaction():
        listings, _, _ = build_frames(conn, REAL.t0)
    return report(run(prepare_frame(listings), REAL.t0, trials=trials), REAL.t0)


def from_database(trials: int = LIGHTGBM_TRIALS) -> dict[str, Any]:
    """:func:`at_t0` on the database of the settings (the exam's, for ``make features``)."""
    import psycopg

    from credit_risk.settings import Settings

    with psycopg.connect(Settings().postgres_conninfo()) as conn:
        return at_t0(conn, trials=trials)


def main(argv: list[str] | None = None) -> None:
    """The command line of ``make features``: the experiment at T0, saved and published."""
    import argparse

    parser = argparse.ArgumentParser(description="The experiment of engineered features.")
    parser.add_argument("--root", type=Path, default=Path(), help="root of the repository")
    parser.add_argument("--trials", type=int, default=LIGHTGBM_TRIALS)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    start = time.perf_counter()
    result = from_database(args.trials)
    save(result, args.root / REPORT)
    path = args.root / DOCUMENT
    path.write_text(publish(path.read_text(), result))
    log.info("the experiment took %.0f minutes", (time.perf_counter() - start) / 60)


if __name__ == "__main__":
    main()
