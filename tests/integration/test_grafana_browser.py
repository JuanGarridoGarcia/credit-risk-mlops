"""T32.8: the five dashboards opened in a real browser, as a person opens them (E-131).

Grafana's own API answers whatever time it is asked; only the page decides which time a
panel asks for. In AWS the panels of the API were empty because the page ignored their
own time in a dashboard of fixed time: a test that sends the time itself cannot see it.
"""

import json
import os
import time
import uuid
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from typing import Any

import psycopg
import pytest
from playwright.sync_api import Page, Response, sync_playwright
from pydantic import SecretStr

from credit_risk.api.store import RequestRow, Store
from credit_risk.monitoring import grafana
from credit_risk.settings import Settings

from .conftest import database_url, dbmate
from .test_grafana import _url

pytestmark = pytest.mark.integration

#: The fixed time of the dashboards of the simulated months (D-152), in milliseconds.
SIMULATED = (
    int(datetime(2013, 6, 1, tzinfo=UTC).timestamp() * 1000),
    int(datetime(2019, 1, 31, tzinfo=UTC).timestamp() * 1000),
)
SIMULATED_BOARDS = (
    "credit-risk-system",
    "credit-risk-data",
    "credit-risk-model",
    "credit-risk-business",
)
#: How far the end of a time of "now" may be from the clock of the test.
SLACK = timedelta(minutes=5)


@pytest.fixture(scope="module")
def request_now(settings: Settings) -> Iterator[uuid.UUID]:
    """A request recorded a moment ago in the database Grafana reads, as the API records it."""
    dbmate(database_url(settings, settings.postgres_db), "up")
    store = Store(settings.postgres_conninfo(), size=1)
    store.open()
    row = RequestRow(uuid.uuid4(), "/predict", "test", client="t32.8", latency_ms=12.5)
    with psycopg.connect(settings.postgres_conninfo(), autocommit=True) as admin:
        grafana.set_login(admin, SecretStr(os.environ["GRAFANA_DB_PASSWORD"]))
        try:
            assert store.record(row)
            yield row.request_id
        finally:
            admin.execute("DELETE FROM serving.requests WHERE request_id = %s", (row.request_id,))
            store.close()


@pytest.fixture(scope="module")
def page() -> Iterator[Page]:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.environ.get("CHROMIUM_EXECUTABLE") or None
        )
        # Grafana queries only the panels on screen: a page tall enough to show them all.
        page = browser.new_page(viewport={"width": 1600, "height": 6000})
        page.goto(f"{_url()}/login")
        page.fill("input[name=user]", "admin")
        page.fill("input[name=password]", os.environ["GRAFANA_ADMIN_PASSWORD"])
        page.click("button[type=submit]")
        page.wait_for_url(lambda url: "/login" not in url)
        yield page
        browser.close()


def _open(page: Page, uid: str) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    """Open a dashboard; return every query its page sent, with Grafana's answer."""
    found: list[Response] = []

    def keep(response: Response) -> None:
        if "/api/ds/query" in response.url:
            found.append(response)

    page.on("response", keep)
    page.goto(f"{_url()}/d/{uid}")
    page.wait_for_load_state("networkidle")
    time.sleep(1)  # the last panels may still be drawing their answer
    page.remove_listener("response", keep)
    return [(json.loads(r.request.post_data or "{}"), r.json()) for r in found if r.ok]


def _panels_with_queries(uid: str) -> int:
    return len({q.panel for q in grafana.queries() if q.dashboard == uid})


def _rows(answer: dict[str, Any]) -> int:
    return sum(
        len(frame["data"]["values"][0])
        for result in answer["results"].values()
        for frame in result.get("frames", [])
        if frame.get("data", {}).get("values")
    )


# T32.8
def test_the_browser_asks_each_dashboard_for_its_own_time(
    page: Page, request_now: uuid.UUID
) -> None:
    now = datetime.now(UTC)
    for uid in (*SIMULATED_BOARDS, "credit-risk-api"):
        sent = _open(page, uid)
        # Every panel asked: none is left out of the check.
        assert len(sent) >= _panels_with_queries(uid) > 0, uid
        for body, answer in sent:
            sql = " ".join(q.get("rawSql", "") for q in body["queries"])
            # The request of a moment ago is in every panel that reads the requests: in
            # AWS they showed "No data" (E-131).
            if "serving.requests" in sql:
                assert _rows(answer) >= 1, (uid, sql[:60])
            times = (int(body["from"]), int(body["to"]))
            if uid in SIMULATED_BOARDS:
                assert times == SIMULATED, uid
            else:
                start, end = (datetime.fromtimestamp(t / 1000, UTC) for t in times)
                assert abs(end - now) < SLACK
                assert abs(end - start - timedelta(days=7)) < SLACK
    assert page.get_by_text("No data").count() == 0  # the dashboard of the API, on screen
