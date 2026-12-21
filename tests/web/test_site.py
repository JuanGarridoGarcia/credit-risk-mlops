"""T70: the demo site in a real browser, on its official data files (step 8.3).

The site is the public face of the system: every number on it must be the one the system
produced, every loan must say what happened to it, and every page must work for anyone, on
a phone too. The tests read the same files the pages read and compare, for every loan and
every step of every slider, what a visitor sees.
"""

import re
from typing import Any
from urllib.parse import parse_qs, urlsplit

import pytest
from axe_playwright_python.sync_playwright import Axe

from .conftest import PAGES, WEB, WIDTHS, Visit, count, dollars, month, pct

pytestmark = pytest.mark.web

LABELS = {
    "good_buy": ("Good buy", "Good buy: bought, and it was repaid"),
    "bad_buy": ("Bad buy", "Bad buy: bought, and it defaulted"),
    "good_skip": ("Good skip", "Good skip: skipped, and it defaulted"),
    "missed_opportunity": ("Missed", "Missed: skipped, and it was repaid"),
}
#: The ring of the loans where the system and the grade disagreed, as the browser computes it.
BLUE = "rgb(31, 95, 214)"
WHY = {
    "bought": "above its minimum return, with money left",
    "below_bar": "below its minimum return",
    "budget_spent": "above its minimum return, but the month's money was spent",
}


def _text(visit: Visit) -> str:
    return visit.page.inner_text("main")


# T70.1
@pytest.mark.parametrize("path", PAGES)
def test_every_page_opens_clean_and_asks_only_its_own_site(visit: Visit, path: str) -> None:
    page = visit.open(path)
    page.wait_for_load_state("networkidle")
    assert not page.locator("text=The data could not be loaded").count()
    assert visit.problems == []


# T70.2
def test_the_headline_numbers_are_read_from_the_result(
    visit: Visit, result: dict[str, Any], demo: dict[str, Any]
) -> None:
    model, grade, head = (
        result["investors"]["model"],
        result["investors"]["grade"],
        result["headline"],
    )
    first, last = demo["window"]
    visit.open("index.html")
    home = _text(visit)
    whole = "all" if head["months_won"] == head["months"] else f"{head['months_won']} of"
    for shown in (
        f"earned {pct(model['annual_return'], 2)} a year, against {pct(grade['annual_return'], 2)}",
        f"+{dollars(head['dollars'])} a year on {dollars(head['reference'])}, "
        f"and it won {whole} {head['months']} months",
        f"lead is {head['difference'] * 100:.2f} points, "
        f"with a 95% interval of {head['low'] * 100:.2f} to {head['high'] * 100:.2f}",
        f"{month(first)[:3]} to {month(last)}",
        f"all {count(demo['sample']['population'])} loans listed in those {head['months']} months",
    ):
        assert shown in home, shown
    visit.open("how.html")
    how = _text(visit)
    for shown in (
        f"{count(model['notes'])} notes were bought by the system, "
        f"{count(grade['notes'])} by the grade rule",
        f"{count(result['k'][first])} notes of {dollars(result['loans']['note'])} "
        f"in {month(first)}",
        pct(model["annual_return"], 2),
        pct(grade["annual_return"], 2),
    ):
        assert shown in how, shown
    # Guard: none of these numbers is written in the code of the site, in any form.
    numbers = {
        pct(model["annual_return"], 2)[:-1],
        pct(grade["annual_return"], 2)[:-1],
        f"{head['difference'] * 100:.2f}",
        f"{head['low'] * 100:.2f}",
        f"{head['high'] * 100:.2f}",
        str(round(head["dollars"])),
        *(
            f"{n:,}"
            for n in (
                model["notes"],
                grade["notes"],
                result["k"][first],
                demo["sample"]["population"],
            )
        ),
        *(
            str(n)
            for n in (
                model["notes"],
                grade["notes"],
                result["k"][first],
                demo["sample"]["population"],
            )
        ),
    }
    for path in [*WEB.glob("*.html"), *WEB.glob("assets/**/*.js"), *WEB.glob("assets/**/*.css")]:
        code = path.read_text()
        for number in numbers:
            assert not re.search(rf"(?<![\d.]){re.escape(number)}(?![\d])", code), (
                f"{number} is written in {path.name}"
            )


