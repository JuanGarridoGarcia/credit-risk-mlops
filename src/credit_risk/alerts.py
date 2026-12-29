"""Alerts: every event a person should know about, recorded in ``ops.alerts`` (D-108).

Ten kinds: a flow that failed, a model promoted to champion, a challenger rejected, a
rollback; from F5 a champion the API could not load and a reload notice that did not
reach the API (D-111); from F6 the drift of a prediction, an early warning, a drop of
real performance and a large level correction of a new LGD (D-149, D-151), decided by
:mod:`credit_risk.monitoring.alerting`. They are only recorded here; Grafana reads the
table and sends the warnings and errors on to Telegram (D-147, D-148), with the plain words
of :mod:`credit_risk.phone` (D-268). A verdict on a
registered version, or a monitoring signal of a month, is recorded once, however many
times its month runs (unique indexes, D-101, D-145).
"""

import json
import logging
from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from typing import Any, Final

import psycopg

from credit_risk import phone
from credit_risk.settings import Settings

log = logging.getLogger(__name__)

KINDS: Final = {
    "flow_failed": "error",
    "promoted": "warning",
    "rejected": "info",
    "rolled_back": "warning",
    # Step 5.1 (D-111): the API could not load a new champion and kept the pair it had;
    # the flow's reload notice did not reach the API (its polling catches up).
    "model_load_failed": "error",
    "reload_failed": "warning",
    # D-158: the API started before any champion was registered, the normal state of a
    # fresh system until its first training: recorded, never delivered.
    "no_champion_yet": "info",
    # D-225 (E-121): a month has thresholds, but not for the pair the API serves: a
    # champion changed outside the monthly flow, and no loan of the month can pass.
    "no_threshold": "error",
    # D-226: a hyperparameter search had no trial with a score (NaN); the champion stays.
    "training_skipped": "error",
    # D-230 (E-126): a task whose process died (killed for memory, or stopped by ECS)
    # before it could write how it ended: its row stopped beating.
    "task_killed": "error",
    # Step 6.2 (D-149, D-151): what the monitoring of a month and a new LGD found.
    "prediction_drift": "warning",
    "early_warning": "warning",
    "performance_drop": "error",
    "lgd_level_shift": "warning",
}


@dataclass(frozen=True)
class Alert:
    """One event; ``severity`` follows from the kind."""

    kind: str
    message: str
    period: date | None = None
    flow: str | None = None
    task: str | None = None
    model: str | None = None
    version: str | None = None
    previous: str | None = None
    details: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.kind not in KINDS:
            raise ValueError(f"unknown alert kind {self.kind!r}; known: {sorted(KINDS)}")

    @property
    def severity(self) -> str:
        return KINDS[self.kind]


def record(alert: Alert, conn: psycopg.Connection[Any] | None = None) -> bool:
    """Write ``alert``; return False when the same verdict was already recorded."""
    headline, sentence = phone.words(alert)
    values = {
        **asdict(alert),
        "severity": alert.severity,
        "details": json.dumps(alert.details),
        "headline": headline,
        "sentence": sentence,
    }
    query = """
        INSERT INTO ops.alerts
            (kind, severity, period, flow, task, model, version, previous, message, details,
             headline, sentence)
        VALUES (%(kind)s, %(severity)s, %(period)s, %(flow)s, %(task)s, %(model)s,
                %(version)s, %(previous)s, %(message)s, %(details)s,
                %(headline)s, %(sentence)s)
        ON CONFLICT DO NOTHING
    """
    own = conn is None
    connection = conn or psycopg.connect(Settings().postgres_conninfo(), autocommit=True)
    try:
        written = connection.execute(query, values).rowcount == 1
    finally:
        if own:
            connection.close()
    level = logging.ERROR if alert.severity == "error" else logging.WARNING
    if written:
        log.log(level, "alert %s: %s", alert.kind, alert.message)
    return written


def verdict_alerts(
    name: str,
    challenger: str,
    passed: bool,
    reasons: tuple[str, ...],
    before: str | None,
    after: str | None,
    period: date | None,
) -> list[Alert]:
    """The alerts of one promotion: the challenger rejected and/or a new champion.

    ``before`` and ``after`` are the champion before and after the training. With no
    champion yet, a rejected challenger still leaves a champion: the baseline (D-090).
    """
    found = []
    if not passed:
        found.append(
            Alert(
                "rejected",
                f"{name} version {challenger} rejected: {', '.join(reasons) or 'no reason'}",
                period=period,
                model=name,
                version=challenger,
                previous=before,
                details={"reasons": list(reasons)},
            )
        )
    if after is not None and after != before:
        found.append(
            Alert(
                "promoted",
                f"{name} champion {before or 'none'} -> {after}",
                period=period,
                model=name,
                version=after,
                previous=before,
            )
        )
    return found


def no_threshold(month: date, pd_version: str, lgd_version: str, rule_version: str) -> Alert:
    """The alert of a month with thresholds, none of them for the pair in use (D-225)."""
    pair = f"pd {pd_version}, lgd {lgd_version}, buy rule {rule_version}"
    return Alert(
        "no_threshold",
        f"no threshold of {month:%Y-%m} for {pair}: a champion changed outside the monthly "
        "flow, so no loan of that month can be bought until its thresholds are written",
        period=month,
        model="api",
        version=f"{pd_version}/{lgd_version}/{rule_version}",
        details={"pd": pd_version, "lgd": lgd_version, "buy_rule": rule_version},
    )


def training_skipped(name: str, champion: str, reason: str, period: date) -> Alert:
    """The alert of a training that could not choose its model (D-226): ``champion`` is the
    champion kept, or the baseline made champion when there was none."""
    return Alert(
        "training_skipped",
        f"{name}: no model could be chosen for {period:%Y-%m}, champion v{champion}: {reason}",
        period=period,
        model=name,
        version=champion,
        details={"reason": reason},
    )


def task_killed(
    task_run_id: int, flow: str, task: str, period: date, started: datetime, seen: datetime
) -> Alert:
    """The alert of a task that died without ending (D-230): its row of ``ops.task_runs``
    stopped beating at ``seen``. Once per row (its id is the version)."""
    return Alert(
        "task_killed",
        f"{flow}/{task} of {period:%Y-%m} died without ending: no sign of life since "
        f"{seen:%Y-%m-%d %H:%M} UTC (killed for memory, or its container stopped)",
        period=period,
        flow=flow,
        task=task,
        version=str(task_run_id),
        details={"started": started.isoformat(), "seen": seen.isoformat()},
    )


def rolled_back(name: str, current: str, previous: str) -> Alert:
    """The alert of a rollback (D-090): ``current`` was replaced by ``previous``."""
    return Alert(
        "rolled_back",
        f"{name} champion rolled back: {current} -> {previous}",
        model=name,
        version=previous,
        previous=current,
    )
