"""The commands of the README that the end to end tests run (D-176, T38.3 to T38.5)."""

import re
import shlex
import subprocess
import time
from pathlib import Path
from typing import Final

ROOT: Final = Path(__file__).parents[1]
README: Final = ROOT / "README.md"


def commands(readme: Path = README, marker: str = "e2e") -> list[str]:
    """The commands of the one block of the README marked ``marker``, one per line."""
    pattern = re.compile(
        rf"<!-- {marker}:start -->\s*```bash\n(.*?)```\s*<!-- {marker}:end -->", re.S
    )
    blocks = pattern.findall(readme.read_text())
    if len(blocks) != 1:
        raise ValueError(f"{readme.name}: {len(blocks)} blocks marked {marker}, expected one")
    return [line.strip() for line in blocks[0].splitlines() if line.strip()]


def run(marker: str, seconds: float) -> dict[str, str]:
    """Run the block ``marker`` in the repository, stop at the first command that fails, and
    return ``.env`` as the Makefile loads it."""
    for command in commands(marker=marker):
        started = time.perf_counter()
        done = subprocess.run(
            shlex.split(command), cwd=ROOT, capture_output=True, text=True,
            timeout=seconds, check=False,
        )  # fmt: skip
        print(f"{command}: exit {done.returncode} in {time.perf_counter() - started:.0f} s")
        assert done.returncode == 0, (
            f"{command} failed:\n{done.stdout[-4000:]}\n{done.stderr[-4000:]}"
        )
    values = {}
    for line in (ROOT / ".env").read_text().splitlines():
        if line.strip() and not line.lstrip().startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    return values