# T70.3
def test_the_map_and_the_cards_show_every_loan_as_the_file_says(
    visit: Visit, demo: dict[str, Any]
) -> None:
    loans = {str(x["id"]): x for x in demo["loans"]}
    page = visit.open("loans.html")
    dots = page.eval_on_selector_all(
        "svg a[data-loan]",
        "as => as.map(a => { const c = a.querySelector('circle');"
        " return [a.dataset.loan, a.dataset.label, c.getAttribute('fill'),"
        " Number(c.getAttribute('r')), a.getAttribute('href'),"
        " c.getBoundingClientRect().width > 0, a.hasAttribute('data-apart'),"
        " [...a.querySelectorAll('circle.ring')].map(r => [getComputedStyle(r).stroke,"
        " Number(r.getAttribute('r')) - Number(c.getAttribute('r')), r.getAttribute('fill')]),"
        " getComputedStyle(c).stroke] })",
    )
    assert sorted(d[0] for d in dots) == sorted(loans), "one dot per loan of the file"
    colours: dict[str, set[str]] = {}
    apart = {loan for loan, x in loans.items() if x["decision"]["versus_grade"] != "same"}
    assert apart, "the sample holds loans where the system and the grade disagreed"
    for loan, label, fill, radius, href, drawn, ringed, rings, stroke in dots:
        x = loans[loan]
        # A blue ring, outside the dot and apart from it by its white line, on exactly the
        # loans where the system and the grade disagreed.
        assert ringed == (loan in apart), loan
        assert rings == ([[BLUE, 2.75, "none"]] if loan in apart else []), (loan, rings)
        assert stroke == "rgb(255, 255, 255)", (loan, stroke)
        assert label == x["decision"]["label"]
        assert drawn
        assert href == f"loan.html?id={loan}"
        assert radius == (6.5 if x["decision"]["model_buys"] else 4.5), (
            "bigger dots were bought by the system"
        )
        colours.setdefault(label, set()).add(fill)
    assert all(len(c) == 1 for c in colours.values())
    assert len(set().union(*colours.values())) == len(LABELS)

    cards = page.eval_on_selector_all(
        "a.loan-card",
        "as => as.map(a => [a.dataset.loan, a.dataset.label,"
        " a.querySelector('.chip').textContent, a.getAttribute('href'),"
        " getComputedStyle(a).borderTopColor])",
    )
    assert sorted(c[0] for c in cards) == sorted(loans), "one card per loan of the file"
    for loan, label, chip, href, border in cards:
        assert (border == BLUE) == (loan in apart), (loan, border)
        assert label == loans[loan]["decision"]["label"]
        assert chip == LABELS[label][0]
        assert href == f"loan.html?id={loan}"
    page_text = _text(visit)
    assert "Disagreed\nthe system and the grade made different calls" in page_text
    assert f"{len(apart)} loans have a blue ring" in page_text
    # The filters: each label shows exactly its loans, 24 at a time; "Show more" reaches them all.
    # "Disagreed" cuts across the labels: exactly the loans with a ring, whatever their label.
    page.click("button[data-filter='apart']")
    while page.locator("text=Show more loans").is_visible():
        page.click("text=Show more loans")
    assert sorted(
        page.eval_on_selector_all(
            "a.loan-card", "as => as.filter(a => a.offsetParent !== null).map(a => a.dataset.loan)"
        )
    ) == sorted(apart)
    assert f"Showing {len(apart)} of {len(apart)} loans." in _text(visit)
    for key in ("all", *LABELS):
        page.click(f"button[data-filter='{key}']")
        while page.locator("text=Show more loans").is_visible():
            page.click("text=Show more loans")
        visible = page.eval_on_selector_all(
            "a.loan-card", "as => as.filter(a => a.offsetParent !== null).map(a => a.dataset.label)"
        )
        expected = (
            len(loans)
            if key == "all"
            else sum(x["decision"]["label"] == key for x in loans.values())
        )
        assert len(visible) == expected
        assert key == "all" or set(visible) == {key}
        assert f"Showing {expected} of {expected} loans." in _text(visit)
    # A card opens its loan.
    first = cards[0][0]
    page.click("button[data-filter='all']")
    page.click(f"a.loan-card[data-loan='{first}']")
    page.wait_for_selector("body[data-ready='true']")
    assert page.inner_text("h1") == f"Loan {first}"
    # The mix of the whole period, on the first page (Fig. 2), is the file's.
    visit.open("index.html")
    home = _text(visit)
    for key, share in demo["proportions"]["period"]["label"].items():
        assert f"{pct(share)}\n{LABELS[key][0].lower()}" in home, key
    assert visit.problems == []


