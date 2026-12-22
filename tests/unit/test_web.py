"""T70: guards over every file of the demo site (web/), without a browser (step 8.3).

The site is published as it is in the repository: what these tests read is what a visitor
can download. The tests that open the pages in a browser are in tests/web/.
"""

import hashlib
import json
import re
from pathlib import Path
from typing import Any

import yaml

from credit_risk.features import CATEGORICAL
from credit_risk.simulator.demo_file import FREE_TEXT

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "web"
DOCS = ROOT / "docs"
#: Every file the site may publish (D-251): a new one is added here on purpose, or not at all.
FILES = frozenset(
    {
        "index.html", "loans.html", "loan.html", "try.html", "how.html",
        "assets/site.css", "assets/favicon.svg",
        *(f"assets/js/{name}.js" for name in ("common", "home", "loans", "loan", "try", "how")),
        *(f"assets/fonts/OFL-{name}.txt" for name in ("caveat", "fraunces", "inter")),
        *(f"assets/fonts/caveat-latin-{weight}-normal.woff2" for weight in (500, 700)),
        *(f"assets/fonts/fraunces-latin-{weight}-normal.woff2" for weight in (600, 700)),
        *(f"assets/fonts/inter-latin-{weight}-normal.woff2" for weight in (400, 500, 600, 700)),
        "data/loans.json", "data/result.json", "data/site.json",
    }
)  # fmt: skip
#: The keys of the facts of the site that are not results.
SITE_KEYS = {"contact", "example", "live", "loans_file"}
#: The only words in the first person: the band the author signs on the first page (D-256).
#: Any change to them is a change to this list, on purpose.
AUTHOR = frozenset(
    {
        "I made the decisions. I orchestrated the AI agents that wrote the code. Nothing taken"
        " on trust.",
        "I designed this system and made every call, from what to measure to which test proves"
        " it, and wrote each one down with its reason. AI agents wrote the code under my rules:"
        " no test without my approval, no change without my review. Every error was written"
        " down with its cause and its fix. Rebuilt from scratch, the system gives the same"
        " numbers, to the last digit.",
        "I decide",
    }
)


def _published() -> set[str]:
    return {p.relative_to(WEB).as_posix() for p in WEB.rglob("*") if p.is_file()}


def _keys(node: Any) -> set[str]:
    """Every key of a JSON document, at any depth."""
    if isinstance(node, dict):
        return set(node) | set().union(*(_keys(v) for v in node.values()))
    if isinstance(node, list):
        return set().union(*(_keys(v) for v in node))
    return set()


def _site() -> dict[str, Any]:
    about: dict[str, Any] = json.loads((WEB / "data" / "site.json").read_text())
    return about


# T70.6
def test_the_site_publishes_only_its_closed_list_and_never_free_text() -> None:
    assert _published() == FILES
    demo = json.loads((WEB / "data" / "loans.json").read_text())
    for name in ("loans.json", "result.json", "site.json"):
        document = json.loads((WEB / "data" / name).read_text())
        assert not _keys(document) & FREE_TEXT, f"{name} holds a field of free text"
    assert set(_site()) == SITE_KEYS
    # Published, it is the precomputed site; only the API says it is live (D-260, T71.1).
    assert _site()["live"] is False
    # A loan says nothing in words of its own: the only words are codes of categorical features.
    for loan in demo["loans"]:
        for answer in (loan["at_the_time"], loan["champion"]):
            for reason in answer["reasons"]:
                assert not isinstance(reason["value"], str) or reason["feature"] in CATEGORICAL, (
                    reason
                )
        assert all(not isinstance(v, str) or k in CATEGORICAL for k, v in loan["loan"].items()), (
            loan["id"]
        )
    # No page or script asks for a field of free text either.
    for path in WEB.rglob("*.js"):
        code = path.read_text()
        assert not [
            name for name in FREE_TEXT if re.search(rf"\.{name}\b|\[[\"'`]{name}[\"'`]\]", code)
        ], path


def _words(path: Path) -> list[str]:
    """What a visitor reads from a file: the text of a page, or the strings of a script."""
    code = path.read_text()
    if path.suffix == ".html":
        return [re.sub(r"<[^>]+>", " ", code)]
    strings = [m.group(2) for m in re.finditer(r"([\"'`])((?:\\.|(?!\1).)*)\1", code)]
    return [re.sub(r"\$\{[^}]*\}", " ", text) for text in strings]


