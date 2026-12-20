"""T32.9 and T32.10: the time and the threshold lines of every dashboard, read from its JSON.

Two errors only a person saw in a demo in AWS: panels of the API empty because Grafana
ignores the time of a panel in a dashboard of fixed time (E-131), and the lines of the
alert thresholds out of their axis (E-132).
"""

import json
import re
from collections.abc import Iterator
from typing import Any, Final

from credit_risk.monitoring import alerting, grafana

#: The fixed time of the dashboards of the simulated months (D-152).
SIMULATED: Final = {"from": "2013-06-01T00:00:00.000Z", "to": "2019-01-31T00:00:00.000Z"}
#: The tables whose rows carry the real time of the machine, not a simulated month (D-236).
REAL_TIME: Final = {"serving.requests"}
#: What each drawn threshold line stands for: the alert thresholds of the panel (D-156).
LINES: Final = {
    "PSI of the PD and the expected loss": lambda t: {t.psi["pd"], t.psi["el_rate"]},
    "PSI of the LGD": lambda t: {t.psi["lgd"]},
    "Observed / expected, 36 months": lambda t: {t.ratio_low},
    "Observed / expected, 60 months": lambda t: {t.ratio_low},
}


def _boards() -> Iterator[dict[str, Any]]:
    for path in sorted(grafana.DASHBOARDS.glob("*.json")):
        yield json.loads(path.read_text())


def _panels(panels: list[dict[str, Any]]) -> Iterator[dict[str, Any]]:
    for panel in panels:
        yield panel
        yield from _panels(panel.get("panels", []))


def _tables(board: dict[str, Any]) -> set[str]:
    return {
        table
        for query in grafana.queries()
        if query.dashboard == board["uid"]
        for table in re.findall(r"\b(?:FROM|JOIN)\s+([a-z_]+\.[a-z_]+)", query.sql)
    }


# T32.9
def test_every_dashboard_runs_on_one_time_and_no_panel_has_its_own() -> None:
    kinds = {}
    for board in _boards():
        for panel in _panels(board["panels"]):
            # Grafana ignores them in a dashboard of fixed time (E-131).
            assert not {"timeFrom", "timeShift"} & set(panel), (board["uid"], panel["title"])
        time, tables = board["time"], _tables(board)
        if time == SIMULATED:
            kinds[board["uid"]] = "simulated"
            assert not tables & REAL_TIME, board["uid"]
        else:
            kinds[board["uid"]] = "real"
            assert time == {"from": "now-7d", "to": "now"}, board["uid"]
            assert tables, board["uid"]
            assert tables <= REAL_TIME, board["uid"]
    assert kinds["credit-risk-api"] == "real"
    assert list(kinds.values()).count("simulated") == 4


# T32.10
def test_every_threshold_line_is_the_alert_threshold_and_inside_its_axis() -> None:
    thresholds = alerting.load()
    drawn = {}
    for board in _boards():
        for panel in _panels(board["panels"]):
            defaults = panel.get("fieldConfig", {}).get("defaults", {})
            custom = defaults.get("custom", {})
            if custom.get("thresholdsStyle", {}).get("mode", "off") == "off":
                continue
            title = panel["title"]
            values = {s["value"] for s in defaults["thresholds"]["steps"]} - {None}
            drawn[title] = values
            # The line is where the alert fires, not a number copied once (D-156).
            assert title in LINES, f"a drawn threshold no test ties to its alert: {title}"
            assert values == LINES[title](thresholds), title
            # Grafana fits the axis to the data: a soft range always shows the line (E-132).
            low, high = custom.get("axisSoftMin"), custom.get("axisSoftMax")
            assert low is not None, title
            assert high is not None, title
            assert all(low <= v <= high for v in values), title
    assert set(drawn) == set(LINES)
