"""The file of the public demo (step 8.2, D-244, D-245): ``python -m
credit_risk.simulator.demo_file``.

The static demo has no server: it reads one JSON file, made here by the real system. A
runner of GitHub restores the photo of 2018-10 (the system's database, MLflow's and its
models), serves the system's own MLflow and API on it, and asks the API's read-only demo
endpoints (D-241) about a fixed sample of loans of the holdout. Like the measurement of the
business value, it reads the outcomes of the final file, so it lives with the simulator
(T1.11).

The steps, each a check that stops the export when it fails:

1. the ladder of the holdout, with the very code of the measurement (D-244): the model
   and grade investors must give back ``result.json`` exactly (T69.10), so each loan's
   label is the decision of the official measurement at 1.4 x K, not the threshold the
   photo stored;
2. each eligible loan with a known outcome gets one of four labels: good buy, bad buy,
   good skip, missed opportunity (decided by the model investor, then paid or defaulted);
   and for both rivals, the system and the grade, its expected return, the bar of its
   month and why it was bought or skipped, from the very purchases of the measurement
   (T69.16, T69.18); the grade's chance of default and loss come from the grade baseline
   of the month's rule and give back its stored score (T69.17);
3. a stratified sample with a fixed rule and seed (T69.9), with the real proportions of
   the whole holdout beside those of the sample;
4. for each loan of the sample, what the API answered then, what the champion answers now
   (with whether the champion learnt from that loan, T69.5), and the "what if" curves of
   the five values a visitor may move; the curves of the four with a guaranteed direction
   must keep it, with the models of then and with the champion (T69.12); the models of
   then were trained only on loans before the loan's month (T69.4);
5. the file: only fields of a closed list, never free text (T69.13), under 5 MB (T69.14),
   the same bytes for the same inputs (T69.9);
6. read back from disk, every answer in it is asked again of the live API and must be the
   same, bit for bit (T69.11).
"""

import argparse
import json
import logging
import math
import urllib.request
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path
from typing import Any, Final

import numpy as np
import polars as pl
import psycopg
from mlflow import MlflowClient
from psycopg import Connection

from credit_risk import buy_rule, logs, value
from credit_risk.api.demo import EDITABLE, GUARANTEED
from credit_risk.api.scoring import cleaning_errors, frame_of
from credit_risk.buy_rule import NAME as RULE
from credit_risk.buy_rule import BuyRule
from credit_risk.features import FEATURES, build_features
from credit_risk.registry import TRAINING_SET
from credit_risk.settings import Settings
from credit_risk.simulator import business_value
from credit_risk.simulator.business_value import Decided, Ladder
from credit_risk.simulator.pair_change import LISTS
from credit_risk.snapshot import BAD, GOOD, read_features
from credit_risk.storage import LocalStore
from credit_risk.value import GRADE, MODEL, ORACLE

log = logging.getLogger(__name__)