def _right(bought: bool, paid: bool, real: str) -> str:
    if bought:
        return f"right: repaid, {real} a year" if paid else f"wrong: it defaulted, {real} a year"
    return f"missed: it paid {real} a year" if paid else "right: it defaulted"


def _versus(decision: dict[str, Any]) -> str:
    label = decision["label"]
    return {
        "model_better": "a point for the system, the grade missed it"
        if label == "good_buy"
        else "a point for the system, the grade bought a default",
        "grade_better": "a point for the grade, it stayed away"
        if label == "bad_buy"
        else "a point for the grade, it bought and was repaid",
        "same": "both made the same call",
    }[decision["versus_grade"]]


# T70.4
def test_the_page_of_every_loan_says_what_the_file_says(visit: Visit, demo: dict[str, Any]) -> None:
    for x in demo["loans"]:
        page = visit.open(f"loan.html?id={x['id']}")
        # The grade's box has the blue frame of "Disagreed" exactly when they disagreed.
        frame = page.eval_on_selector(".grade-chip", "e => getComputedStyle(e).borderTopColor")
        assert (frame == BLUE) == (x["decision"]["versus_grade"] != "same"), x["id"]
        shown = dict(
            page.eval_on_selector_all(
                "[data-field]", "es => es.map(e => [e.dataset.field, e.innerText.trim()])"
            )
        )
        a, d, model, grade, champion = (
            x["at_the_time"],
            x["decision"],
            x["rivals"]["model"],
            x["rivals"]["grade"],
            x["champion"],
        )
        paid = d["outcome"] == "paid"
        real = pct(d["annual_return"])
        expected = {
            "label": LABELS[d["label"]][1],
            "pd": pct(a["pd"]),
            "lgd": pct(a["lgd"], 0),
            "expected-loss": dollars(a["expected_loss"]),
            "expected-return": pct(a["expected_return"]),
            "outcome": "Repaid" if paid else "Defaulted",
            "real-return": real,
            "versus": _versus(d),
            "system-pd": pct(a["pd"]),
            "system-return": pct(a["expected_return"]),
            "system-bar": pct(model["bar"]),
            "system-why": f"Why: {WHY[model['reason']]}.",
            "grade-pd": pct(grade["pd"]),
            "grade-return": pct(grade["expected_return"]),
            "grade-bar": pct(grade["bar"]),
            "grade-why": f"Why: {WHY[grade['reason']]}.",
        }
        for key, value in expected.items():
            assert shown[key] == value, f"loan {x['id']}, {key}"
        for who, bought in (("system", d["model_buys"]), ("grade", d["grade_buys"])):
            words = shown[f"{who}-decision"].split("\n")
            assert words == ["Bought" if bought else "Skipped", _right(bought, paid, real)], (
                f"loan {x['id']}, {who}"
            )
        # The grade is always on show, as the rival to beat.
        assert x["loan"]["sub_grade"] in shown["grade"]
        assert "Lending Club grade" in shown["grade"]
        # Today's champion is a note; it warns when the loan was in its training data.
        seen = champion["seen_in_training"]["pd"] or champion["seen_in_training"]["lgd"]
        note = shown["champion"]
        assert pct(champion["pd"]) in note
        assert pct(champion["expected_return"]) in note
        assert ("not a fair judge" in note) == seen
        assert ("had not seen this loan" in note) == (not seen)
    assert visit.problems == []


