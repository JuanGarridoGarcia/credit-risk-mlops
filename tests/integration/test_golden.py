"""T46.1 and T46.2: the photo of the system, saved and restored for real (D-200, D-201),
approved by Juan on 2026-12-01; T46.5: the tools that make it, in the train image.

The made-up world of the clock story lives 2012-01 and 2012-02 on the Postgres of compose,
with an MLflow server of its own that keeps its artefacts in S3 (moto's, served from this
process) and its files in a session folder of that S3, as in AWS.
``python -m credit_risk.simulator.golden`` runs inside the train image, as the one-off tasks
of AWS run it: it saves the photo, and restores it into a new session and into a Postgres
server of its own, brand new as an RDS of a new session is, where the system is not a
superuser. Then 2012-03 is lived on both, the original and
the restored one, and must come out the same.

The Prefect database is saved and restored the same way (the code knows no difference);
the flows of the tests use the Prefect server of compose, so it is checked in AWS (T47.2).
"""

import hashlib
import os
import re
import subprocess
import sys
import time
import uuid
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

import boto3
import httpx
import mlflow
import psycopg
import pytest
import yaml
from psycopg import sql
from pydantic import SecretStr

from credit_risk import flows
from credit_risk.monitoring import grafana
from credit_risk.settings import Settings
from credit_risk.simulator import clock, golden, replayer
from credit_risk.simulator.clock import World
from credit_risk.simulator.synthetic import write_source
from tests.api_support import ADMIN_KEY, PREDICT_KEY
from tests.s3_support import LocalS3, local_s3

from .api_process import api_process, free_port
from .conftest import IMAGES, REPO_ROOT, docker

pytestmark = pytest.mark.integration

TRIALS = 3
START = "2012-01"
UNTIL = date(2012, 6, 1)
SMALL_BATCH = 4
VERSION = "v1"
#: The Postgres of compose: the restored side gets a new server of the same image.
POSTGRES_IMAGE = yaml.safe_load((REPO_ROOT / "docker-compose.yml").read_text())["services"][
    "postgres"
]["image"]
#: What a month leaves, compared between the original and the restored system. Ids,
#: times and request ids differ by nature; everything decided must not.
MONTH_ROWS = {
    "predictions": (
        "SELECT loan_id, listed, pd_version, lgd_version, rule_version, covered, pd, lgd, "
        "ead, expected_loss, el_rate, expected_return, minimum, passes, base_value, "
        "contributions::text FROM serving.predictions WHERE listed = '2012-03-01' "
        "ORDER BY loan_id"
    ),
    "purchases": (
        "SELECT p.loan_id, p.amount, p.policy, p.order_id, r.pd_version, r.lgd_version "
        "FROM serving.purchases p JOIN serving.predictions r USING (prediction_id) "
        "WHERE r.listed = '2012-03-01' ORDER BY p.order_id"
    ),
    "drift": (
        "SELECT period, pd_version, lgd_version, subject, kind, rows, psi, ks, null_share, "
        "new_values FROM monitoring.drift WHERE period = '2012-03-01' "
        "ORDER BY subject, pd_version, lgd_version"
    ),
    "thresholds": (
        "SELECT month, investor, pd_version, lgd_version, rule_version, threshold, k, eligible "
        "FROM serving.thresholds WHERE month IN ('2012-03-01', '2012-04-01') "
        "ORDER BY month, investor, pd_version, lgd_version, rule_version"
    ),
    "business": (
        "SELECT cohort, investor, k, notes, invested, shortfall, matured, annual_return, "
        "pd_version, lgd_version, rule_version FROM monitoring.business "
        "WHERE cohort = '2012-03-01' ORDER BY investor"
    ),
    "clock": "SELECT month FROM sim.clock",
}


@dataclass
class Side:
    """One system: its Postgres server, its databases and its session in S3."""

    settings: Settings
    app: str
    mlflow_db: str
    session: str
    mirrors: Path

    @property
    def databases(self) -> list[str]:
        return [self.app, self.mlflow_db]

    def conninfo(self, name: str | None = None) -> str:
        return self.settings.postgres_conninfo().replace(
            f"dbname={self.settings.postgres_db}", f"dbname={name or self.app}"
        )

    def env(self) -> dict[str, str]:
        return {
            "POSTGRES_HOST": self.settings.postgres_host,
            "POSTGRES_PORT": str(self.settings.postgres_port),
            "POSTGRES_DB": self.app,
            "POSTGRES_USER": self.settings.postgres_user,
            "POSTGRES_PASSWORD": self.settings.postgres_password.get_secret_value(),
            "DATA_LOCATION": self.session,
            "MIRROR_DIR": str(self.mirrors),
        }