SCHEMA: Final = 1
#: The sample (D-244): about 300 loans, at least ``FLOOR`` of every non-empty stratum.
SAMPLE: Final = 300
FLOOR: Final = 3
SEED: Final = 8
#: The four labels, by (the model investor bought it, the loan was paid).
LABELS: Final[Mapping[tuple[bool, bool], str]] = {
    (True, True): "good_buy",
    (True, False): "bad_buy",
    (False, False): "good_skip",
    (False, True): "missed_opportunity",
}
#: Why an investor bought or skipped a loan (D-247): its expected return reached the bar
#: of the month and the month's money was not spent yet; it did not reach the bar; it did,
#: but the K notes of the month were already bought (the bar aims at 1.4 x K, D-317).
REASONS: Final = ("bought", "below_bar", "budget_spent")
#: How far a score recomputed here, or answered by the API, may be from the stored one:
#: the models ran on another machine, which differs beyond the 9th decimal (E-205).
TOLERANCE: Final = 1e-8
#: The values of each "what if" curve; the loan's own value is added to them.
GRID: Final[Mapping[str, tuple[float, ...]]] = {
    "annual_inc": (15_000, 20_000, 30_000, 40_000, 50_000, 60_000, 75_000, 100_000, 150_000,
                   200_000),
    "fico": (640, 660, 680, 700, 720, 740, 760, 780, 800, 820),
    "inq_last_6mths": (0, 1, 2, 3, 4, 5, 6, 7, 8),
    "dti": (0, 5, 10, 15, 20, 25, 30, 35, 40),
    "loan_amnt": (1_000, 5_000, 10_000, 15_000, 20_000, 25_000, 30_000, 35_000),
}  # fmt: skip
#: The limits of :class:`credit_risk.api.demo.Changes`: a loan's own value outside them
#: has no point on its curve (its stored answer is shown).
LIMITS: Final[Mapping[str, tuple[float, float]]] = {
    "annual_inc": (1_000, 1_000_000),
    "fico": (300, 850),
    "inq_last_6mths": (0, 20),
    "dti": (0, 100),
    "loan_amnt": (1_000, 40_000),
}
#: What the page shows of a loan, as the model sees it (T69.13): never free text.
LOAN_FIELDS: Final = (
    "loan_amnt", "term", "int_rate", "grade", "sub_grade", "emp_length", "home_ownership",
    "verification_status", "purpose", "annual_inc", "fico", "dti", "inq_last_6mths",
    "delinq_2yrs", "pub_rec", "revol_util", "open_acc", "total_acc", "credit_history_months",
)  # fmt: skip
#: Columns of the listing that are free text or locate a person: never in the file.
FREE_TEXT: Final = frozenset(
    {"emp_title", "desc", "title", "url", "zip_code", "addr_state", "member_id"}
)
#: The numbers of an answer kept on each point of a curve.
POINT: Final = ("pd", "lgd", "expected_loss", "el_rate", "expected_return")
#: Every key the file may hold, at any depth (T69.13).
KEYS: Final = frozenset(
    {
        "schema", "photo", "version", "commit", "month", "window", "result", "investors",
        "headline", "name", "notes", "invested", "annual_return", "dollars", "difference",
        "low", "high", "reference", "months_won", "months", "verdict", "sample", "rule",
        "size", "floor", "seed", "strata", "population", "proportions", "period", "label",
        "outcome", "variables", "grid", "direction", "loans", "id", "listed", "loan",
        "decision", "model_buys", "grade_buys", "versus_grade", "note_gain", "at_the_time",
        "champion", "seen_in_training", "pd", "lgd", "ead", "expected_loss", "el_rate",
        "expected_return", "covered", "note", "reasons", "feature", "contribution", "value",
        "versions", "buy_rule", "inputs", "what_if", *LABELS.values(), *LOAN_FIELDS,
        "paid", "defaulted", "same", "model_better", "grade_better", "model", "A", "B", "C",
        "D", "E", "F", "G", "rivals", "bar", "reason", *REASONS,
    }
)  # fmt: skip
#: The page must load fast (T69.14).
MAX_BYTES: Final = 5_000_000
OUT: Final = Path("demo/loans.json")


class ExportError(RuntimeError):
    """A check of the export failed: no file is written."""


# ---------------------------------------------------------------- 1. the ladder (T69.10)


def _json(value: Any) -> Any:
    return json.loads(json.dumps(business_value._clean(value)))


def reproduced(four: Ladder, result: Mapping[str, Any]) -> None:
    """The model and grade investors are exactly those of ``result.json`` (T69.10)."""
    for name in (MODEL, GRADE):
        got = _json(asdict(four.market.investor(name, four.bought[name])))
        if got != result["investors"][name]:
            raise ExportError(
                f"the {name} investor gives {got}, not {result['investors'][name]} as in"
                " result.json: the labels would not be those of the measurement"
            )


# ---------------------------------------------------------------- 2. the labels