# The state of every slider of the page, after moving one of them to each of its steps.
_SWEEP = """() => {
  const rows = [...document.querySelectorAll('[data-row]')];
  const own = rows.map(r => r.querySelector('input').value);
  const read = (r) => ({
    now: Object.fromEntries([...r.querySelectorAll('[data-now]')]
      .map(e => [e.dataset.now, e.textContent])),
    was: Object.fromEntries([...r.querySelectorAll('[data-was]')]
      .map(e => [e.dataset.was, e.textContent])),
    verdict: r.querySelector('[data-verdict]').dataset.verdict,
    against: r.querySelector('.against').textContent,
    note: r.querySelector('[data-note]').textContent,
    text: r.querySelector('input').getAttribute('aria-valuetext'),
  });
  const out = {};
  rows.forEach((r, n) => {
    const input = r.querySelector('input');
    out[r.dataset.row] = { own: Number(own[n]), steps: [] };
    for (let i = 0; i <= Number(input.max); i++) {
      input.value = i;
      input.dispatchEvent(new Event('input'));
      const others = rows.every((o, m) => o === r || o.querySelector('input').value === own[m]);
      out[r.dataset.row].steps.push({ ...read(r), others });
    }
    input.value = own[n];
    input.dispatchEvent(new Event('input'));
  });
  return out;
}"""

_END = {(True, False): "the system walks away", (False, True): "now the system buys"}


def _shown(key: str, step: dict[str, float]) -> str:
    return {
        "pd": pct(step["pd"]),
        "lgd": pct(step["lgd"], 0),
        "expected_loss": dollars(step["expected_loss"]),
        "expected_return": pct(step["expected_return"]),
    }[key]


# T70.5
def test_every_step_of_every_slider_shows_the_answer_of_the_system(
    visit: Visit, demo: dict[str, Any]
) -> None:
    answers = 0
    for x in demo["loans"]:
        page = visit.open(f"try.html?id={x['id']}")
        frame = page.eval_on_selector(".grade-chip", "e => getComputedStyle(e).borderTopColor")
        assert (frame == BLUE) == (x["decision"]["versus_grade"] != "same"), x["id"]
        sweep = page.evaluate(_SWEEP)
        bar = x["rivals"]["model"]["bar"]
        assert list(sweep) == [v["name"] for v in demo["variables"]]
        for name, row in sweep.items():
            steps = x["what_if"][name]
            assert len(row["steps"]) == len(steps)
            real = steps[row["own"]]
            assert real["value"] == x["inputs"][name], (
                f"loan {x['id']}: the slider starts on the real loan"
            )
            # The real loan as its page shows it, and its decision as the measurement made it.
            assert _shown("pd", real) == pct(x["at_the_time"]["pd"])
            assert _shown("expected_return", real) == pct(x["at_the_time"]["expected_return"])
            assert (real["expected_return"] >= bar) == (
                x["rivals"]["model"]["reason"] != "below_bar"
            )
            for i, (seen, step) in enumerate(zip(row["steps"], steps, strict=True)):
                where = f"loan {x['id']}, {name} step {i}"
                answers += 1
                assert seen["others"], f"{where}: one change at a time"
                for key in ("pd", "lgd", "expected_loss", "expected_return"):
                    now, was = _shown(key, step), _shown(key, real)
                    assert seen["now"][key] == now, where
                    assert seen["was"][key] == ("" if now == was else f"was {was}"), where
                clears, cleared = step["expected_return"] >= bar, real["expected_return"] >= bar
                assert seen["verdict"] == ("clears" if clears else "below"), where
                assert seen["against"] == f"against the month's minimum return of {pct(bar)}", where
                if i == row["own"]:
                    assert seen["note"] == "", where
                else:
                    assert f"default {pct(real['pd'])} to {pct(step['pd'])}, " in seen["note"], (
                        where
                    )
                    assert seen["note"].endswith(_END.get((cleared, clears), "same decision")), (
                        where
                    )
    assert answers == sum(len(steps) for x in demo["loans"] for steps in x["what_if"].values())
    assert visit.problems == []


