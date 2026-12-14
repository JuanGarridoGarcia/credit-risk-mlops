"""Shared fixtures for the integration tests.

These tests need the services of docker compose and the built image. They never
skip when Docker is missing: a missing service is a failure, not a pass.
Run them with ``make test-integration``, which starts compose and loads ``.env``.
"""

import os
import re
import subprocess
from collections.abc import Iterator
from pathlib import Path

import psycopg
import pytest

from credit_risk import migrate
from credit_risk.settings import Settings

REPO_ROOT = Path(__file__).parents[2]

PgConnection = psycopg.Connection[tuple[object, ...]]


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings()


@pytest.fixture
def pg_connection(settings: Settings) -> Iterator[PgConnection]:
    """A new connection per test, closed afterwards even if the test fails.

    One connection per test (never shared) so that the destructive test, which
    recreates the Postgres container, cannot break the connection of another test.
    """
    with psycopg.connect(settings.postgres_conninfo(), autocommit=True) as conn:
        yield conn


#: The two images of D-078, by target, as ``make build`` tags them.
IMAGES = {
    "serve": os.environ.get("SERVE_IMAGE", "credit-risk:serve"),
    "train": os.environ.get("TRAIN_IMAGE", "credit-risk:train"),
}
#: Grafana with its provisioning (D-195): published with the two, but not an application image.
GRAFANA_IMAGE = os.environ.get("GRAFANA_IMAGE", "credit-risk:grafana")
#: Every image the publish job pushes (ci.tags.IMAGES).
PUBLISHED = {**IMAGES, "grafana": GRAFANA_IMAGE}


@pytest.fixture(scope="session", params=sorted(IMAGES))
def image(request: pytest.FixtureRequest) -> str:
    """Each application image in turn (both built by ``make build``)."""
    return IMAGES[request.param]


def ready(service: str) -> list[str]:
    """The deployments a compose service wrote in its ready file once they all existed on
    the Prefect server: what its health check reads (D-222, T16.12)."""
    from credit_risk.flows import READY

    return compose("exec", "-T", service, "cat", str(READY)).stdout.split()


def compose(*args: str) -> subprocess.CompletedProcess[str]:
    """Run ``docker compose`` from the repository root and fail loudly on error."""
    return subprocess.run(
        ["docker", "compose", *args],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
    )


def docker(*args: str) -> str:
    """Run a ``docker`` command and return its standard output."""
    return subprocess.run(
        ["docker", *args], check=True, capture_output=True, text=True
    ).stdout.strip()


# ---------------------------------------------------------------- step 2.1: ingestion


def dbmate_image() -> str:
    """dbmate, read from its FROM line of the Dockerfile, where Dependabot updates it (D-209).

    Read when dbmate runs, not at import: unit tests of the test image import this module
    (through ``tests.smoke``), and the Dockerfile is not in that image."""
    line = re.search(
        r"^FROM (amacneil/dbmate:\S+@sha256:[0-9a-f]{64}) AS dbmate$",
        (REPO_ROOT / "Dockerfile").read_text(),
        re.MULTILINE,
    )
    assert line, "no 'FROM amacneil/dbmate:...@sha256:... AS dbmate' line in the Dockerfile"
    return line.group(1)


#: Number of schema migrations in the repository.
MIGRATIONS = len(list((REPO_ROOT / "db" / "migrations").glob("*.sql")))


def database_url(settings: Settings, dbname: str) -> str:
    """URL for dbmate, pointing at a given database of the compose Postgres; built as the
    migration task of AWS builds it (``credit_risk.migrate``)."""
    return migrate.database_url(settings, dbname, host="127.0.0.1", sslmode="disable")


def dbmate(url: str, *args: str) -> subprocess.CompletedProcess[str]:
    """Run dbmate from its pinned image against ``url`` (passed as an environment variable)."""
    return subprocess.run(
        [
            "docker", "run", "--rm", "--network", "host", "-e", "DATABASE_URL",
            "-v", f"{REPO_ROOT / 'db'}:/db:ro", dbmate_image(),
            "--migrations-dir", "/db/migrations", "--no-dump-schema", *args,
        ],
        env={**os.environ, "DATABASE_URL": url},
        check=True,
        capture_output=True,
        text=True,
    )  # fmt: skip


@pytest.fixture
def empty_database(settings: Settings) -> Iterator[str]:
    """A brand-new database, dropped afterwards; yields its name."""
    name = f"test_{os.urandom(4).hex()}"
    with psycopg.connect(settings.postgres_conninfo(), autocommit=True) as admin:
        admin.execute(f'CREATE DATABASE "{name}"')
    try:
        yield name
    finally:
        with psycopg.connect(settings.postgres_conninfo(), autocommit=True) as admin:
            admin.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')


@pytest.fixture(scope="session")
def migrated_database(settings: Settings) -> Iterator[str]:
    """One database with every migration applied, shared by the ingestion tests."""
    name = f"test_ingest_{os.urandom(4).hex()}"
    with psycopg.connect(settings.postgres_conninfo(), autocommit=True) as admin:
        admin.execute(f'CREATE DATABASE "{name}"')
    try:
        dbmate(database_url(settings, name), "up")
        yield name
    finally:
        with psycopg.connect(settings.postgres_conninfo(), autocommit=True) as admin:
            admin.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')


@pytest.fixture
def db(settings: Settings, migrated_database: str) -> Iterator[PgConnection]:
    """An autocommit connection to the migrated database, emptied before each test."""
    conninfo = settings.postgres_conninfo().replace(
        f"dbname={settings.postgres_db}", f"dbname={migrated_database}"
    )
    with psycopg.connect(conninfo, autocommit=True) as conn:
        conn.execute(
            "TRUNCATE raw.listings, raw.outcomes, clean.listings, clean.outcomes, "
            "ops.validation_warnings, ops.column_profile, ops.training_set_loads, "
            "ops.training_sets, ops.ingest_log RESTART IDENTITY"
        )
        yield conn