@dataclass
class Photo:
    original: Side
    restored: Side
    s3: LocalS3
    #: Each database of the original when it was saved, and as restored.
    tables_at_save: dict[str, dict[str, str]] = field(default_factory=dict)
    tables_restored: dict[str, dict[str, str]] = field(default_factory=dict)
    files_at_save: dict[str, str] = field(default_factory=dict)
    files_restored: dict[str, str] = field(default_factory=dict)
    saved: str = ""
    restored_out: str = ""
    month_a: dict[str, list[Any]] = field(default_factory=dict)
    month_b: dict[str, list[Any]] = field(default_factory=dict)


def _tables(conninfo: str) -> dict[str, str]:
    """Every table of the database, with the hash of all its rows in a fixed order."""
    with psycopg.connect(conninfo) as conn:
        names = conn.execute(
            "SELECT schemaname, tablename FROM pg_tables "
            "WHERE schemaname NOT IN ('pg_catalog', 'information_schema') ORDER BY 1, 2"
        ).fetchall()
        found = {}
        for schema, table in names:
            query = sql.SQL(
                "SELECT count(*), md5(coalesce(string_agg(t::text, '|' ORDER BY t::text), '')) "
                "FROM {} t"
            ).format(sql.Identifier(schema, table))
            count, digest = conn.execute(query).fetchone()  # type: ignore[misc]
            found[f"{schema}.{table}"] = f"{count}:{digest}"
    return found


def _files(s3: LocalS3, root: str) -> dict[str, str]:
    """Every file of a session, relative to it, with the hash of its content."""
    prefix = root.removeprefix(f"s3://{s3.bucket}/").rstrip("/") + "/"
    client = boto3.client("s3", endpoint_url=s3.endpoint, region_name="eu-north-1")
    found = {}
    for page in client.get_paginator("list_objects_v2").paginate(Bucket=s3.bucket, Prefix=prefix):
        for item in page.get("Contents", []):
            body = client.get_object(Bucket=s3.bucket, Key=item["Key"])["Body"].read()
            found[item["Key"].removeprefix(prefix)] = hashlib.sha256(body).hexdigest()
    return found


def _golden(side: Side, s3: LocalS3, *args: str) -> subprocess.CompletedProcess[str]:
    """``python -m credit_risk.simulator.golden`` in the train image, as a one-off task of AWS."""
    env = {
        **side.env(),
        "GOLDEN_DATABASES": ",".join(side.databases),
        "POSTGRES_SSLMODE": "disable",
        "DB_STORAGE_GB": "20",
        "AWS_ENDPOINT_URL_S3": s3.endpoint,
        "AWS_ACCESS_KEY_ID": "testing",
        "AWS_SECRET_ACCESS_KEY": "testing",
        "AWS_DEFAULT_REGION": "eu-north-1",
        "NO_PROXY": "127.0.0.1,localhost",
    }
    flags = [part for name in env for part in ("-e", name)]
    return subprocess.run(
        ["docker", "run", "--rm", "--network", "host", *flags, IMAGES["train"],
         "python", "-m", "credit_risk.simulator.golden", *args],
        env={**os.environ, **env},
        capture_output=True,
        text=True,
        check=False,
        timeout=600,
    )  # fmt: skip


#: The superuser of the new server, which only prepares it: the system never uses it.
OPERATOR = "operator"