# T70.8
@pytest.mark.parametrize("path", PAGES)
def test_every_page_is_accessible(visit: Visit, path: str) -> None:
    page = visit.open(path)
    found = Axe().run(page).response["violations"]
    grave = [
        f"{v['id']} ({v['impact']}): {[n['target'] for n in v['nodes']][:3]}"
        for v in found
        if v["impact"] in ("serious", "critical")
    ]
    assert grave == []


def test_every_kind_of_loan_is_accessible(visit: Visit, demo: dict[str, Any]) -> None:
    """Colours change with the decisions: one loan of each kind, and a slider moved."""
    kinds: dict[tuple[str, bool, bool], int] = {}
    for x in demo["loans"]:
        d = x["decision"]
        kinds.setdefault((d["versus_grade"], d["model_buys"], d["grade_buys"]), x["id"])
    for loan in kinds.values():
        for path in (f"loan.html?id={loan}", f"try.html?id={loan}"):
            page = visit.open(path)
            if path.startswith("try"):
                page.locator("input[data-var='inq_last_6mths']").fill("8")
            found = Axe().run(page).response["violations"]
            assert [v["id"] for v in found if v["impact"] in ("serious", "critical")] == [], path


def test_the_sliders_move_with_the_keyboard(
    visit: Visit, demo: dict[str, Any], about: dict[str, Any]
) -> None:
    x = next(x for x in demo["loans"] if x["id"] == about["example"])
    page = visit.open("try.html")
    for name, steps in x["what_if"].items():
        slider = page.locator(f"input[data-var='{name}']")
        own = int(slider.input_value())
        step = steps[own + 1] if own + 1 < len(steps) else steps[own - 1]
        slider.focus()
        page.keyboard.press("ArrowRight" if own + 1 < len(steps) else "ArrowLeft")
        assert int(slider.input_value()) == steps.index(step), f"{name}: one step"
        assert page.inner_text(f"[data-row='{name}'] [data-now='pd']") == pct(step["pd"]), name
        page.keyboard.press("ArrowLeft" if own + 1 < len(steps) else "ArrowRight")
        assert int(slider.input_value()) == own, f"{name}: back"


@pytest.mark.parametrize("path", PAGES)
def test_without_motion_nothing_moves_and_with_motion_everything_appears(
    visit: Visit, browser: Any, site: str, path: str
) -> None:
    page = visit.open(path)
    # Reduced motion: no animation or transition, and every part fully drawn from the start.
    still = page.evaluate(
        "() => [document.getAnimations().length,"
        " [...document.querySelectorAll('[data-reveal], [data-draw]')]"
        ".filter(e => getComputedStyle(e).opacity !== '1'"
        " || getComputedStyle(e).transform !== 'none').length]"
    )
    assert still == [0, 0]
    # With motion: scrolled to the end, every part has appeared.
    context = browser.new_context(
        viewport={"width": 1280, "height": 900}, reduced_motion="no-preference"
    )
    try:
        moving = context.new_page()
        moving.goto(site + path)
        moving.wait_for_selector("body[data-ready='true']")
        height = moving.evaluate("document.documentElement.scrollHeight")
        for _ in range(0, height + 900, 400):
            moving.mouse.wheel(0, 400)
            moving.wait_for_timeout(60)
        moving.wait_for_timeout(1500)
        hidden = moving.evaluate(
            "[...document.querySelectorAll('[data-reveal]')]"
            ".filter(e => getComputedStyle(e).opacity !== '1').length"
        )
        assert hidden == 0
    finally:
        context.close()