def labelled(four: Ladder, grades: Mapping[int, str]) -> pl.DataFrame:
    """Each loan of the holdout with a known outcome, its decisions and its label."""
    model, grade = set(four.decided[MODEL]), set(four.decided[GRADE])
    rows = []
    for r in four.known.sort("issue_d", "id").iter_rows(named=True):
        status = r["loan_status"]
        if status not in (*GOOD, *BAD):
            raise ExportError(f"loan {r['id']}: an outcome that is neither paid nor defaulted")
        paid = status in GOOD
        buys = r["id"] in model
        rows.append(
            {
                "id": int(r["id"]),
                "listed": r["issue_d"],
                "grade": grades[int(r["id"])],
                "outcome": "paid" if paid else "defaulted",
                "model_buys": buys,
                "grade_buys": r["id"] in grade,
                "label": LABELS[(buys, paid)],
                "note_gain": float(sum(four.flows[int(r["id"])].values())),
                "annual_return": float(r[ORACLE]),
            }
        )
    return pl.DataFrame(rows, schema={
        "id": pl.Int64, "listed": pl.Date, "grade": pl.String, "outcome": pl.String,
        "model_buys": pl.Boolean, "grade_buys": pl.Boolean, "label": pl.String,
        "note_gain": pl.Float64, "annual_return": pl.Float64,
    })  # fmt: skip


def versus_grade(row: Mapping[str, Any]) -> str:
    """Who decided better on this one loan: buying a paid loan or skipping a defaulted one
    is right."""
    if row["model_buys"] == row["grade_buys"]:
        return "same"
    right = row["model_buys"] == (row["outcome"] == "paid")
    return "model_better" if right else "grade_better"


# ---------------------------------------------------------------- 2b. the two rivals (D-247)


def reasons(
    scored: pl.DataFrame, cut: Mapping[date, float], k: Mapping[date, int]
) -> dict[int, str]:
    """Why one investor bought or skipped each loan of ``scored`` (``id``, ``issue_d``,
    ``score``), with the very purchases of the measurement (``value.buy_by_threshold``,
    T69.18): bought; below the bar of its month (or no score); or at the bar or above, but
    the K notes of the month were already bought, in id order."""
    bought = set(value.buy_by_threshold(scored, cut, k)["id"].to_list())
    out = {}
    for r in scored.iter_rows(named=True):
        score = r["score"]
        if r["id"] in bought:
            out[int(r["id"])] = "bought"
        elif score is None or math.isnan(score) or score < cut[r["issue_d"]]:
            out[int(r["id"])] = "below_bar"
        else:
            out[int(r["id"])] = "budget_spent"
    return out


def rivals(found: Decided, four: Ladder) -> dict[int, dict[str, dict[str, Any]]]:
    """For each eligible loan, what the system and the grade decided and why: the score
    they decided on (rounded as the measurement rounds it, E-206), the bar of the month and
    the reason (T69.16). The purchases must be those of the ladder, or nothing is written."""
    loans = business_value.rounded(found.loans)
    out: dict[int, dict[str, dict[str, Any]]] = {int(i): {} for i in loans["id"].to_list()}
    for name in (MODEL, GRADE):
        scored = loans.select("id", "issue_d", pl.col(name).alias("score"))
        why = reasons(scored, found.cut[name], found.k)
        bought = sorted(i for i, w in why.items() if w == "bought")
        if bought != sorted(int(i) for i in four.decided[name]):
            raise ExportError(f"the {name} reasons are not the purchases of the measurement")
        for r in scored.iter_rows(named=True):
            out[int(r["id"])][name] = {
                "expected_return": r["score"],
                "bar": found.cut[name][r["issue_d"]],
                "reason": why[int(r["id"])],
            }
    return out


def delivered(conn: Connection[Any], loan_id: int) -> dict[str, str | None]:
    """The listing of a loan as it was delivered, from its first stored prediction (D-242)."""
    found = conn.execute(
        "SELECT request FROM serving.predictions WHERE loan_id = %s ORDER BY prediction_id LIMIT 1",
        (loan_id,),
    ).fetchone()
    if found is None:
        raise ExportError(f"loan {loan_id} was never scored")
    return dict(found[0])