@contextmanager
def _postgres_server(settings: Settings) -> Iterator[Settings]:
    """A brand-new Postgres server of the image of compose, as a new RDS is: the user of
    the system can create databases and roles and owns its database, but is not a
    superuser (RDS gives none), so the restore must work without one."""
    port = free_port()
    name = f"golden-{uuid.uuid4().hex[:8]}"
    password = settings.postgres_password.get_secret_value()
    docker(
        "run", "--detach", "--rm", "--name", name, "-p", f"127.0.0.1:{port}:5432",
        "-e", f"POSTGRES_USER={OPERATOR}", "-e", f"POSTGRES_PASSWORD={password}",
        "-e", "POSTGRES_DB=postgres", POSTGRES_IMAGE,
    )  # fmt: skip
    server = settings.model_copy(update={"postgres_host": "127.0.0.1", "postgres_port": port})
    operator = server.model_copy(update={"postgres_user": OPERATOR, "postgres_db": "postgres"})
    try:
        deadline = time.monotonic() + 60
        while True:
            try:
                with psycopg.connect(operator.postgres_conninfo(), connect_timeout=2):
                    break
            except psycopg.OperationalError:
                assert time.monotonic() < deadline, "the new Postgres server did not start"
                time.sleep(0.5)
        with psycopg.connect(operator.postgres_conninfo(), autocommit=True) as conn:
            user = sql.Identifier(settings.postgres_user)
            conn.execute(sql.SQL("CREATE ROLE {} LOGIN CREATEDB CREATEROLE PASSWORD {}").format(
                user, sql.Literal(password)))  # fmt: skip
            conn.execute(sql.SQL("CREATE DATABASE {} OWNER {}").format(
                sql.Identifier(settings.postgres_db), user))  # fmt: skip
        with psycopg.connect(server.postgres_conninfo()) as conn:
            row = conn.execute("SELECT rolsuper FROM pg_roles WHERE rolname = current_user")
            assert row.fetchone() == (False,), "the system must not be a superuser here"
        yield server
    finally:
        docker("rm", "--force", name)


@contextmanager
def _mlflow(side: Side, s3: LocalS3) -> Iterator[str]:
    """An MLflow server on the side's database, its artefacts in the side's session."""
    port = free_port()
    password = side.settings.postgres_password.get_secret_value()
    uri = (
        f"postgresql+psycopg://{side.settings.postgres_user}:{password}@"
        f"{side.settings.postgres_host}:{side.settings.postgres_port}/{side.mlflow_db}"
    )
    server = subprocess.Popen(
        [sys.executable, "-m", "mlflow", "server", "--host", "127.0.0.1", "--port", str(port),
         "--serve-artifacts", "--artifacts-destination", f"{side.session}/mlflow"],
        env={**os.environ, "MLFLOW_BACKEND_STORE_URI": uri, "MLFLOW_S3_ENDPOINT_URL": s3.endpoint},
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )  # fmt: skip
    url = f"http://127.0.0.1:{port}"
    try:
        deadline = time.monotonic() + 120
        with httpx.Client(base_url=url, trust_env=False, timeout=5) as http:
            while True:
                assert server.poll() is None, server.stderr.read() if server.stderr else ""
                assert time.monotonic() < deadline, "MLflow did not start"
                try:
                    if http.get("/health").status_code == 200:
                        break
                except httpx.TransportError:
                    pass
                time.sleep(0.5)
        yield url
    finally:
        server.terminate()
        server.wait(timeout=20)
        if server.stderr is not None:
            server.stderr.close()


@contextmanager
def _living(side: Side, s3: LocalS3, prefix: str) -> Iterator[None]:
    """The environment of one side: its database, files, MLflow and API."""
    with ExitStack() as stack:
        patch = stack.enter_context(pytest.MonkeyPatch.context())
        for name, value in side.env().items():
            patch.setenv(name, value)
        url = stack.enter_context(_mlflow(side, s3))
        patch.setenv("MLFLOW_TRACKING_URI", url)
        patch.setenv("MLFLOW_S3_ENDPOINT_URL", s3.endpoint)
        mlflow.set_tracking_uri(url)
        api = stack.enter_context(api_process(side.app, prefix, ready=False, **side.env(),
                                              MLFLOW_TRACKING_URI=url))  # fmt: skip
        patch.setenv("API_URL", api)
        patch.setenv("API_ADMIN_KEY", ADMIN_KEY)
        patch.setenv("API_PREDICT_KEY", PREDICT_KEY)
        patch.setenv("CREDIT_RISK_COMMIT", "e" * 40)
        patch.setattr(replayer, "BATCH", SMALL_BATCH)
        yield


def _advance(world: World, prefix: str) -> None:
    clock.advance(world, flows.Paths(), START, prefix, TRIALS)


def _rows(side: Side) -> dict[str, list[Any]]:
    with psycopg.connect(side.conninfo()) as conn:
        return {name: conn.execute(query).fetchall() for name, query in MONTH_ROWS.items()}


