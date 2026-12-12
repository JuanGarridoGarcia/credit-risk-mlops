"""T49: every command line writes its lines of level INFO, Prefect or not (E-112).
Approved by Juan on 2026-12-12.

Importing Prefect puts its own handler on the root logger, at level WARNING, and after
that ``logging.basicConfig`` does nothing: the build of the photo lost every line the
watch of ``aws-golden`` reads. T49.1 runs Python in a process of its own, as a command
does, because pytest puts its own handlers on the root logger. T49.2 keeps the rule for
the whole package, code written later included.
"""

import ast
import subprocess
import sys
from pathlib import Path

import pytest

import credit_risk

# The package as it is imported: src/ in the repository, the installed copy in the test
# image (which has no src/, E-200).
PACKAGE = Path(credit_risk.__file__).resolve().parent

LINE = "build: month 2014-01 done in 1 s"
SAY = f"logging.getLogger('credit_risk.simulator.build').info({LINE!r})"
#: The two modules that bring Prefect in when they are imported.
PREFECT = "import credit_risk.flows, credit_risk.simulator.clock"


def _stderr(code: str) -> str:
    done = subprocess.run(
        [sys.executable, "-c", f"import logging\nfrom credit_risk import logs\n{code}"],
        capture_output=True, text=True, timeout=120, check=True,
    )  # fmt: skip
    return done.stderr


# T49.1
@pytest.mark.parametrize(
    "code",
    [f"{PREFECT}\nlogs.setup()\n{SAY}", f"logs.setup()\n{PREFECT}\n{SAY}"],
    ids=["prefect-imported-before", "prefect-imported-after"],
)
def test_a_line_of_level_info_is_written_with_prefect_imported(code: str) -> None:
    assert f"INFO credit_risk.simulator.build: {LINE}" in _stderr(code)


def test_without_the_shared_setup_prefect_silences_the_line() -> None:
    """Why ``logs.setup`` forces: the old setup of every command loses the line."""
    old = 'logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")'
    assert LINE not in _stderr(f"{PREFECT}\n{old}\n{SAY}")


def _calls(tree: ast.Module) -> list[str]:
    """``module.function`` of each call in ``tree`` on an attribute of a name."""
    return [
        f"{node.func.value.id}.{node.func.attr}"
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
    ]


def _main(tree: ast.Module) -> ast.FunctionDef | None:
    found = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main"]
    return found[0] if found else None


#: The commands that only print, and log nothing; any other ``main`` sets up its logs.
PRINT_ONLY = {"__main__.py", "simulator/synthetic.py"}


def _check(name: str, tree: ast.Module) -> tuple[bool, list[str]]:
    """Whether the module ``name`` is a command line, and what it does wrong."""
    wrong = []
    if name != "logs.py" and "logging.basicConfig" in _calls(tree):
        wrong.append(f"{name}: calls logging.basicConfig, not logs.setup")
    main = _main(tree)
    if main is None or name in PRINT_ONLY:
        return False, wrong
    if "logs.setup" not in _calls(ast.Module(body=[main], type_ignores=[])):
        wrong.append(f"{name}: main does not call logs.setup")
    return True, wrong


# T49.2
def test_every_command_line_sets_up_its_logs_through_the_shared_setup() -> None:
    wrong, commands = [], []
    for path in sorted(PACKAGE.rglob("*.py")):
        name = path.relative_to(PACKAGE).as_posix()
        command, found = _check(name, ast.parse(path.read_text()))
        wrong += found
        if command:
            commands.append(name)
    assert wrong == [], "\n".join(wrong)
    # Not empty: the 17 commands of today that log, the build among them.
    assert len(commands) >= 17, commands
    assert "simulator/build.py" in commands


def test_the_rule_catches_a_command_set_up_the_old_way() -> None:
    old = (
        "import logging\n"
        "log = logging.getLogger(__name__)\n"
        "def main():\n"
        "    logging.basicConfig(level=logging.INFO)\n"
        '    log.info("x")\n'
    )
    assert _check("old.py", ast.parse(old)) == (
        True,
        [
            "old.py: calls logging.basicConfig, not logs.setup",
            "old.py: main does not call logs.setup",
        ],
    )
