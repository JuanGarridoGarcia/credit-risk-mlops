"""T48.1: no table built from rows lets Polars guess the types of its columns (E-107).
Approved by Juan on 2026-12-12.

Built from rows (``orient="row"``), Polars takes the type of each column from the first
100 rows; when they are all null it settles on ``Null`` and the first real value fails.
Rows come from the database, where long runs of nulls are normal, so every such table
declares the type of each column: a dict, never a list of names. The rule is read from
the code itself, so it holds for code written later too.
"""

import ast
from pathlib import Path

import credit_risk

# The package as it is imported: src/ in the repository, the installed copy in the test
# image (which has no src/, E-200).
PACKAGE = Path(credit_risk.__file__).resolve().parent


def _declares_types(node: ast.expr, assigned: dict[str, ast.expr]) -> bool:
    """Whether ``node``, the ``schema`` given, maps each column to a type."""
    if isinstance(node, ast.Name) and node.id in assigned:
        node = assigned[node.id]
    if isinstance(node, ast.Dict):
        return True
    # dict.fromkeys(columns, pl.String) or dict(...)
    func = node.func if isinstance(node, ast.Call) else None
    return (isinstance(func, ast.Attribute) and func.attr == "fromkeys") or (
        isinstance(func, ast.Name) and func.id == "dict"
    )


def _enclosing(tree: ast.Module) -> dict[ast.AST, ast.AST]:
    """The function (or the module) each node of ``tree`` lives in."""
    scope_of: dict[ast.AST, ast.AST] = {}

    def visit(node: ast.AST, scope: ast.AST) -> None:
        for child in ast.iter_child_nodes(node):
            scope_of[child] = scope
            inner = child if isinstance(child, ast.FunctionDef | ast.AsyncFunctionDef) else scope
            visit(child, inner)

    visit(tree, tree)
    return scope_of


def violations(source: str, name: str = "<code>") -> tuple[int, list[str]]:
    """How many tables ``source`` builds from rows, and those that do not declare types."""
    tree = ast.parse(source)
    scope_of = _enclosing(tree)
    found, bad = 0, list[str]()
    for call in ast.walk(tree):
        if not (
            isinstance(call, ast.Call)
            and isinstance(call.func, ast.Attribute)
            and call.func.attr == "DataFrame"
        ):
            continue
        keywords = {k.arg: k.value for k in call.keywords}
        orient = keywords.get("orient")
        if not (isinstance(orient, ast.Constant) and orient.value == "row"):
            continue
        found += 1
        scope = scope_of[call]
        assigned = {
            target.id: node.value
            for node in ast.walk(scope)
            if isinstance(node, ast.Assign) and scope_of.get(node) is scope
            for target in node.targets
            if isinstance(target, ast.Name)
        }
        schema = keywords.get("schema")
        if schema is None or not _declares_types(schema, assigned):
            bad.append(f"{name}:{call.lineno}")
    return found, bad


# T48.1
def test_every_table_built_from_rows_declares_the_type_of_each_column() -> None:
    found, bad = 0, list[str]()
    for path in sorted(PACKAGE.rglob("*.py")):
        n, wrong = violations(path.read_text(), str(path.relative_to(PACKAGE)))
        found, bad = found + n, bad + wrong
    assert bad == [], f"built from rows without a type for each column: {bad}"
    # Not an empty rule: the business value (2) and the ingestion (1) build from rows.
    assert found >= 3


# T48.1
def test_the_rule_catches_a_table_whose_types_polars_would_guess() -> None:
    guessed = (
        "import polars as pl\n"
        "def f(rows):\n"
        "    names = ['id', 'amount']\n"
        "    a = pl.DataFrame(rows, schema=names, orient='row')\n"
        "    b = pl.DataFrame(rows, orient='row')\n"
        "    c = pl.DataFrame(rows, schema=['id'], orient='row')\n"
        "    return a, b, c\n"
    )
    declared = (
        "import polars as pl\n"
        "def f(rows, columns):\n"
        "    schema = {'id': pl.Int64, 'amount': pl.Float64}\n"
        "    a = pl.DataFrame(rows, schema=schema, orient='row')\n"
        "    b = pl.DataFrame(rows, schema=dict.fromkeys(columns, pl.String), orient='row')\n"
        "    c = pl.DataFrame(rows, schema={'id': pl.Int64}, orient='row')\n"
        "    return a, b, c\n"
    )
    assert violations(guessed) == (3, ["<code>:4", "<code>:5", "<code>:6"])
    assert violations(declared) == (3, [])