# T70.7
def test_the_words_of_the_site_follow_its_rules() -> None:
    texts = [
        (path.name, w)
        for path in [*WEB.glob("*.html"), *WEB.glob("assets/js/*.js")]
        for w in _words(path)
    ]
    assert texts
    for name, words in texts:
        assert not re.search(r"\b[DE]-\d{3}\b|\bT\d{1,2}\.\d{1,2}\b", words), (
            f"{name}: an id of the repository in {words!r}"
        )
        assert "\u2014" not in words, f"{name}: a long dash in {words!r}"
        if name == "home.js" and words in AUTHOR:
            continue
        # The system tells its story: nobody says "I" or "we"; only the call to contact says
        # "me", and the author speaks only in the band he signs (AUTHOR).
        assert not re.search(r"\bI\b|\bI'(m|ve|d|ll)\b", words), f"{name}: {words!r}"
        assert not re.search(r"\b(my|mine|we|our|ours)\b", words, flags=re.IGNORECASE), (
            f"{name}: {words!r}"
        )
        assert not re.search(r"\bme\b", words.replace("Contact me", "")), f"{name}: {words!r}"
    # Every sentence of the signed band is still on the first page, word for word.
    home = _words(WEB / "assets" / "js" / "home.js")
    assert set(home) >= AUTHOR
    for path in WEB.rglob("*"):
        if path.suffix in {".html", ".js", ".css", ".json"}:
            assert "\u2014" not in path.read_text(), path


# T70.11
def test_the_data_of_the_site_is_the_official_file() -> None:
    data = WEB / "data"
    record = _site()["loans_file"]
    assert hashlib.sha256((data / "loans.json").read_bytes()).hexdigest() == record["sha256"]
    # The hash and the run of the workflow that made the file are written in the decisions too.
    decisions = (DOCS / "decisions.md").read_text()
    assert record["sha256"] in decisions
    assert f"run {record['workflow_run']}" in decisions
    # The result shown is the one in the repository, and the demo file was made with it.
    assert (data / "result.json").read_bytes() == (
        ROOT / "reports" / "business_value" / "result.json"
    ).read_bytes()
    demo, result = (
        json.loads((data / "loans.json").read_text()),
        json.loads((data / "result.json").read_text()),
    )
    assert demo["result"] == {key: result[key] for key in ("headline", "verdict")} | {
        "investors": {name: result["investors"][name] for name in ("model", "grade")}
    }
    assert demo["window"] == result["window"]


#: The actions that publish the site, pinned by commit (D-253).
PAGES_ACTIONS = ("actions/checkout", "actions/configure-pages", "actions/upload-pages-artifact",
                 "actions/deploy-pages")  # fmt: skip


# T70.12
def test_the_site_is_published_only_from_main_after_its_browser_tests() -> None:
    workflow = yaml.safe_load((ROOT / ".github" / "workflows" / "site.yml").read_text())
    deploy = workflow["jobs"]["deploy"]
    # Only after the browser tests of the same run, only on main.
    assert deploy["needs"] == "browser"
    assert workflow["jobs"]["browser"]["steps"][-1]["run"] == "make test-web"
    assert deploy["if"] == "github.event_name != 'pull_request' && github.ref == 'refs/heads/main'"
    assert deploy["environment"]["name"] == "github-pages"
    # Only the actions of Pages, and what they publish is exactly web/.
    uses = [step["uses"].split("@")[0] for step in deploy["steps"] if "uses" in step]
    assert uses == list(PAGES_ACTIONS)
    upload = next(s for s in deploy["steps"] if s.get("uses", "").startswith(PAGES_ACTIONS[2]))
    assert upload["with"] == {"path": "web"}
    # Once published, the live site must serve the official data file.
    check = deploy["steps"][-1]
    assert check["env"]["PAGE_URL"] == "${{ steps.deployment.outputs.page_url }}"
    assert "jq -r .loans_file.sha256 web/data/site.json" in check["run"]
    assert '/data/loans.json" | sha256sum' in check["run"]
    assert check["run"].rstrip().endswith("exit 1")
    # The site is published whenever it changes on main.
    push = workflow[True]["push"]  # YAML reads the key "on" as true
    assert "web/**" in push["paths"]
    assert push["branches"] == ["main"]