# Text cut by a box that hides what overflows it, or a page wider than the screen.
_CUT = """() => {
  const W = document.documentElement.clientWidth;
  const out = [];
  const HIDES = ['hidden', 'clip'];
  const wide = document.documentElement.scrollWidth;
  if (wide > W) out.push('page wider than the screen: ' + wide);
  for (const e of document.querySelectorAll('body *')) {
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (e.closest('svg') || !own) continue;
    const cut = () => out.push('cut: ' + e.textContent.trim().slice(0, 40));
    const r = e.getBoundingClientRect();
    if (!r.width) continue;
    for (let p = e.parentElement; p; p = p.parentElement) {
      const s = getComputedStyle(p);
      if (!HIDES.includes(s.overflowX) && !HIDES.includes(s.overflowY)) continue;
      const q = p.getBoundingClientRect();
      if (r.left < q.left - 1 || r.right > q.right + 1) cut();
      else if (r.top < q.top - 1 || r.bottom > q.bottom + 1) cut();
      break;
    }
    if (e.scrollWidth > e.clientWidth + 1 && HIDES.includes(getComputedStyle(e).overflowX)) cut();
  }
  return out;
}"""


# T70.9
@pytest.mark.parametrize("width", WIDTHS)
@pytest.mark.parametrize("path", PAGES)
def test_every_page_fits_a_phone_and_a_laptop(visit: Visit, path: str, width: int) -> None:
    visit.page.set_viewport_size({"width": width, "height": 900})
    page = visit.open(path)
    if path == "loans.html":
        while page.locator("text=Show more loans").is_visible():
            page.click("text=Show more loans")
    assert page.evaluate(_CUT) == []


# T70.10
def test_every_link_leads_somewhere_and_the_contact_is_one(
    visit: Visit, demo: dict[str, Any], about: dict[str, Any], site: str
) -> None:
    ids = {str(x["id"]) for x in demo["loans"]}
    checked: set[str] = set()
    for path in PAGES:
        page = visit.open(path)
        links = page.eval_on_selector_all(
            "a", "as => as.map(a => [a.getAttribute('href'), a.hasAttribute('data-contact')])"
        )
        assert links, path
        for href, contact in links:
            if href.startswith(("http://", "https://", "//", "mailto:")):
                assert href == about["contact"], f"{path}: a link off the site: {href}"
                assert contact, f"{path}: {href} is not marked as the contact"
                continue
            assert not contact, f"{path}: the contact must lead to the contact link"
            parts = urlsplit(href)
            if parts.fragment:
                target = parts.path or path
                if target == path:
                    assert page.locator(f"#{parts.fragment}").count() == 1, f"{path}: anchor {href}"
            assert (WEB / (parts.path or path)).is_file(), f"{path}: {href}"
            for loan in parse_qs(parts.query).get("id", []):
                assert loan in ids, f"{path}: {href} names a loan that is not in the demo"
            checked.add(href)
        assert page.locator("[data-contact]").count() >= 2, f"{path}: the call to ask for a session"
    # Every page a link leads to opens and draws itself.
    for href in sorted(checked):
        visit.open(href)
    assert visit.problems == []
    # The contact link is written in one place: the facts of the site.
    holders = [
        p.relative_to(WEB).as_posix()
        for p in WEB.rglob("*")
        if p.is_file() and about["contact"].encode() in p.read_bytes()
    ]
    assert holders == ["data/site.json"]


#: The visit, in order: the page, its name in the menu and where its band "Next" leads.
STEPS = (
    ("index.html", "Home", "how.html"),
    ("how.html", "How it works", "loans.html"),
    ("loans.html", "The loans", "try.html?id={example}"),
    ("try.html?id={example}", "Try it yourself", None),
)


