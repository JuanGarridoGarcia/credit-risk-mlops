"""The demo site served as it will be published, and a real browser to open it (T70).

The folder ``web/`` is served as it is, by a plain static server, with its official data files:
the tests see what a visitor sees. Every page opened through ``visit`` records what went wrong
in the browser (errors of JavaScript, failed requests, requests that leave the site).
"""

import json
import math
import os
import threading
from collections.abc import Iterator
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import Browser, ConsoleMessage, Page, Request, Response, sync_playwright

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


@pytest.fixture
def visit(browser: Browser, site: str) -> Iterator[Visit]:
    """A fresh tab with "reduced motion" on, so that every part is drawn at once (T70.8)."""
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