@pytest.fixture(scope="module")
def photo(settings: Settings, tmp_path_factory: pytest.TempPathFactory) -> Iterator[Photo]:
    """2012-01 and 02 lived and saved; 2012-03 lived on the original; the photo restored
    into a new server and session; 2012-03 lived on the restored system."""
    folder = tmp_path_factory.mktemp("golden")
    tag = uuid.uuid4().hex[:8]
    app, mlflow_db, prefix = f"golden_{tag}", f"golden_{tag}_mlflow", f"golden-{tag}-"
    source = folder / "source.csv.gz"
    world = World(source=str(source), source_sha256=write_source(source, until=UNTIL),
                  cache=str(folder / "cache"))  # fmt: skip
    with ExitStack() as stack:
        patch = stack.enter_context(pytest.MonkeyPatch.context())
        s3 = stack.enter_context(local_s3(patch, folder / "mirrors"))
        original = Side(settings, app, mlflow_db, s3.uri("sessions/gh-a"), folder / "mirror-a")
        with psycopg.connect(settings.postgres_conninfo(), autocommit=True) as admin:
            for name in original.databases:
                admin.execute(f'CREATE DATABASE "{name}"')
        stack.callback(_drop, settings, original.databases)
        _migrate(original)
        found = Photo(original=original, restored=original, s3=s3)
        with _living(original, s3, prefix):
            _advance(world, prefix)
            _advance(world, prefix)
            found.tables_at_save = {n: _tables(original.conninfo(n)) for n in original.databases}
            found.files_at_save = _files(s3, original.session)
            saved = _golden(original, s3, "save", "--version", VERSION)
            assert saved.returncode == 0, saved.stderr
            found.saved = saved.stdout
            _advance(world, prefix)
        found.month_a = _rows(original)

        server = stack.enter_context(_postgres_server(settings))
        restored = Side(server, app, mlflow_db, s3.uri("sessions/gh-b"), folder / "mirror-b")
        found.restored = restored
        out = _golden(restored, s3, "restore", "--version", VERSION)
        assert out.returncode == 0, out.stderr
        found.restored_out = out.stdout
        # What T46.1 compares is taken now, before the restored system lives a month.
        found.tables_restored = {n: _tables(restored.conninfo(n)) for n in restored.databases}
        found.files_restored = _files(s3, restored.session)
        # Then, as a session of AWS: the migrations (none left) and Grafana's new login.
        _migrate(restored)
        with psycopg.connect(restored.conninfo(), autocommit=True) as conn:
            grafana.set_login(conn, SecretStr(GRAFANA_PASSWORD))
        with _living(restored, s3, prefix):
            _advance(world, prefix)
        found.month_b = _rows(restored)
        yield found


GRAFANA_PASSWORD = "a-new-password-of-this-session"


def _migrate(side: Side) -> None:
    from credit_risk import migrate

    from .conftest import dbmate

    url = migrate.database_url(side.settings, side.app, host=side.settings.postgres_host,
                               sslmode="disable")  # fmt: skip
    dbmate(url, "up")


def _drop(settings: Settings, names: list[str]) -> None:
    with psycopg.connect(settings.postgres_conninfo(), autocommit=True) as admin:
        for name in names:
            admin.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')


# T46.1
def test_restoring_the_photo_gives_back_every_row_every_model_and_every_file(
    photo: Photo,
) -> None:
    original, at_save = photo.original, photo.tables_at_save
    app, models = at_save[original.app], at_save[original.mlflow_db]
    # Something was photographed: the clock, the champions, the files of two months.
    assert app["sim.clock"].startswith("1:")
    assert not app["serving.predictions"].startswith("0:")
    assert not models["public.registered_model_aliases"].startswith("0:")
    assert any(name.startswith("mlflow/") for name in photo.files_at_save)
    assert any(name.startswith("landing/") for name in photo.files_at_save)
    # Every table of both databases, row for row; every file, byte for byte.
    assert photo.tables_restored == at_save
    assert photo.files_restored == photo.files_at_save
    # The manifest says the month the clock had, and so does the restored clock.
    assert re.search(r'"month": "2012-02"', photo.saved)
    assert re.search(r'"month": "2012-02"', photo.restored_out)


