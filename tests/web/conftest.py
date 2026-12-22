"""The demo site served as it will be published, and a real browser to open it (T70).

The folder ``web/`` is served as it is, by a plain static server, with its official data files:
the tests see what a visitor sees. Every page opened through ``visit`` records what went wrong
in the browser (errors of JavaScript, failed requests, requests that leave the site).
"""

import json
import math
import os
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Annotated, Any
from urllib.parse import urlsplit

import pytest
import uvicorn
from fastapi import Body, FastAPI, HTTPException
from playwright.sync_api import Browser, ConsoleMessage, Page, Request, Response, sync_playwright

from credit_risk.api.site import serve

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "web"
PAGES = ("index.html", "loans.html", "loan.html", "try.html", "how.html")
#: The two widths a page must fit: a phone and a laptop.
WIDTHS = (390, 1280)
#: How long a page may take to read its data and draw itself.
READY_MS = 20_000


class _Quiet(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        """The server answers without writing every request to the output of the tests."""


@pytest.fixture(scope="session")
def site() -> Iterator[str]:
    """The address of the site, served from web/ on a free port of this machine."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(_Quiet, directory=str(WEB)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/"
    finally:
        server.shutdown()
        server.server_close()


@pytest.fixture(scope="session")
def browser() -> Iterator[Browser]:
    """Chromium, as in T32.8 (CHROMIUM_EXECUTABLE points at a local copy when there is one)."""
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.environ.get("CHROMIUM_EXECUTABLE") or None
        )
        try:
            yield browser
        finally:
            browser.close()


@pytest.fixture(scope="session")
def demo() -> dict[str, Any]:
    """The data file of the demo, as the site serves it."""
    document: dict[str, Any] = json.loads((WEB / "data" / "loans.json").read_text())
    return document


@pytest.fixture(scope="session")
def result() -> dict[str, Any]:
    """The result of the single measurement, as the site serves it."""
    document: dict[str, Any] = json.loads((WEB / "data" / "result.json").read_text())
    return document


@pytest.fixture(scope="session")
def about() -> dict[str, Any]:
    """The facts of the site that are not results: contact, example loan, counts."""
    document: dict[str, Any] = json.loads((WEB / "data" / "site.json").read_text())
    return document


@dataclass
class Visit:
    """A page of the site in the browser, and what went wrong while it was open."""

    page: Page
    site: str
    problems: list[str] = field(default_factory=list)

    def open(self, path: str) -> Page:
        """Open a page of the site and wait until it has drawn itself from its data."""
        self.page.goto(self.site + path)
        self.page.wait_for_selector("body[data-ready='true']", timeout=READY_MS)
        return self.page


@contextmanager
def _visiting(browser: Browser, site: str) -> Iterator[Visit]:
    context = browser.new_context(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page = context.new_page()
    found = Visit(page, site)
    origin = urlsplit(site).netloc

    def request(req: Request) -> None:
        if urlsplit(req.url).netloc != origin and not req.url.startswith(("data:", "about:")):
            found.problems.append(f"request off the site: {req.url}")

    def console(message: ConsoleMessage) -> None:
        if message.type == "error":
            found.problems.append(f"console: {message.text}")

    def response(answer: Response) -> None:
        if answer.status >= 400:
            found.problems.append(f"{answer.status}: {answer.url}")

    page.on("console", console)
    page.on("pageerror", lambda error: found.problems.append(f"page error: {error}"))
    page.on("requestfailed", lambda req: found.problems.append(f"failed: {req.url}"))
    page.on("response", response)
    page.on("request", request)
    try:
        yield found
    finally:
        context.close()


@pytest.fixture
def visit(browser: Browser, site: str) -> Iterator[Visit]:
    """A fresh tab with "reduced motion" on, so that every part is drawn at once (T70.8)."""
    with _visiting(browser, site) as found:
        yield found


class LiveSystem:
    """The site as the API serves it in a live session, with the answers of the official file,
    which are the API's own bit for bit (T69.11); that the page shows what the real models
    answer is T71.2. Here the answers can be late or fail (T71.3)."""

    def __init__(self, demo: dict[str, Any]) -> None:
        self.loans = {x["id"]: x for x in demo["loans"]}
        self.url = ""
        #: Every question, in the order they came: the changes asked for.
        self.asked: list[dict[str, float]] = []
        #: How long each question waits for its answer, by its changes, in seconds.
        self.delays: dict[tuple[tuple[str, float], ...], float] = {}
        self.fails = False
        self.app = FastAPI()
        assert serve(self.app, WEB)
        self.app.post("/demo/what-if")(self.what_if)

    def reset(self) -> None:
        self.asked, self.delays, self.fails = [], {}, False

    def what_if(self, body: Annotated[dict[str, Any], Body()]) -> Any:
        changes: dict[str, float] = body["changes"]
        self.asked.append(changes)
        time.sleep(self.delays.get(tuple(sorted(changes.items())), 0))
        if self.fails:
            raise HTTPException(503, "database unavailable")
        loan = self.loans[body["loan_id"]]
        if not changes:
            return {"at_the_time": loan["at_the_time"]}
        ((name, value),) = changes.items()  # the file holds one change at a time
        (point,) = [q for q in loan["what_if"][name] if q["value"] == value]
        return {"at_the_time": point}


@pytest.fixture(scope="session")
def live_site(demo: dict[str, Any]) -> Iterator[LiveSystem]:
    system = LiveSystem(demo)
    config = uvicorn.Config(system.app, host="127.0.0.1", port=0, log_level="error")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 20
        while not server.started:
            assert time.monotonic() < deadline, "the live site did not start"
            time.sleep(0.05)
        port = server.servers[0].sockets[0].getsockname()[1]
        system.url = f"http://127.0.0.1:{port}/"
        yield system
    finally:
        server.should_exit = True
        thread.join(timeout=10)


@pytest.fixture
def live(live_site: LiveSystem) -> LiveSystem:
    live_site.reset()
    return live_site


@pytest.fixture
def live_visit(browser: Browser, live: LiveSystem) -> Iterator[Visit]:
    """As ``visit``, on the site the system serves live."""
    with _visiting(browser, live.url) as found:
        yield found


# The numbers as the pages write them (web/assets/js/common.js), to compare with what they show.


def _fixed(value: float, digits: int) -> str:
    """JavaScript's toFixed: the exact value of the number, halves away from zero."""
    return str(Decimal(value).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP))


def pct(value: float, digits: int = 1) -> str:
    """site.pct: 0.0482 -> "4.8%"."""
    return f"{_fixed(value * 100, digits)}%"


def rounded(value: float) -> int:
    """JavaScript's Math.round: halves go up."""
    whole = math.floor(value)
    return whole + 1 if value - whole >= 0.5 else whole


def dollars(value: float) -> str:
    """site.dollars: 883.2 -> "883 $", with commas between thousands."""
    return f"{rounded(value):,} $"


def count(value: float) -> str:
    """site.count: 28327 -> "28,327"."""
    return f"{rounded(value):,}"


MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def month(iso: str) -> str:
    """site.month: "2015-02-01" -> "Feb 2015"."""
    return f"{MONTHS[int(iso[5:7]) - 1]} {iso[:4]}"