# T70.13
def test_the_visitor_is_led_through_the_four_steps_in_order(
    visit: Visit, demo: dict[str, Any], about: dict[str, Any]
) -> None:
    example = about["example"]
    menu = [
        (f"{i}{name}", path.format(example=example)) for i, (path, name, _) in enumerate(STEPS, 1)
    ]
    for i, (path, _, after) in enumerate(STEPS, 1):
        page = visit.open(path.format(example=example))
        shown = page.eval_on_selector_all(
            "nav a[data-step]",
            "as => as.map(a => [a.textContent.replace(/\\s+/g, ''), a.getAttribute('href'),"
            " a.getAttribute('aria-current')])",
        )
        assert [(t, h) for t, h, _ in shown] == [(t.replace(" ", ""), h) for t, h in menu]
        assert [c for _, _, c in shown] == ["page" if j == i else None for j in range(1, 5)]
        nexts = page.eval_on_selector_all(
            "main a[data-next]", "as => as.map(a => [a.getAttribute('href'), a.dataset.next])"
        )
        if after is None:
            assert nexts == [], f"{path}: the last step leads nowhere"
            continue
        # The band "Next" is the last thing on the page, and leads to the next step.
        assert nexts == [[after.format(example=example), str(i + 1)]], path
        assert page.evaluate(
            "document.querySelector('main').lastElementChild.matches('[data-next]')"
        )
    # From the page of a loan, the next step is to try that same loan.
    for x in demo["loans"][:3]:
        page = visit.open(f"loan.html?id={x['id']}")
        assert page.eval_on_selector_all(
            "main a[data-next]", "as => as.map(a => a.getAttribute('href'))"
        ) == [f"try.html?id={x['id']}"]
        assert page.get_attribute("nav a[data-step='3']", "aria-current") == "page"
    # What a visitor reads: the first person only in the band of the author. A small line
    # above a title is there only to lead back.
    for path in (*(p.format(example=example) for p, _, _ in STEPS), f"loan.html?id={example}"):
        page = visit.open(path)
        crumbs = page.eval_on_selector_all(".crumb", "es => es.map(e => !!e.querySelector('a'))")
        assert all(crumbs), path
        assert bool(crumbs) == path.startswith(("loan.html", "try.html")), path
        outside = page.evaluate(
            "() => { const m = document.querySelector('main').cloneNode(true);"
            " m.querySelectorAll('[data-author]').forEach(e => e.remove()); return m.innerText }"
        )
        assert not re.search(r"\bI\b|\b(my|mine|we|our|ours)\b", outside), path
        assert not re.search(r"\bme\b", outside.replace("Contact me", "")), path
        signed = page.eval_on_selector_all("[data-author]", "es => es.map(e => e.innerText)")
        if path == "index.html":
            assert len(signed) == 1
            assert re.search(r"\bI\b", signed[0])
        else:
            assert signed == [], path
        # The old name of the minimum return is gone from what a visitor reads (D-259).
        assert not re.search(r"\bbars?\b", page.inner_text("body"), re.IGNORECASE), path
    # The author comes first: his band is the first section after the opening and its timeline,
    # before the loop of the system, and starts within the first screen of a laptop. The
    # byline of the opening carries his name and title (D-259).
    page = visit.open("index.html")
    place = page.evaluate(
        "[...document.querySelector('main').children].findIndex(e => e.matches('[data-author]'))"
    )
    assert place == 2
    byline = page.inner_text(".hero .byline .small")
    assert byline.startswith("Juan Garrido García, Data Scientist, PhD.")
    page.set_viewport_size({"width": 1280, "height": 800})
    page.evaluate("window.scrollTo(0, 0)")
    top = page.evaluate("document.querySelector('[data-author]').getBoundingClientRect().top")
    assert 0 < top < 800, top
    assert visit.problems == []
