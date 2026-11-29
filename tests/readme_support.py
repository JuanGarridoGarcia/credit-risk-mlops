"""The commands of the README that the end to end test runs (D-176, T38.3, T38.4)."""

import re
from pathlib import Path
from typing import Final

README: Final = Path(__file__).parents[1] / "README.md"
_BLOCK: Final = re.compile(r"<!-- e2e:start -->\s*```bash\n(.*?)```\s*<!-- e2e:end -->", re.S)


def commands(readme: Path = README) -> list[str]:
    """The commands of the one block of the README marked ``e2e``, one per line."""
    blocks = _BLOCK.findall(readme.read_text())
    if len(blocks) != 1:
        raise ValueError(f"{readme.name}: {len(blocks)} blocks marked e2e, expected one")
    return [line.strip() for line in blocks[0].splitlines() if line.strip()]