def graded(rule: BuyRule, listing: Mapping[str, str | None]) -> dict[str, float | None]:
    """The grade's view of a delivered listing: the chance of default and the loss of the
    grade baseline of ``rule``, and the expected return they give (T69.17)."""
    raw = frame_of([dict(listing)])
    typed, errors = cleaning_errors(raw)
    if errors[0]:
        raise ExportError(f"a delivered listing that does not clean: {errors[0]}")
    features = build_features(typed)
    pd_ = rule.grade_pd.predict_pd(features).to_numpy().astype(np.float64)
    lgd = rule.grade_lgd.predict_lgd(features).to_numpy().astype(np.float64)
    score = rule.score(pd_, lgd, features)

    def one(v: Any) -> float | None:
        return None if math.isnan(float(v[0])) else float(v[0])

    return {"pd": one(pd_), "lgd": one(lgd), "expected_return": one(score)}


def judged(
    conn: Connection[Any],
    models: "Models",
    loan: Mapping[str, Any],
    rival: Mapping[str, Mapping[str, Any]],
    stored: Mapping[str, Any],
) -> dict[str, dict[str, Any]]:
    """The rivals of one loan for the page (T69.16, T69.17). Three checks stop the export:
    the rule of the month is the one the API names; the system's stored score is the
    expected return the API answers; the grade's stored score is what its baseline gives."""
    loan_id = int(loan["id"])
    version = str(stored["rule_version"])
    if loan["at_the_time"]["versions"]["buy_rule"] != version:
        raise ExportError(f"loan {loan_id}: the API names another rule than the month's")
    answered = loan["at_the_time"]["expected_return"]
    if not _close(answered, stored[MODEL]):
        raise ExportError(f"loan {loan_id}: the API's expected return is not the stored score")
    grade = graded(models.rule(version), delivered(conn, loan_id))
    if not _close(grade["expected_return"], stored[GRADE]):
        raise ExportError(f"loan {loan_id}: the grade baseline does not give its stored score")
    return {
        MODEL: dict(rival[MODEL]),
        GRADE: {"pd": grade["pd"], "lgd": grade["lgd"], **rival[GRADE]},
    }


def _close(a: float | None, b: float | None) -> bool:
    if a is None or b is None or math.isnan(a) or math.isnan(b):
        return (a is None or math.isnan(a)) and (b is None or math.isnan(b))
    return abs(a - b) <= TOLERANCE


# ---------------------------------------------------------------- 3. the sample (T69.9)

STRATA: Final = ("grade", "outcome", "model_buys", "grade_buys")


def allocation(sizes: Mapping[Any, int], size: int, floor: int) -> dict[Any, int]:
    """How many loans of each stratum: ``min(n, floor)`` each, the rest of ``size`` in
    proportion to what is left of each, by the largest remainders (ties by stratum)."""
    take = {s: min(n, floor) for s, n in sizes.items()}
    left = {s: n - take[s] for s, n in sizes.items()}
    rest = min(size - sum(take.values()), sum(left.values()))
    if rest <= 0:
        return take
    total = sum(left.values())
    shares = {s: rest * n / total for s, n in left.items()}
    extra = {s: math.floor(v) for s, v in shares.items()}
    order = sorted(shares, key=lambda s: (-(shares[s] - extra[s]), str(s)))
    for s in order[: rest - sum(extra.values())]:
        extra[s] += 1
    return {s: take[s] + extra[s] for s in sizes}


def sample(frame: pl.DataFrame, size: int = SAMPLE, floor: int = FLOOR,
           seed: int = SEED) -> list[int]:  # fmt: skip
    """The ids of the sample: stratified by grade, outcome and the two decisions, with a
    seeded choice inside each stratum; the same frame always gives the same ids."""
    rng = np.random.default_rng(seed)
    groups = {
        tuple(k): sorted(g["id"].to_list()) for k, g in frame.group_by(STRATA, maintain_order=False)
    }
    keys = sorted(groups, key=str)
    counts = allocation({k: len(groups[k]) for k in keys}, size, floor)
    chosen: list[int] = []
    for k in keys:
        ids = groups[k]
        chosen += [ids[i] for i in sorted(rng.choice(len(ids), counts[k], replace=False))]
    return sorted(chosen)


