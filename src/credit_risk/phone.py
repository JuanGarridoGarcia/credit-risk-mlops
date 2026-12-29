"""What the phone shows of an alert: a headline and one plain sentence (D-268).

``Alert.message`` is for the dashboards and the logs: exact, with versions and intervals.
A message on a phone is read in two seconds, so every kind that is delivered (a warning or
an error) has here its own words, made from the same measured values. Grafana adds the
month and a link to the dashboard that explains it (``grafana/provisioning/alerting``).
"""

import logging
from collections.abc import Callable, Mapping
from datetime import date
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from credit_risk.alerts import Alert

log = logging.getLogger(__name__)

#: The names of the models and of what they predict, as a reader would say them.
MODELS: Final = {"pd": "default model", "lgd": "loss model", "buy_rule": "buying rule"}
PREDICTIONS: Final = {
    "pd": "chance of default",
    "lgd": "loss after a default",
    "el_rate": "expected loss",
}


def _points(share: float) -> str:
    """A difference of shares in points: 0.038 is "3.8 points"."""
    number = f"{abs(share) * 100:.1f}".removesuffix(".0")
    return f"{number} point{'' if number == '1' else 's'}"


def _model(alert: "Alert") -> str:
    return MODELS.get(alert.model or "", alert.model or "model")


def _cohort(alert: "Alert") -> str:
    month = date.fromisoformat(f"{alert.details['cohort']}-01")
    return f"Loans from {month:%B %Y} ({alert.details['term']} months)"


def _step(alert: "Alert") -> str:
    if not alert.task:
        return "The run"
    many = "," in alert.task
    return f'The step{"s" if many else ""} "{alert.task.replace(",", ", ")}"'


def _promoted(alert: "Alert") -> str:
    instead = f", instead of version {alert.previous}" if alert.previous else ""
    return f"Version {alert.version} of the {_model(alert)} decides from now on{instead}."


def _drift(alert: "Alert") -> str:
    d = alert.details
    return (
        f"The predicted {PREDICTIONS[d['subject']]} no longer looks like it did in training. "
        f"Drift: {d['psi']:.2f}. Limit: {d['threshold']:.2f}."
    )


def _early(alert: "Alert") -> str:
    ratio = alert.details["ratio"]
    more = f"{ratio:.1f} times as often as" if ratio >= 2 else f"{(ratio - 1) * 100:.0f}% more than"
    return (
        f"{_cohort(alert)} defaulted {more} expected in their first year. "
        "They have not matured yet."
    )


def _drop(alert: "Alert") -> str:
    d = alert.details
    matured = f"{_cohort(alert)} have matured: "
    if d["metric"] == "auc":
        return (
            f"{matured}the model told the good ones from the bad ones worse than promised. "
            f"Score: {d['auc']:.2f}, against {d['validation_auc']:.2f} when it was chosen."
        )
    if d["metric"] == "lgd_level":
        return (
            f"{matured}the predicted loss after a default was off by {_points(d['lgd_level'])}. "
            f"Limit: {_points(d['threshold'])}."
        )
    return (
        f"{matured}the predicted default rate was off by {_points(d['calibration_error'])}. "
        f"Limit: {_points(d['margin'])}."
    )


def _shift(alert: "Alert") -> str:
    d = alert.details
    return (
        f"Version {alert.version} of the {_model(alert)} had to be corrected by "
        f"{_points(d['shift'])} to match recent losses. Limit: {_points(d['threshold'])}. "
        f"It was {'accepted' if d['promoted'] else 'not accepted'}."
    )


#: Kind of alert -> its headline and its sentence. T30.5: every kind delivered is here.
WORDS: Final[Mapping[str, tuple[str, Callable[["Alert"], str]]]] = {
    "flow_failed": (
        "The month did not finish",
        lambda a: f"{_step(a)} stopped with an error, and what came after did not run.",
    ),
    "promoted": ("New model in charge", _promoted),
    "rolled_back": (
        "Back to an earlier model",
        lambda a: (
            f"The {_model(a)} was sent back by hand from version {a.previous} to "
            f"version {a.version}."
        ),
    ),
    "model_load_failed": (
        "The new model did not load",
        lambda a: (
            "The API could not load it and goes on with the one it had."
            if a.details.get("kept")
            else "The API could not load it and has no other, so it answers nothing yet."
        ),
    ),
    "reload_failed": (
        "The API missed a notice",
        lambda _: "It was not told to look for new models. It also looks by itself, a bit later.",
    ),
    "no_threshold": (
        "No loan can be bought",
        lambda _: (
            "The models changed and this month has no minimum return for them yet. "
            "Buying waits until there is one."
        ),
    ),
    "training_skipped": (
        "Training found no model",
        lambda a: (
            f"No new {_model(a)} could be chosen. Version {a.version} is the one that decides."
        ),
    ),
    "task_killed": (
        "A step died",
        lambda a: (
            f"{_step(a)} stopped without saying why: it ran out of memory, or its "
            "container was stopped."
        ),
    ),
    "prediction_drift": ("The predictions are drifting", _drift),
    "early_warning": ("Early warning", _early),
    "performance_drop": ("Model performance drop", _drop),
    "lgd_level_shift": ("Large correction of a model", _shift),
}


def words(alert: "Alert") -> tuple[str | None, str | None]:
    """The headline and the sentence of ``alert``; nothing for an info, never delivered.

    An alert is never lost for its words: if they cannot be made, its message is used.
    """
    if alert.severity == "info":
        return None, None
    headline, sentence = WORDS[alert.kind]
    try:
        return headline, sentence(alert)
    except (KeyError, TypeError, ValueError):
        log.exception("no plain sentence for this %s alert: its message is used", alert.kind)
        return headline, alert.message
