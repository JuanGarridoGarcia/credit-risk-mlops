"""T38.4: the block of the README that the end to end test runs (D-176), approved by Juan
on 2026-11-29."""

from pathlib import Path

import pytest

from tests.readme_support import commands

EXPECTED = [
    "make install",
    "make synthetic",
    "make build",
    "make up",
    "make replay TO=2012-04",
]


# T38.4
def test_the_readme_block_holds_exactly_the_commands_of_the_end_to_end_test() -> None:
    assert commands() == EXPECTED


def test_a_readme_without_one_marked_block_is_refused(tmp_path: Path) -> None:
    readme = tmp_path / "README.md"
    readme.write_text("# Nothing marked\n")
    with pytest.raises(ValueError, match="0 blocks"):
        commands(readme)
    block = "<!-- e2e:start -->\n```bash\nmake up\n```\n<!-- e2e:end -->\n"
    readme.write_text(block * 2)
    with pytest.raises(ValueError, match="2 blocks"):
        commands(readme)