def proportions(frame: pl.DataFrame) -> dict[str, dict[str, float]]:
    """The share of each label, outcome and grade."""
    n = frame.height
    return {
        column: {str(k): v / n for k, v in sorted(Counter(frame[column].to_list()).items())}
        for column in ("label", "outcome", "grade")
    }


# ---------------------------------------------------------------- 4. the answers of the API


class Api:
    """The live API of the system, asked over HTTP as the page asks it (T69.11)."""

    def __init__(self, url: str, timeout: float = 30.0) -> None:
        if not url.startswith(("http://127.0.0.1", "http://localhost")):
            raise ExportError(f"the export asks only an API on this machine, not {url}")
        self.url = url.rstrip("/")
        self.timeout = timeout

    def _call(self, request: urllib.request.Request) -> dict[str, Any]:
        with urllib.request.urlopen(request, timeout=self.timeout) as answer:  # noqa: S310
            body: dict[str, Any] = json.load(answer)
        body.pop("request_id", None)
        return body

    def loan(self, loan_id: int) -> dict[str, Any]:
        # Only http on this machine: checked when made.
        return self._call(urllib.request.Request(f"{self.url}/demo/loans/{loan_id}"))  # noqa: S310

    def what_if(self, loan_id: int, changes: Mapping[str, float]) -> dict[str, Any]:
        data = json.dumps({"loan_id": loan_id, "changes": dict(changes)}).encode()
        return self._call(
            urllib.request.Request(  # noqa: S310 - only http on this machine, checked when made
                f"{self.url}/demo/what-if", data=data,
                headers={"Content-Type": "application/json"}, method="POST",
            )
        )  # fmt: skip


def _value(name: str, value: float) -> float | int:
    return int(value) if name == "inq_last_6mths" else float(value)


def points(name: str, own: float | None) -> list[float | int]:
    """The values of the curve of ``name``: the grid and the loan's own, inside the limits."""
    low, high = LIMITS[name]
    values = set(GRID[name])
    if own is not None and low <= own <= high:
        values.add(own)
    return [_value(name, v) for v in sorted(values)]


def curves(api: Api, loan_id: int, inputs: Mapping[str, float | None]) -> tuple[
    dict[str, list[dict[str, Any]]], dict[str, list[float | None]]
]:  # fmt: skip
    """The "what if" curve of each value, with the models of then; and the champion's PD
    on the same points, for the check of the directions."""
    shown: dict[str, list[dict[str, Any]]] = {}
    champion: dict[str, list[float | None]] = {}
    for name in EDITABLE:
        shown[name], champion[name] = [], []
        for v in points(name, inputs.get(name)):
            answer = api.what_if(loan_id, {name: v})
            shown[name].append({"value": v, **{k: answer["at_the_time"][k] for k in POINT}})
            champion[name].append(answer["champion"]["pd"])
    return shown, champion


def against_direction(values: Sequence[float | int], pd_: Sequence[float | None],
                      direction: int) -> list[float | int]:  # fmt: skip
    """The values where the PD moves against ``direction`` from the point before (T69.12)."""
    out = []
    for i in range(1, len(values)):
        before, after = pd_[i - 1], pd_[i]
        if before is not None and after is not None and direction * (after - before) < 0:
            out.append(values[i])
    return out


def directions(loan_id: int, shown: Mapping[str, list[dict[str, Any]]],
               champion: Mapping[str, Sequence[float | None]]) -> None:  # fmt: skip
    """The four guaranteed values keep their direction, then and now, or nothing is written
    (T69.12)."""
    wrong = []
    for name, direction in GUARANTEED.items():
        values = [p["value"] for p in shown[name]]
        for who, pd_ in (("then", [p["pd"] for p in shown[name]]), ("now", champion[name])):
            bad = against_direction(values, pd_, direction)
            if bad:
                wrong.append(f"{name} {who} at {bad}")
    if wrong:
        raise ExportError(f"loan {loan_id}: the PD goes against its guaranteed direction: {wrong}")


