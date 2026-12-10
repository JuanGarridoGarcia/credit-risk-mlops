"""T65.5: the dashboard of the business value (D-314), read from its JSON."""

import json
import re
from pathlib import Path

from credit_risk.monitoring import grafana

BOARD = Path("grafana/dashboards/business.json")


# T65.5
def test_the_business_dashboard_reads_only_the_business_table_and_is_linked() -> None:
    board = json.loads(BOARD.read_text())
    assert board["uid"] == "credit-risk-business"
    found = [q for q in grafana.queries() if q.dashboard == board["uid"]]
    assert len(found) >= 5
    for query in found:
        tables = set(re.findall(r"\b(?:FROM|JOIN)\s+([a-z_]+\.[a-z_]+)", query.sql))
        assert tables == {"monitoring.business"}, query.panel
    # Only what the system knows at its date: returns only of matured cohorts (D-314).
    returns = [q for q in found if "annual_return" in q.sql and q.panel != "Cohorts"]
    assert returns
    assert all("matured" in q.sql for q in returns)
    for path in grafana.DASHBOARDS.glob("*.json"):
        links = {link["url"] for link in json.loads(path.read_text())["links"]}
        assert "/d/credit-risk-business" in links, path.name
