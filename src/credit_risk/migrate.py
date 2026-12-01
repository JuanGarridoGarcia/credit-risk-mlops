"""Schema migrations for a database that is not on this machine (D-048, step 7.2).

Locally, ``make migrate`` runs dbmate from its image. In AWS a one-off task of the train
image runs ``python -m credit_risk.migrate``: dbmate, copied into that image with the
migrations, applies ``db/migrations``, and then Grafana's read-only role gets its login
(D-155). The address of the database is built here, with the user and password escaped,
since the password RDS generates may hold characters with a meaning in a URL.
"""

import logging
import os
import shutil
import subprocess
from pathlib import Path
from typing import Final
from urllib.parse import quote

from credit_risk.monitoring import grafana
from credit_risk.settings import Settings

log = logging.getLogger(__name__)

#: Where the train image keeps the migrations (the Dockerfile copies them there).
MIGRATIONS: Final = Path("db/migrations")


def database_url(
    settings: Settings, dbname: str | None = None, *, host: str | None = None, sslmode: str
) -> str:
    """The address dbmate connects to. Holds the password: never log it.

    ``sslmode`` is ``disable`` for the Postgres of compose and ``require`` for RDS, which
    refuses connections without TLS.
    """
    user = quote(settings.postgres_user, safe="")
    password = quote(settings.postgres_password.get_secret_value(), safe="")
    return (
        f"postgres://{user}:{password}@{host or settings.postgres_host}:"
        f"{settings.postgres_port}/{quote(dbname or settings.postgres_db, safe='')}"
        f"?sslmode={sslmode}"
    )


def main() -> None:  # pragma: no cover - runs as a one-off task in AWS (T44.1)
    """``python -m credit_risk.migrate``: apply the migrations, then let Grafana log in."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    executable = shutil.which("dbmate")
    if executable is None:
        raise RuntimeError("dbmate is not installed (it is in the train image)")
    url = database_url(Settings(), sslmode=os.environ.get("POSTGRES_SSLMODE", "require"))
    # The address goes through the environment, so the password never shows in `ps`.
    subprocess.run(  # noqa: S603
        [executable, "--migrations-dir", str(MIGRATIONS), "--no-dump-schema", "up"],
        env={**os.environ, "DATABASE_URL": url},
        check=True,
    )
    grafana.main()


if __name__ == "__main__":  # pragma: no cover
    main()