# ---------------------------------------------------------------- 4b. what the models saw


@dataclass
class Models:
    """The training set of each registered version, read from the registry (D-061)."""

    prefix: str = ""
    _rules: dict[str, BuyRule] = field(default_factory=dict, repr=False)

    def training_set(self, kind: str, version: str) -> str:
        name = f"{self.prefix}{RULE}" if kind == "buy_rule" else f"{self.prefix}{kind}"
        tags = MlflowClient().get_model_version(name, version).tags
        if TRAINING_SET not in tags:
            raise ExportError(f"{name} version {version} has no training set")
        return str(tags[TRAINING_SET])

    def rule(self, version: str) -> BuyRule:
        """A registered buy rule, loaded once."""
        if version not in self._rules:
            self._rules[version] = buy_rule.load(f"{self.prefix}{RULE}", version)
        return self._rules[version]


def cutoffs(conn: Connection[Any], training_sets: Iterable[str]) -> dict[str, date]:
    wanted = sorted(set(training_sets))
    rows = conn.execute(
        "SELECT version, cutoff FROM ops.training_sets WHERE version = ANY(%s)", (wanted,)
    ).fetchall()
    found = {str(v): c for v, c in rows}
    missing = [t for t in wanted if t not in found]
    if missing:
        raise ExportError(f"training sets with no manifest: {missing}")
    return found


def point_in_time(conn: Connection[Any], models: Models, loans: Sequence[Mapping[str, Any]],
                  training_set: Callable[[str, str], str] | None = None) -> None:  # fmt: skip
    """The PD and LGD that answered each loan were trained before its month (T69.4)."""
    of = training_set or models.training_set
    sets = {
        (kind, v): of(kind, v)
        for loan in loans
        for kind, v in loan["at_the_time"]["versions"].items()
        if kind in ("pd", "lgd") and v is not None
    }
    cut = cutoffs(conn, sets.values())
    late = []
    for loan in loans:
        listed = date.fromisoformat(loan["listed"])
        for kind in ("pd", "lgd"):
            version = loan["at_the_time"]["versions"][kind]
            if cut[sets[(kind, version)]] >= listed:
                late.append(f"loan {loan['id']}: {kind} {version}")
    if late:
        raise ExportError(f"answered by a model trained up to its own month or later: {late}")


class Seen:
    """Whether a loan is in the training set of a model (T69.5): its features file, read
    and checked against its hash (D-061)."""

    def __init__(self, conn: Connection[Any], models: Models, root: Path) -> None:
        self.conn = conn
        self.models = models
        self.store = LocalStore(root)
        self._ids: dict[str, set[int]] = {}

    def ids(self, training_set: str) -> set[int]:
        if training_set not in self._ids:
            frame = read_features(self.conn, self.store, training_set)
            self._ids[training_set] = set(frame["id"].to_list())
        return self._ids[training_set]

    def __call__(self, loan_id: int, versions: Mapping[str, str | None]) -> dict[str, bool]:
        return {
            kind: loan_id in self.ids(self.models.training_set(kind, str(versions[kind])))
            for kind in ("pd", "lgd")
        }


# ---------------------------------------------------------------- 5. the file


def entry(api: Api, row: Mapping[str, Any], seen: Callable[..., dict[str, bool]]) -> dict[str, Any]:
    """Everything the page shows of one loan."""
    loan_id = int(row["id"])
    shown = api.loan(loan_id)
    same = api.what_if(loan_id, {})
    features = same["features"]
    what_if, champion = curves(api, loan_id, shown["inputs"])
    directions(loan_id, what_if, champion)
    return {
        "id": loan_id,
        "listed": shown["listed"],
        "loan": {k: features.get(k) for k in LOAN_FIELDS},
        "inputs": shown["inputs"],
        "decision": {
            "model_buys": row["model_buys"],
            "grade_buys": row["grade_buys"],
            "outcome": row["outcome"],
            "label": row["label"],
            "versus_grade": versus_grade(row),
            "note_gain": row["note_gain"],
            "annual_return": row["annual_return"],
        },
        "at_the_time": shown["at_the_time"],
        "champion": {
            **shown["champion"],
            "seen_in_training": seen(loan_id, shown["champion"]["versions"]),
        },
        "what_if": what_if,
    }


