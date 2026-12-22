"""T71.3 and T71.4: the site in a live session, served by the system itself (step 8.5, D-260).

"Try it yourself" asks the running system for every move. What it shows is what the real
models answer (T71.2, with the API, the models and the database); here, what happens when an
answer is late or never comes, and that every page of the live site works for anyone.
"""

import re
from typing import Any

import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import Page

from .conftest import PAGES, WIDTHS, LiveSystem, Visit, dollars, pct
from .test_site import _CUT

pytestmark = pytest.mark.web

FAILED = "The live system did not answer. The session may have ended."


def _wait(page: Page, state: str) -> None:
    page.wait_for_selector(f"[data-panel][data-state='{state}']")


def _numbers(page: Page) -> dict[str, str]:
    return dict(
        page.eval_on_selector_all(
            "[data-panel] [data-now]", "es => es.map(e => [e.dataset.now, e.textContent])"
        )
    )


def _shown(answer: dict[str, float]) -> dict[str, str]:
    return {
        "pd": pct(answer["pd"]),
        "lgd": pct(answer["lgd"], 0),
        "expected_loss": dollars(answer["expected_loss"]),
        "expected_return": pct(answer["expected_return"]),
    }


@pytest.fixture
def example(demo: dict[str, Any], about: dict[str, Any]) -> dict[str, Any]:
    loan: dict[str, Any] = next(x for x in demo["loans"] if x["id"] == about["example"])
    return loan


# T71.3
def test_the_last_move_wins_whatever_order_and_delay_the_answers_have(
    live_visit: Visit, live: LiveSystem, example: dict[str, Any]
) -> None:
    page = live_visit.open(f"try.html?id={example['id']}")
    _wait(page, "answered")
    assert _numbers(page) == _shown(example["at_the_time"])
    steps = {q["value"]: q for q in example["what_if"]["inq_last_6mths"]}
    slow, last = 1, 8
    assert _shown(steps[slow]) != _shown(steps[last])
    live.asked.clear()
    live.delays = {(("inq_last_6mths", slow),): 1.0}
    slider = page.locator("input[data-var='inq_last_6mths']")
    slider.fill(str(slow))
    # Moved on before the first answer comes: while it waits, the page says it is asking.
    for stop in range(slow + 1, last + 1):
        slider.fill(str(stop))
    assert page.get_attribute("[data-panel]", "data-state") == "asking"
    _wait(page, "answered")
    assert _numbers(page) == _shown(steps[last])
    # The late answer never comes back over the last one.
    page.wait_for_timeout(1_300)
    assert _numbers(page) == _shown(steps[last])
    # One question at a time: what was passed on the way is not asked.
    assert live.asked == [{"inq_last_6mths": slow}, {"inq_last_6mths": last}]
    assert live_visit.problems == []


# T71.3
def test_when_the_system_does_not_answer_no_old_number_stays_as_if_it_were_new(
    live_visit: Visit, live: LiveSystem, example: dict[str, Any]
) -> None:
    page = live_visit.open(f"try.html?id={example['id']}")
    _wait(page, "answered")
    assert not page.is_visible("[data-again]")
    steps = {q["value"]: q for q in example["what_if"]["inq_last_6mths"]}
    slider = page.locator("input[data-var='inq_last_6mths']")

    def says_so() -> None:
        _wait(page, "failed")
        assert page.inner_text("[data-panel] [role='status']") == FAILED
        assert set(_numbers(page).values()) == {"n/a"}
        assert not page.locator("[data-panel] [data-verdict]").count()
        assert page.inner_text("[data-panel] [data-note]") == ""
        assert set(page.locator("[data-panel] [data-was]").all_inner_texts()) == {""}

    # The API answers with an error.
    live.fails = True
    slider.fill("3")
    says_so()
    # It comes back: the same question again gets its answer.
    live.fails = False
    page.click("[data-again]")
    _wait(page, "answered")
    assert _numbers(page) == _shown(steps[3])
    assert not page.is_visible("[data-again]")
    # The session ends: nobody is at the address any more.
    page.route("**/demo/what-if", lambda route: route.abort())
    slider.fill("5")
    says_so()


# T71.4
@pytest.mark.parametrize("path", PAGES)
def test_every_page_of_the_live_site_opens_clean_is_accessible_and_fits(
    live_visit: Visit, path: str
) -> None:
    page = live_visit.open(path)
    page.wait_for_load_state("networkidle")
    # The visitor is already in the live session: nobody is told to ask for one.
    text = page.inner_text("body")
    assert "Ask for a live session" not in text
    assert "private session" not in text
    assert page.locator("[data-live-band]").count() == (path != "loans.html")
    for width in WIDTHS:
        page.set_viewport_size({"width": width, "height": 900})
        assert page.evaluate(_CUT) == [], width
        found = Axe().run(page).response["violations"]
        assert [v["id"] for v in found if v["impact"] in ("serious", "critical")] == [], width
    assert live_visit.problems == []


# T71.4
def test_the_live_simulator_is_accessible_when_it_moves_and_when_it_fails(
    live_visit: Visit, live: LiveSystem, demo: dict[str, Any]
) -> None:
    bought = next(x for x in demo["loans"] if x["decision"]["model_buys"])
    page = live_visit.open(f"try.html?id={bought['id']}")
    _wait(page, "answered")
    slider = page.locator("input[data-var='inq_last_6mths']")
    own = int(slider.input_value())
    assert own < 8
    slider.focus()
    page.keyboard.press("ArrowRight")
    assert int(slider.input_value()) == own + 1
    for fails, stop, state in ((False, 8, "answered"), (True, 6, "failed")):
        live.fails = fails
        slider.fill(str(stop))
        _wait(page, state)
        found = Axe().run(page).response["violations"]
        assert [v["id"] for v in found if v["impact"] in ("serious", "critical")] == [], state


# T71.4
@pytest.mark.parametrize("path", PAGES)
def test_the_public_site_shows_nothing_of_the_live_one(visit: Visit, path: str) -> None:
    asked: list[str] = []
    visit.page.on("request", lambda request: asked.append(request.url))
    page = visit.open(path)
    page.wait_for_load_state("networkidle")
    assert page.get_attribute("body", "data-live") == "false"
    assert not page.locator("[data-panel], [data-live-band]").count()
    assert "Ask for a live session" in page.inner_text("nav")
    assert not [url for url in asked if re.search(r"/demo/", url)]