# T46.3 (its part on Postgres)
def test_what_the_photo_asks_of_postgres_answers_on_a_real_server(
    photo: Photo, settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The SQL of ``Postgres``, run here so its coverage is seen; inside the train image,
    as a user that is not a superuser, T46.1 and T46.2 run it again with the dumps."""
    db = golden.Postgres(settings)
    name = f"golden_sql_{uuid.uuid4().hex[:8]}"
    try:
        assert db.is_empty(name)  # missing counts as empty
        db.create(name)
        db.create(name)  # already there: nothing happens
        assert db.is_empty(name)
        assert db.size([name]) > 0
        assert db.size([]) == 0
        with psycopg.connect(photo.original.conninfo(name), autocommit=True) as conn:
            conn.execute("CREATE TABLE something (x int)")
        assert not db.is_empty(name)
        # The reader of Grafana, twice: as the migration leaves it, and no error.
        db.prepare_roles()
        db.prepare_roles()
        with psycopg.connect(settings.postgres_conninfo()) as conn:
            row = conn.execute(
                "SELECT rolconfig FROM pg_roles WHERE rolname = %s", (grafana.READER,)
            ).fetchone()
        assert row is not None
        assert {"statement_timeout=30s", "default_transaction_read_only=on"} <= set(row[0])
        # The month of the clock of the system it photographs.
        for key, value in photo.original.env().items():
            monkeypatch.setenv(key, value)
        assert db.month() == "2012-03"
        # The password goes to the tools by the environment, never in their arguments.
        monkeypatch.delenv("POSTGRES_SSLMODE", raising=False)
        env = db._env(name)
        assert env["PGDATABASE"] == name
        assert env["PGPASSWORD"] == settings.postgres_password.get_secret_value()
        assert env["PGSSLMODE"] == "prefer"
        monkeypatch.setenv("POSTGRES_SSLMODE", "require")
        assert db._env(name)["PGSSLMODE"] == "require"
    finally:
        _drop(settings, [name])


# T46.2
def test_the_restored_system_lives_the_next_month_exactly_as_the_original(photo: Photo) -> None:
    assert photo.month_a["clock"] == [(date(2012, 3, 1),)]
    assert photo.month_a["predictions"], "the original scored nothing in 2012-03"
    # The month has its thresholds (D-312), and the original bought exactly what passed
    # the threshold of the month, in id order up to K (D-304): with about 15 made-up loans
    # a month K is 1, so a month may buy nothing when no loan reaches the best of the month
    # before.
    month = [r for r in photo.month_a["thresholds"] if r[0] == date(2012, 3, 1)]
    assert {r[1] for r in month} == {"model", "grade", "random"}, "no threshold for 2012-03"
    k = next(r[6] for r in month if r[1] == "model")
    passing = sorted(r[0] for r in photo.month_a["predictions"] if r[13])
    assert sorted(r[0] for r in photo.month_a["purchases"]) == passing[:k]
    assert {r[1] for r in photo.month_a["business"]} == {"model", "grade", "random"}
    assert photo.month_a["drift"], "the original measured no drift in 2012-03"
    assert photo.month_b == photo.month_a


def test_grafana_reads_the_restored_system_with_its_new_login_and_only_reads(
    photo: Photo,
) -> None:
    side = photo.restored
    reader = (
        f"host={side.settings.postgres_host} port={side.settings.postgres_port} "
        f"dbname={side.app} user={grafana.READER} password={GRAFANA_PASSWORD}"
    )
    with psycopg.connect(reader) as conn:
        assert conn.execute("SELECT count(*) FROM monitoring.drift").fetchone()[0] > 0  # type: ignore[index]
        assert conn.execute("SHOW statement_timeout").fetchone() == ("30s",)
        with pytest.raises(psycopg.errors.ReadOnlySqlTransaction):
            conn.execute("DELETE FROM ops.alerts")
    with psycopg.connect(reader) as conn, pytest.raises(psycopg.errors.InsufficientPrivilege):
        conn.execute("SELECT count(*) FROM clean.loans")


# T46.5
def test_the_train_image_carries_pg_dump_and_pg_restore_of_the_databases_major_version() -> None:
    image = IMAGES["train"]
    compose_major = re.match(r"postgres:(\d+)\.", POSTGRES_IMAGE)
    dockerfile = (REPO_ROOT / "Dockerfile").read_text()
    pinned = re.search(r"^FROM postgres:(\d+)\.\S+ AS postgres$", dockerfile, re.MULTILINE)
    rds = re.search(
        r'engine_version\s*=\s*"(\d+)"', (REPO_ROOT / "infra/system/database.tf").read_text()
    )
    assert compose_major
    assert pinned
    assert rds
    major = compose_major.group(1)
    assert pinned.group(1) == rds.group(1) == major
    for tool in ("pg_dump", "pg_restore"):
        answer = docker("run", "--rm", image, tool, "--version")
        assert re.search(rf"\(PostgreSQL\) {major}\.\d+", answer), answer
