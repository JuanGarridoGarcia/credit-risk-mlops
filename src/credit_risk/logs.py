"""The logs of every command line of the package (E-112).

Importing Prefect puts its own handler on the root logger, at level WARNING. After that,
``logging.basicConfig`` does nothing, so a command that imported Prefect, even through
another module, lost every line of level INFO. Each command line sets up its logs here,
and only here (T49.2), so none can lose them again.
"""

import logging
from typing import Final

#: The lines of a command: level, logger and message.
FORMAT: Final = "%(levelname)s %(name)s: %(message)s"


def setup(fmt: str = FORMAT) -> None:
    """Write every line of level INFO or above, of any logger, to standard error.

    ``force`` replaces any handler already on the root logger, the one of Prefect too.
    """
    logging.basicConfig(level=logging.INFO, format=fmt, force=True)
