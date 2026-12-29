"""T30.5: the words of the phone, a headline and one plain sentence per alert (D-268)."""

import logging
from datetime import UTC, date, datetime

import pytest

from credit_risk import alerts, phone
from credit_risk.alerts import Alert
from credit_risk.monitoring import alerting
from credit_risk.monitoring.outcomes import ALL

PERIOD = date(2018, 11, 1)
T = alerting.load()
MATURED = {
    "cohort": date(2015, 6, 1), "term": 36, "pd_version": "49", "lgd_version": "28",
    "segment": ALL, "auc": 0.639, "auc_high": 0.66, "calibration_error": 0.038,
    "calibration_low": 0.031, "lgd_level": -0.182,
}  # fmt: skip
EARLY = {
    "cohort": date(2017, 6, 1), "term": 60, "pd_version": "49",
    "ratio": 1.1, "ratio_low": 1.01, "ratio_high": 1.18,
}  # fmt: skip


def _raised() -> list[tuple[Alert, str]]:
    """Every kind that is delivered, made by the code that raises it (the flow and the API
    build three of them in place), with the sentence expected."""
    drift = {"subject": "el_rate", "psi": 0.312, "pd_version": "49", "lgd_version": "28"}
    drops = alerting.performance_alerts(PERIOD, [MATURED], T, lambda _: 0.702)
    seen = datetime(2018, 11, 3, 10, 5, tzinfo=UTC)
    shift = alerting.level_shift_alert("lgd", "29", -0.21, False, PERIOD, T)
    assert shift is not None
    many = {**EARLY, "ratio": 3.24, "ratio_low": 2.2}
    return [
        (alerting.drift_alerts(PERIOD, [drift], T)[0],
         "The predicted expected loss no longer looks like it did in training. "
         "Drift: 0.31. Limit: 0.25."),
        (alerting.early_warning_alerts(PERIOD, [EARLY], T)[0],
         "Loans from June 2017 (60 months) defaulted 10% more than expected in their first "
         "year. They have not matured yet."),
        (alerting.early_warning_alerts(PERIOD, [many], T)[0],
         "Loans from June 2017 (60 months) defaulted 3.2 times as often as expected in their "
         "first year. They have not matured yet."),
        (drops[0],
         "Loans from June 2015 (36 months) have matured: the model told the good ones from the "
         "bad ones worse than promised. Score: 0.64, against 0.70 when it was chosen."),
        (drops[1],
         "Loans from June 2015 (36 months) have matured: the predicted default rate was off by "
         "3.8 points. Limit: 1 point."),
        (drops[2],
         "Loans from June 2015 (36 months) have matured: the predicted loss after a default was "
         "off by 18.2 points. Limit: 15 points."),
        (shift,
         "Version 29 of the loss model had to be corrected by 21 points to match recent losses. "
         "Limit: 15 points. It was not accepted."),
        (alerts.verdict_alerts("pd", "50", True, (), "49", "50", PERIOD)[0],
         "Version 50 of the default model decides from now on, instead of version 49."),
        (alerts.verdict_alerts("buy_rule", "1", True, (), None, "1", PERIOD)[0],
         "Version 1 of the buying rule decides from now on."),
        (alerts.rolled_back("lgd", "28", "27"),
         "The loss model was sent back by hand from version 28 to version 27."),
        (alerts.no_threshold(PERIOD, "49", "28", "23"),
         "The models changed and this month has no minimum return for them yet. Buying waits "
         "until there is one."),
        (alerts.training_skipped("pd", "49", "no trial had a score", PERIOD),
         "No new default model could be chosen. Version 49 is the one that decides."),
        (alerts.task_killed(7, "monthly", "monitor", PERIOD, seen, seen),
         'The step "monitor" stopped without saying why: it ran out of memory, or its '
         "container was stopped."),
        (Alert("flow_failed", "flow monthly 2018-11 failed", period=PERIOD, task="load,monitor"),
         'The steps "load, monitor" stopped with an error, and what came after did not run.'),
        (Alert("flow_failed", "flow advance failed"),
         "The run stopped with an error, and what came after did not run."),
        (Alert("reload_failed", "the API did not take the reload notice"),
         "It was not told to look for new models. It also looks by itself, a bit later."),
        (Alert("model_load_failed", "could not load", details={"kept": "(49, 28, 23)"}),
         "The API could not load it and goes on with the one it had."),
        (Alert("model_load_failed", "could not load", details={"kept": None}),
         "The API could not load it and has no other, so it answers nothing yet."),
    ]  # fmt: skip


# T30.5
def test_every_alert_that_is_delivered_says_what_happened_in_plain_words(
    caplog: pytest.LogCaptureFixture,
) -> None:
    raised = _raised()
    delivered = {kind for kind, severity in alerts.KINDS.items() if severity != "info"}
    # A new kind needs its words, and its case in this test.
    assert set(phone.WORDS) == {alert.kind for alert, _ in raised} == delivered
    for alert, expected in raised:
        headline, sentence = phone.words(alert)
        assert sentence == expected
        assert headline is not None
        # What fits in the notification of a phone, and no name of a column or a metric.
        assert len(headline) <= 30
        assert len(sentence) <= 200
        assert not {"psi", "auc", "pd", "lgd", "el_rate", "cohort"} & set(
            f"{headline} {sentence}".lower().replace(".", " ").split()
        ), sentence
    assert phone.words(Alert("rejected", "pd version 50 rejected")) == (None, None)
    assert not caplog.records
    # An alert is never lost for its words: its message is used, and the log says so.
    broken = Alert("early_warning", "the message", details={"signal": "x"})
    with caplog.at_level(logging.ERROR):
        assert phone.words(broken) == ("Early warning", "the message")
    assert "no plain sentence" in caplog.text
