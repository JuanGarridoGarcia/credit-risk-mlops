"""The read-only endpoints of the public demo (step 8.2, D-241 to D-245).

- ``GET /demo/loans/{loan_id}``: what the system answered for a loan when it was listed,
  read from ``serving.predictions``, next to what the current champion answers for it;
- ``POST /demo/what-if``: the same loan with up to five of its values changed
  (:data:`EDITABLE`), scored by the models it had at the time (point in time, D-242)
  and by the current champion.

Nothing is ever written but the row of ``serving.requests`` every request leaves
(D-241): no prediction is saved, no threshold is read (a missing one would raise the
alert of D-225) and no model of the system changes. The models of the time are loaded
from the registry into a small cache of their own (:class:`Versions`), apart from the
champions in use, which a failure here never touches.
"""

import logging
import threading
from collections import OrderedDict
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Final

from pydantic import BaseModel, ConfigDict, Field

from credit_risk.api.champions import Source
from credit_risk.api.scoring import NOT_COVERED, Champions, Scored, cleaning_errors, frame_of, score
from credit_risk.buy_rule import BuyRule
from credit_risk.model import LGDModel, PDModel

log = logging.getLogger(__name__)

#: The values a visitor may change, in the order the page shows them (D-243): the most
#: important and plainest of the PD's inputs. The first four have a guaranteed direction
#: (D-080); the amount has none.
EDITABLE: Final = ("annual_inc", "fico", "inq_last_6mths", "dti", "loan_amnt")
#: The direction of the PD each value is held to: +1 more risk as it grows, -1 less.
GUARANTEED: Final[Mapping[str, int]] = {
    "annual_inc": -1,
    "fico": -1,
    "inq_last_6mths": 1,
    "dti": 1,
}
#: Half the width of a FICO range of Lending Club (e.g. 690 to 694): a credit score of
#: ``v`` is delivered as the range ``v - 2`` to ``v + 2``, whose midpoint is ``v``.
FICO_HALF_RANGE: Final = 2.0
#: Models of the time kept loaded at once (each a few MB); the oldest unused goes first.
CACHE_SIZE: Final = 16


class Changes(BaseModel):
    """The values to change; any other field is refused (D-243). The limits are those a
    person could have: they keep a visitor inside numbers the page can explain."""

    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)

    annual_inc: float | None = Field(default=None, ge=1_000, le=1_000_000)
    fico: float | None = Field(default=None, ge=300, le=850)
    inq_last_6mths: int | None = Field(default=None, ge=0, le=20)
    dti: float | None = Field(default=None, ge=0, le=100)
    loan_amnt: float | None = Field(default=None, ge=1_000, le=40_000)

    def given(self) -> dict[str, float]:
        return {k: float(v) for k, v in self.model_dump().items() if v is not None}


class WhatIf(BaseModel):
    """A stored loan and the values to change in it."""

    model_config = ConfigDict(extra="forbid")

    loan_id: int = Field(ge=1)
    changes: Changes = Field(default_factory=Changes)


class LoadError(RuntimeError):
    """A model of the time could not be loaded."""


class Versions:
    """The models of past versions, loaded on demand and kept in a bounded cache (T69.7).

    Apart from the champions in use: a version that cannot be loaded raises
    :class:`LoadError` and changes nothing else.
    """

    def __init__(self, source: Source, size: int = CACHE_SIZE) -> None:
        self.source = source
        self.size = size
        self._cache: OrderedDict[tuple[str, str], Any] = OrderedDict()
        self._lock = threading.Lock()

    def __len__(self) -> int:
        return len(self._cache)

    def get(self, kind: str, version: str) -> Any:
        key = (kind, version)
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
                return self._cache[key]
            try:
                model = self.source.load(kind, version)
            except Exception as error:
                log.error("demo: could not load %s version %s: %r", kind, version, error)
                raise LoadError(f"could not load the {kind} model version {version}") from error
            wanted = {"pd": PDModel, "lgd": LGDModel, "buy_rule": BuyRule}[kind]
            if not isinstance(model, wanted):
                raise LoadError(f"the {kind} version {version} is not a {wanted.__name__}")
            self._cache[key] = model
            while len(self._cache) > self.size:
                self._cache.popitem(last=False)
            return model

    def champions(self, pd_version: str, lgd_version: str, rule_version: str | None) -> Champions:
        """The models a loan was scored with, as one set (point in time, D-242)."""
        rule = self.get("buy_rule", rule_version) if rule_version else None
        return Champions(
            self.get("pd", pd_version),
            self.get("lgd", lgd_version),
            pd_version,
            lgd_version,
            rule,
            rule_version,
        )


@dataclass(frozen=True)
class First:
    """The first prediction the system stored for a loan: the one made when it was listed."""

    values: dict[str, Any]
    request: dict[str, str | None]


def changed(
    request: Mapping[str, str | None], changes: Mapping[str, float]
) -> dict[str, str | None]:
    """The delivered listing with ``changes`` written as the provider would write them."""
    item = dict(request)
    for name, value in changes.items():
        if name == "fico":
            item["fico_range_low"] = repr(value - FICO_HALF_RANGE)
            item["fico_range_high"] = repr(value + FICO_HALF_RANGE)
        else:
            item[name] = repr(value)
    return item


class ContractError(ValueError):
    """A changed listing breaks the rules of the delivery contract (D-116)."""

    def __init__(self, errors: list[dict[str, Any]]) -> None:
        super().__init__("the changed listing breaks the delivery contract")
        self.errors = errors


def rescore(champions: Champions, item: Mapping[str, str | None]) -> Scored:
    """Score one listing as ``/predict`` does, with no threshold and nothing saved."""
    raw = frame_of([dict(item)])
    typed, errors = cleaning_errors(raw)
    if errors[0]:
        raise ContractError(errors[0])
    return score(champions, typed, raw)[0]


def inputs(features: Mapping[str, Any]) -> dict[str, float | None]:
    """The values of :data:`EDITABLE` as the model sees them."""
    return {name: _float(features.get(name)) for name in EDITABLE}


def _float(value: Any) -> float | None:
    return None if value is None else float(value)


def risk(s: Scored, champions: Champions) -> dict[str, Any]:
    """What the demo shows of a scored loan: its risk, the reasons and the versions."""
    return {
        "covered": s.covered,
        "note": None if s.covered else NOT_COVERED,
        "pd": s.pd,
        "lgd": s.lgd,
        "ead": s.ead,
        "expected_loss": s.expected_loss,
        "el_rate": s.el_rate,
        "expected_return": s.expected_return,
        "reasons": s.reasons,
        "versions": champions.versions(),
    }


def stored_risk(values: Mapping[str, Any]) -> dict[str, Any]:
    """The same view of a stored prediction (T69.1)."""
    covered = bool(values["covered"])
    return {
        "covered": covered,
        "note": None if covered else NOT_COVERED,
        "pd": values["pd"],
        "lgd": values["lgd"],
        "ead": values["ead"],
        "expected_loss": values["expected_loss"],
        "el_rate": values["el_rate"],
        "expected_return": values["expected_return"],
        "reasons": values["reasons"] or [],
        "versions": {
            "pd": values["pd_version"],
            "lgd": values["lgd_version"],
            "buy_rule": values["rule_version"],
        },
    }
