"""B6: the test catalogue (docs/tests.md) and the test code say the same thing.

A test is marked in the code by a comment ``# <ID>`` just before its first function; the
functions that follow belong to it until the next marker. Each row of the catalogue names
its functions as ``file::function``, and every test function of ``tests/`` is in a row.
The tests of Terraform (``infra/<stack>/tests/*.tftest.hcl``, step 7.2) follow the same
rules, with their runs as functions: ``file::run``.
"""

import ast
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOGUE = ROOT / "docs" / "tests.md"
TEST_ID = r"B\d+|T\d+\.\d+"
MARKER = re.compile(rf"^# ({TEST_ID})\b", flags=re.MULTILINE)
ROW = re.compile(rf"^\| ({TEST_ID}) \|(.*)$", flags=re.MULTILINE)
REF = re.compile(r"`(tests/[\w/]+\.py|infra/[\w/]+\.tftest\.hcl)::(\w+)`")
RUN = re.compile(r'^run "(\w+)"', flags=re.MULTILINE)


def _test_files() -> list[Path]:
    """The files of tests: Python under tests/, Terraform under infra/."""
    return [
        *sorted((ROOT / "tests").rglob("test_*.py")),
        *sorted((ROOT / "infra").glob("*/tests/*.tftest.hcl")),
    ]


def _markers() -> dict[str, set[str]]:
    """Test ID -> files of tests/ where its marker is."""
    found: dict[str, set[str]] = defaultdict(set)
    for path in _test_files():
        for test_id in MARKER.findall(path.read_text()):
            found[test_id].add(path.relative_to(ROOT).as_posix())
    return found


def _rows(doc: str) -> dict[str, set[tuple[str, str]]]:
    """Test ID -> (file, function) named by its row of the catalogue."""
    rows: dict[str, set[tuple[str, str]]] = {}
    for test_id, rest in ROW.findall(doc):
        assert test_id not in rows, f"{test_id} has two rows in docs/tests.md"
        rows[test_id] = set(REF.findall(rest))
    return rows


def _functions(file: str) -> set[str]:
    """The test functions of a file of Python, or the runs of a file of Terraform tests."""
    if file.endswith(".tftest.hcl"):
        return {f"test_{name}" for name in RUN.findall((ROOT / file).read_text())}
    tree = ast.parse((ROOT / file).read_text())
    return {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}


def _name(file: str, function: str) -> str:
    """A run of Terraform is named in the catalogue as it is in its file."""
    return function if not file.endswith(".tftest.hcl") else function.removeprefix("test_")


# B6
def test_markers_and_catalogue_agree() -> None:
    doc = CATALOGUE.read_text()
    markers, rows = _markers(), _rows(doc)
    assert set(markers) == set(rows), "IDs in the code and in docs/tests.md differ"
    for test_id, refs in rows.items():
        assert refs, f"{test_id} names no function"
        assert markers[test_id] == {file for file, _ in refs}, f"{test_id}: marker in another file"
    for file, function in REF.findall(doc):
        assert (ROOT / file).is_file(), f"docs/tests.md names {file}, which does not exist"
        known = {_name(file, f) for f in _functions(file)}
        assert function in known, f"docs/tests.md names {file}::{function}"
    named = {f"{file}::{function}" for file, function in REF.findall(doc)}
    for path in _test_files():
        file = path.relative_to(ROOT).as_posix()
        for function in sorted(_functions(file)):
            if function.startswith("test_"):
                ref = f"{file}::{_name(file, function)}"
                assert ref in named, f"{ref} is not in docs/tests.md"
