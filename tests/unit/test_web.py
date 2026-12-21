"""T70: guards over every file of the demo site (web/), without a browser (step 8.3).

The site is published as it is in the repository: what these tests read is what a visitor
can download. The tests that open the pages in a browser are in tests/web/.
"""

import hashlib
import json
import re
from pathlib import Path
from typing import Any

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
SITE_KEYS = {"contact", "example", "counts", "loans_file"}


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
        # The system tells its story: nobody says "I" or "we"; only the call to contact says "me".
        assert not re.search(r"\bI\b|\bI'(m|ve|d|ll)\b", words), f"{name}: {words!r}"
        assert not re.search(r"\b(my|mine|we|our|ours)\b", words, flags=re.IGNORECASE), (
            f"{name}: {words!r}"
        )
        assert not re.search(r"\bme\b", words.replace("Contact me", "")), f"{name}: {words!r}"
    for path in WEB.rglob("*"):
        if path.suffix in {".html", ".js", ".css", ".json"}:
            assert "\u2014" not in path.read_text(), path
    # The counts on the first page are those of the documents.
    counts = _site()["counts"]
    total = re.search(
        r"^\| \*\*Total\*\* \| \| \*\*(\d+)\*\* \|",
        (DOCS / "tests.md").read_text(),
        flags=re.MULTILINE,
    )
    assert total
    assert counts["tests"] == int(total.group(1))
    assert counts["decisions"] == len(
        re.findall(r"^### D-\d+ ", (DOCS / "decisions.md").read_text(), flags=re.MULTILINE)
    )
    assert counts["errors"] == len(
        re.findall(r"^### E-\d+ ", (DOCS / "errors.md").read_text(), flags=re.MULTILINE)
    )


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