def keys(value: Any) -> set[str]:
    """Every key of a document, at any depth."""
    if isinstance(value, dict):
        return set(value) | {k for v in value.values() for k in keys(v)}
    if isinstance(value, list):
        return {k for v in value for k in keys(v)}
    return set()


def closed(document: Mapping[str, Any]) -> None:
    """Only keys of the closed list; reasons name features only; no free text (T69.13)."""
    found = keys(document)
    if found - KEYS:
        raise ExportError(f"fields outside the closed list: {sorted(found - KEYS)}")
    if found & FREE_TEXT:
        raise ExportError(f"free text in the file: {sorted(found & FREE_TEXT)}")
    for loan in document["loans"]:
        named = {r["feature"] for part in ("at_the_time", "champion")
                 for r in loan[part]["reasons"]}  # fmt: skip
        if named - set(FEATURES):
            raise ExportError(f"loan {loan['id']}: reasons that are not features: {named}")


def encode(document: Mapping[str, Any]) -> bytes:
    """The bytes of the file: sorted keys, no spaces, so the same document is the same file."""
    return json.dumps(document, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def write(document: Mapping[str, Any], path: Path) -> Path:
    closed(document)
    data = encode(document)
    if len(data) >= MAX_BYTES:
        raise ExportError(f"the file has {len(data)} bytes, the page wants under {MAX_BYTES}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def document(
    photo: Mapping[str, str],
    result: Mapping[str, Any],
    frame: pl.DataFrame,
    chosen: Sequence[int],
    loans: Sequence[Mapping[str, Any]],
    *,
    size: int = SAMPLE,
    floor: int = FLOOR,
    seed: int = SEED,
) -> dict[str, Any]:
    picked = frame.filter(pl.col("id").is_in(list(chosen)))
    return {
        "schema": SCHEMA,
        "photo": {k: photo[k] for k in ("version", "commit", "month")},
        "window": result["window"],
        "result": {
            "investors": {n: result["investors"][n] for n in (MODEL, GRADE)},
            "headline": result["headline"],
            "verdict": result["verdict"],
        },
        "sample": {
            "rule": (
                f"Stratified by {', '.join(STRATA)}: at least {floor} loans of every"
                f" stratum, the rest of {size} in proportion to its size; chosen at random"
                f" inside each stratum with seed {seed}."
            ),
            "size": len(chosen),
            "floor": floor,
            "seed": seed,
            "strata": frame.select(STRATA).unique().height,
            "population": frame.height,
        },
        "proportions": {"period": proportions(frame), "sample": proportions(picked)},
        "variables": [
            {"name": n, "grid": list(GRID[n]), "direction": GUARANTEED.get(n, 0)} for n in EDITABLE
        ],
        "loans": list(loans),
    }


# ---------------------------------------------------------------- 6. the file is the API


def same_as_the_api(path: Path, api: Api) -> int:
    """Read back from disk, every answer of the file is asked again of the live API and
    must be the same, bit for bit (T69.11); returns how many answers were compared."""
    saved = json.loads(path.read_bytes())
    compared = 0
    for loan in saved["loans"]:
        shown = api.loan(loan["id"])
        champion = {k: v for k, v in loan["champion"].items() if k != "seen_in_training"}
        if (shown["at_the_time"], shown["champion"], shown["inputs"]) != (
            loan["at_the_time"],
            champion,
            loan["inputs"],
        ):
            raise ExportError(f"loan {loan['id']}: the file differs from the API")
        compared += 1
        for name, curve in loan["what_if"].items():
            for point in curve:
                answer = api.what_if(loan["id"], {name: point["value"]})["at_the_time"]
                if {k: answer[k] for k in POINT} != {k: point[k] for k in POINT}:
                    raise ExportError(
                        f"loan {loan['id']}: {name} = {point['value']} differs from the API"
                    )
                compared += 1
    return compared


# ---------------------------------------------------------------- the whole export


def grades_of(conn: Connection[Any], ids: Sequence[int]) -> dict[int, str]:
    rows = conn.execute(
        "SELECT id, grade FROM clean.listings WHERE id = ANY(%s)", (list(ids),)
    ).fetchall()
    return {int(i): str(g) for i, g in rows}


def export(
    conn: Connection[Any],
    prepared: pl.LazyFrame,
    api: Api,
    seen: Callable[..., dict[str, bool]],
    models: Models,
    result: Mapping[str, Any],
    photo: Mapping[str, str],
    *,
    window: Sequence[date] = business_value.WINDOW,
    aim: float,
    lists: Path = LISTS,
    size: int = SAMPLE,
    floor: int = FLOOR,
    seed: int = SEED,
) -> dict[str, Any]:
    """The document of the file (see the module); raises :class:`ExportError` on any
    failed check, before anything is written."""
    window = tuple(window)
    found, _, check = business_value.checks(conn, window, (), aim, lists)
    if not check.passed:
        raise ExportError("the shortfall check of the measurement fails on this photo")
    four = business_value.ladder(prepared, found, window)
    reproduced(four, result)
    frame = labelled(four, grades_of(conn, four.known["id"].to_list()))
    chosen = sample(frame, size, floor, seed)
    rows = {r["id"]: r for r in frame.iter_rows(named=True)}
    both = rivals(found, four)
    stored = {
        int(r["id"]): r
        for r in found.loans.select("id", MODEL, GRADE, "rule_version").iter_rows(named=True)
    }
    loans = []
    for i, loan_id in enumerate(chosen, 1):
        made = entry(api, rows[loan_id], seen)
        made["rivals"] = judged(conn, models, made, both[loan_id], stored[loan_id])
        loans.append(made)
        if i % 25 == 0:
            log.info("demo file: %d of %d loans", i, len(chosen))
    point_in_time(conn, models, loans)
    return document(photo, result, frame, chosen, loans, size=size, floor=floor, seed=seed)


def main(argv: list[str] | None = None) -> int:  # pragma: no cover - the workflow (T69.15)
    from credit_risk.simulator.clock import WorldSettings
    from credit_risk.simulator.publish import load_prepared

    parser = argparse.ArgumentParser(description="The file of the public demo (D-245).")
    parser.add_argument("--api", required=True, help="the live API, on this machine")
    parser.add_argument("--training-sets", type=Path, required=True)
    parser.add_argument("--photo-version", required=True)
    parser.add_argument("--photo-commit", required=True)
    parser.add_argument("--photo-month", required=True)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    logs.setup()
    result = business_value.read_result()
    if result is None or result.get("status") != "measured":
        raise ExportError("no measured result.json: the labels come from the measurement")
    business_value.built_with_rule(args.photo_commit)
    aim = business_value.photo_aim(args.photo_commit)
    world = WorldSettings().world()
    prepared = load_prepared(world.source, world.cache, world.source_sha256)
    api = Api(args.api)
    models = Models()
    photo = {"version": args.photo_version, "commit": args.photo_commit,
             "month": args.photo_month}  # fmt: skip
    with psycopg.connect(Settings().postgres_conninfo()) as conn:
        seen = Seen(conn, models, args.training_sets)
        made = export(conn, prepared.loans, api, seen, models, result, photo, aim=aim)
    path = write(made, args.out)
    log.info("demo file: %d loans, %d bytes, written to %s", len(made["loans"]),
             path.stat().st_size, path)  # fmt: skip
    compared = same_as_the_api(path, api)
    log.info("demo file: the same as the live API in all %d answers", compared)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
