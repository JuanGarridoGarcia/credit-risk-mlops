"""T40.2 and T40.3: the system's path through S3 gives what it gives through local folders
(D-194), approved by Juan on 2026-12-01.

The same made-up world is published and ingested twice, each time into a database of its
own: once with local folders, as today, and once with every location in S3 (moto's, see
``tests/s3_support.py``), the clock and the worker each with an empty disk of their own, as
two tasks of ECS are. Then the rows and the training sets are compared.
"""

import os
import uuid
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import boto3
import psycopg
import pytest

from credit_risk import flows
from credit_risk.flows import Paths
from credit_risk.settings import Settings
from credit_risk.simulator import clock
from credit_risk.simulator.clock import World
from credit_risk.simulator.synthetic import CUTOFF, write_source
from credit_risk.snapshot import build, read_features
from credit_risk.storage import MirroredStore, store_for
from tests.s3_support import LocalS3

from .conftest import database_url, dbmate

pytestmark = pytest.mark.integration

PERIOD = f"{CUTOFF:%Y-%m}"
COMMIT = "f" * 40
TABLES = ("raw.listings", "raw.outcomes", "clean.listings", "clean.outcomes")


@dataclass(frozen=True)
class Database:
    name: str
    conninfo: str


@pytest.fixture
def databases(settings: Settings) -> Iterator[tuple[Database, Database]]:
    """Two migrated databases, one per run; dropped afterwards."""
    names = [f"test_s3_{uuid.uuid4().hex[:8]}" for _ in range(2)]
    previous = os.environ.get("POSTGRES_DB")
    try:
        with psycopg.connect(settings.postgres_conninfo(), autocommit=True) as admin:
            for name in names:
                admin.execute(f'CREATE DATABASE "{name}"')
        for name in names:
            dbmate(database_url(settings, name), "up")
        first, second = (
            Database(
                n,
                settings.postgres_conninfo().replace(
                    f"dbname={settings.postgres_db}", f"dbname={n}"
                ),
            )
            for n in names
        )
        yield first, second
    finally:
        if previous is None:
            os.environ.pop("POSTGRES_DB", None)
        else:
            os.environ["POSTGRES_DB"] = previous
        with psycopg.connect(settings.postgres_conninfo(), autocommit=True) as admin:
            for name in names:
                admin.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')


def _rows(db: Database) -> dict[str, list[Any]]:
    """Every row of the raw and clean layers, without the number of its load."""
    with psycopg.connect(db.conninfo) as conn:
        return {
            table: [
                row[0]
                for row in conn.execute(
                    f"SELECT to_jsonb(t) - 'load_id' FROM {table} t"  # noqa: S608
                    " ORDER BY period, (to_jsonb(t) ->> 'id')"
                ).fetchall()
            ]
            for table in TABLES
        }


def _run(db: Database, world: World, paths: Paths) -> None:
    """The clock publishes the month (and its history), then the worker loads it."""
    os.environ["POSTGRES_DB"] = db.name
    clock.publish_task.fn(PERIOD, world, paths.landing, history=True)
    flows.load_task.fn(PERIOD, paths)


@pytest.fixture
def worlds(s3: LocalS3, tmp_path: Path) -> tuple[tuple[World, Paths], tuple[World, Paths]]:
    """The same made-up world twice: with local folders, and with everything in S3."""
    source = tmp_path / "source.csv.gz"
    sha = write_source(source)
    local = (
        World(source=str(source), source_sha256=sha, cache=str(tmp_path / "simulator")),
        Paths(
            landing=str(tmp_path / "landing"),
            reports=str(tmp_path / "validation"),
            training_sets=str(tmp_path / "training_sets"),
        ),
    )
    client = boto3.client("s3", endpoint_url=s3.endpoint, region_name="eu-north-1")
    client.upload_file(str(source), s3.bucket, "raw/source.csv.gz")
    remote = (
        World(
            source=s3.uri("raw/source.csv.gz"), source_sha256=sha, cache=s3.uri("system/simulator")
        ),
        Paths(
            landing=s3.uri("system/landing"),
            reports=s3.uri("system/validation"),
            training_sets=s3.uri("system/training_sets"),
        ),
    )
    return local, remote


def _disk(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, task: str) -> None:
    """An empty disk for the next task, as a new task of ECS has."""
    monkeypatch.setenv("MIRROR_DIR", str(tmp_path / f"disk-{task}"))


# T40.2
def test_a_month_published_to_s3_and_ingested_from_s3_loads_the_same_rows(
    s3: LocalS3,
    worlds: tuple[tuple[World, Paths], tuple[World, Paths]],
    databases: tuple[Database, Database],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    (local_world, local_paths), (remote_world, remote_paths) = worlds
    first, second = databases
    _run(first, local_world, local_paths)

    _disk(monkeypatch, tmp_path, "clock")
    os.environ["POSTGRES_DB"] = second.name
    clock.publish_task.fn(PERIOD, remote_world, remote_paths.landing, history=True)
    _disk(monkeypatch, tmp_path, "worker")
    flows.load_task.fn(PERIOD, remote_paths)

    expected = _rows(first)
    assert all(expected[table] for table in TABLES), "the local run loaded nothing"
    assert _rows(second) == expected
    # The provider's deliveries and the validation reports are in S3, as on the disk.
    keys = s3.objects()
    delivered = sorted(
        p.relative_to(tmp_path / "landing").as_posix()
        for p in (tmp_path / "landing").rglob("*.csv.gz")
    )
    assert [
        k.removeprefix("system/landing/") for k in keys if k.startswith("system/landing/")
    ] == delivered
    # Reports are named by the time they were written: compare their months and kinds.
    reports = sorted(
        (p.parent.name, p.suffix) for p in (tmp_path / "validation").rglob("*") if p.is_file()
    )
    assert reports
    sent = sorted(
        (Path(k).parent.name, Path(k).suffix) for k in keys if k.startswith("system/validation/")
    )
    assert sent == reports


# T40.3
def test_a_training_set_kept_in_s3_has_the_version_it_has_locally(
    s3: LocalS3,
    worlds: tuple[tuple[World, Paths], tuple[World, Paths]],
    databases: tuple[Database, Database],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    (local_world, local_paths), (_, remote_paths) = worlds
    first, second = databases
    for db in (first, second):  # the same rows in both
        _run(db, local_world, local_paths)

    with psycopg.connect(first.conninfo, autocommit=True) as conn:
        local_store = store_for(local_paths.training_sets)
        local = build(conn, CUTOFF, local_store, commit=COMMIT)
        expected = read_features(conn, local_store, local.version)
    with psycopg.connect(second.conninfo, autocommit=True) as conn:
        _disk(monkeypatch, tmp_path, "worker")
        remote_store = store_for(remote_paths.training_sets)
        assert isinstance(remote_store, MirroredStore)
        remote = build(conn, CUTOFF, remote_store, commit=COMMIT)

        assert remote.version == local.version
        assert (remote.features_sha256, remote.evaluation_sha256) == (
            local.features_sha256, local.evaluation_sha256,
        )  # fmt: skip
        assert remote.path == s3.uri(f"system/training_sets/{local.version}")
        assert f"system/training_sets/{local.version}/_complete" in s3.objects()

        # Another task, with an empty disk, reads the same rows back from S3.
        _disk(monkeypatch, tmp_path, "trainer")
        again = store_for(remote_paths.training_sets)
        assert again.has(local.version)
        assert read_features(conn, again, local.version).equals(expected)
