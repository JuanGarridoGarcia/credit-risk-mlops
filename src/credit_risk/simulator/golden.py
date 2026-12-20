"""The golden state of the system in AWS (D-191, D-199 to D-204, D-214 to D-220): a photo
of the system after living 2014-01 to 2018-10, restored by every session that starts from it.

A photo is a version under ``golden/<version>/`` in the data bucket, ``v`` and the run of
GitHub that built it. While it is built, safety photos (checkpoints, D-216) of the same
form are kept under ``checkpoints/<version>/<month>/``, a folder the bucket empties by
itself after 7 days (D-217): a build that failed resumes from one of them (D-220). Each
holds:

- ``db/<database>.dump``: a ``pg_dump`` of each database of the system (the system's own,
  MLflow's and Prefect's), in the custom format, without owners (D-200);
- ``files/...``: the files of the session that made it, as they were (D-201);
- ``manifest.json``: what the photo holds, the hash of every dump and the size of every
  file. It is written last, so a version without it is incomplete and never restored.

``golden/current.json`` names the photo the demos restore. It moves only to a complete
photo that reached the last month, and only when the whole build ended well (D-203).

``save`` runs inside the task that builds the photo (``credit_risk.simulator.build``,
D-214), for each checkpoint and for the photo itself; ``restore`` runs as a one-off task
at the start of a session (D-204). Both run inside AWS next to the database, since nothing
else can reach it; the files never leave S3 (the copies are made by S3 itself). The
credentials come from the role of the task, which may write a photo but never delete
anything: a photo is written once, into a place that holds nothing (T46.3).

``download`` is the one exception, for the single measurement of the business value
(D-315): a runner of GitHub, with the read-only role, takes only the dump of the system's
own database of the current photo, to restore it into a Postgres of its own.
"""

import argparse
import hashlib
import json
import logging
import os
import re
import shutil
import subprocess
import sys
from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Final, Protocol

import psycopg
from psycopg import sql

from credit_risk import files, logs
from credit_risk.monitoring.grafana import READER
from credit_risk.settings import Settings

log = logging.getLogger(__name__)

#: Where the photos live in the data bucket, and the name of the pointer.
GOLDEN: Final = "golden"
#: Where the checkpoints of a build live, emptied by the bucket after 7 days (D-217).
CHECKPOINTS: Final = "checkpoints"
CURRENT: Final = f"{GOLDEN}/current.json"
MANIFEST: Final = "manifest.json"
#: Where the files of a session live in the data bucket (deleted after 2 days, D-189).
SESSIONS: Final = "sessions"
#: The databases of the system: its own (``POSTGRES_DB``), MLflow's and Prefect's;
#: ``GOLDEN_DATABASES`` (names separated by commas) says otherwise, as the tests do.
OTHER_DATABASES: Final = ("mlflow", "prefect")
#: The database every Postgres server has, for what concerns the server as a whole.
SERVER: Final = "postgres"
#: The month the photo of the demos reaches (D-199).
FINAL_MONTH: Final = "2018-10"
#: A build stops once the databases fill more than this share of their storage (T46.10).
MAX_SHARE: Final = 0.70
#: How many complete photos are kept: the current one and the one before (D-203).
KEEP: Final = 2
#: Exit code of ``save`` when the photo was written but the database is too full.
TOO_FULL: Final = 3
#: The name of a photo: ``v`` and the run of GitHub that built it (D-214).
FINAL: Final = re.compile(r"v[0-9]{1,20}")
#: The name of a checkpoint: the photo it belongs to and its month (D-216).
CHECKPOINT: Final = re.compile(r"v[0-9]{1,20}/[0-9]{4}-(0[1-9]|1[0-2])")
#: Either: what a session may start from. Terraform, the roles and the workflows check
#: the same patterns (T46.16).
VERSION: Final = re.compile(rf"(?:{FINAL.pattern})(?:/[0-9]{{4}}-(?:0[1-9]|1[0-2]))?")

#: The role Grafana reads with, as its migration creates it (D-155). A role belongs to the
#: whole server, not to a database, so a dump does not carry it; it must exist before the
#: dump's grants to it are restored, with the same limits as the migration gives it.
READER_ROLE: Final = f"""
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = '{READER}') THEN
        CREATE ROLE {READER} NOLOGIN;
    END IF;
END
$$;
ALTER ROLE {READER} SET statement_timeout = '30s';
ALTER ROLE {READER} SET default_transaction_read_only = on;
"""


class GoldenError(Exception):
    """A photo that cannot be saved or restored as asked: nothing was changed."""


class TooFullError(Exception):
    """The photo was saved, but the databases fill too much of their storage (T46.10)."""


# ---------------------------------------------------------------- the manifest


@dataclass(frozen=True)
class Manifest:
    """What a photo holds. ``databases`` maps each database to the hash and size of its
    dump; ``files`` maps each file, relative to the session, to its size."""

    version: str
    commit: str
    month: str
    created_at: str
    database_bytes: int
    databases: dict[str, dict[str, Any]] = field(default_factory=dict)
    files: dict[str, int] = field(default_factory=dict)
    #: The checkpoint the build resumed from (D-220), or empty for a build from T0.
    resumed_from: str = ""

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2, sort_keys=True)

    @classmethod
    def from_json(cls, text: str) -> "Manifest":
        found = json.loads(text)
        # A manifest written before a field existed has its default.
        optional = {"resumed_from"}
        names = [n for n in cls.__dataclass_fields__ if n in found or n not in optional]
        return cls(**{name: found[name] for name in names})


def version_prefix(version: str) -> str:
    """Where a photo lives in the data bucket: ``golden/v<run>`` for the photo of a build,
    ``checkpoints/v<run>/<month>`` for one of its checkpoints (D-214, D-216)."""
    if FINAL.fullmatch(version):
        return f"{GOLDEN}/{version}"
    if CHECKPOINT.fullmatch(version):
        return f"{CHECKPOINTS}/{version}"
    raise GoldenError(f"not a version: {version!r}")


def same_commit(one: str, other: str) -> bool:
    """Whether two commits, each short or long, are the same."""
    return bool(one) and bool(other) and (one.startswith(other) or other.startswith(one))


# ---------------------------------------------------------------- S3


def _client() -> Any:  # pragma: no cover - the credentials of the task or of the run
    import boto3

    # The endpoint comes from AWS_ENDPOINT_URL_S3 when set (the tests' local S3).
    return boto3.client("s3")


def _objects(s3: Any, bucket: str, prefix: str) -> dict[str, int]:
    """Every object under ``prefix/``, relative to it, with its size."""
    found: dict[str, int] = {}
    root = prefix.rstrip("/") + "/"
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=root):
        for item in page.get("Contents", []):
            found[item["Key"].removeprefix(root)] = int(item["Size"])
    return found


def _read(s3: Any, bucket: str, key: str) -> str | None:
    try:
        return str(s3.get_object(Bucket=bucket, Key=key)["Body"].read().decode())
    except s3.exceptions.NoSuchKey:
        return None


def _copy(s3: Any, bucket: str, source: str, target: str) -> None:
    """A copy made by S3 itself: nothing is downloaded (files above 5 GB in parts)."""
    s3.copy({"Bucket": bucket, "Key": source}, bucket, target)


def _delete(s3: Any, bucket: str, keys: Iterable[str]) -> None:
    batch = sorted(keys)
    for start in range(0, len(batch), 1000):
        chunk = [{"Key": key} for key in batch[start : start + 1000]]
        s3.delete_objects(Bucket=bucket, Delete={"Objects": chunk, "Quiet": True})


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


# ---------------------------------------------------------------- the databases


class Databases(Protocol):
    """What saving and restoring need from Postgres (the tests give a fake)."""

    def size(self, names: Iterable[str]) -> int: ...
    def month(self) -> str: ...
    def is_empty(self, name: str) -> bool: ...
    def create(self, name: str) -> None: ...
    def prepare_roles(self) -> None: ...
    def dump(self, name: str, path: Path) -> None: ...
    def restore(self, name: str, path: Path) -> None: ...


class Postgres:
    """The databases of the system on its server; the dumps by ``pg_dump`` and
    ``pg_restore``, whose major version is the server's (T46.5)."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def _connect(self, name: str = SERVER) -> psycopg.Connection[Any]:
        conninfo = self.settings.postgres_conninfo()
        conninfo = conninfo.replace(f"dbname={self.settings.postgres_db}", f"dbname={name}")
        return psycopg.connect(conninfo, autocommit=True)

    def _env(self, name: str) -> dict[str, str]:
        # The password goes through the environment, so it never shows in `ps`.
        return {
            **os.environ,
            "PGHOST": self.settings.postgres_host,
            "PGPORT": str(self.settings.postgres_port),
            "PGUSER": self.settings.postgres_user,
            "PGPASSWORD": self.settings.postgres_password.get_secret_value(),
            "PGDATABASE": name,
            "PGSSLMODE": os.environ.get("POSTGRES_SSLMODE", "prefer"),
        }

    def size(self, names: Iterable[str]) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT coalesce(sum(pg_database_size(datname)), 0) FROM pg_database "
                "WHERE datname = ANY(%s)",
                (list(names),),
            ).fetchone()
        return int(row[0]) if row else 0

    def month(self) -> str:
        # Imported here: the clock brings the whole flow with it, and the other commands,
        # which the runners of GitHub run, do not need it.
        from credit_risk.simulator import clock

        month = clock.now()
        if month is None:
            raise GoldenError("the clock has no month: there is nothing to photograph")
        return f"{month:%Y-%m}"

    def _exists(self, name: str) -> bool:
        with self._connect() as conn:
            found = conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", (name,))
            return found.fetchone() is not None

    def is_empty(self, name: str) -> bool:
        """Whether ``name`` is missing or holds no table, view or sequence of its own."""
        if not self._exists(name):
            return True
        with self._connect(name) as conn:
            row = conn.execute(
                "SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE c.relkind IN ('r', 'p', 'v', 'm', 'S') "
                "AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
                "AND n.nspname NOT LIKE 'pg_toast%%'"
            ).fetchone()
        return row is not None and int(row[0]) == 0

    def create(self, name: str) -> None:
        if not self._exists(name):
            with self._connect() as conn:
                conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))

    def prepare_roles(self) -> None:
        with self._connect() as conn:
            conn.execute(READER_ROLE)

    def dump(self, name: str, path: Path) -> None:
        subprocess.run(  # noqa: S603 - fixed arguments
            [_tool("pg_dump"), "--format=custom", "--no-owner", f"--file={path}"],
            env=self._env(name),
            check=True,
        )

    def restore(self, name: str, path: Path) -> None:
        # Without owners: every object belongs to the user that restores, as it did to
        # the user that made it. The grants stay, so Grafana's reader reads again.
        subprocess.run(  # noqa: S603 - fixed arguments
            [_tool("pg_restore"), "--no-owner", "--exit-on-error", f"--dbname={name}", str(path)],
            env=self._env(name),
            check=True,
        )


def _tool(name: str) -> str:
    found = shutil.which(name)
    if found is None:
        raise GoldenError(f"{name} is not installed (it is in the train image)")
    return found


# ---------------------------------------------------------------- save and restore


def _session(root: str) -> tuple[str, str]:
    """The bucket and the folder of a session, from ``DATA_LOCATION``."""
    if not files.is_remote(root):
        raise GoldenError(f"the session must be in S3, not {root!r}")
    bucket, _, prefix = root.removeprefix(files.S3).partition("/")
    prefix = prefix.strip("/")
    # Only a session's own folder, which the bucket deletes after 2 days (T46.4).
    if not prefix.startswith(f"{SESSIONS}/") or prefix.count("/") != 1:
        raise GoldenError(f"not the folder of a session: {root!r}")
    return bucket, prefix


def save(
    version: str,
    *,
    s3: Any,
    root: str,
    databases: list[str],
    db: Databases,
    commit: str,
    storage_bytes: int,
    workdir: Path,
    resumed_from: str = "",
    now: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> Manifest:
    """Photograph the session at ``root`` and its ``databases`` as ``version``.

    A photo is written once, into a place that holds nothing (T46.3): the task that saves
    may not delete, and a name is never reused. The manifest comes last: a save cut
    halfway leaves the version incomplete, never a photo that looks whole. Once written,
    the photo fails the build if the databases fill more than ``MAX_SHARE`` of
    ``storage_bytes`` (T46.10): the months still to come would not fit.
    """
    bucket, session = _session(root)
    target = version_prefix(version)
    if _objects(s3, bucket, target):
        raise GoldenError(f"the photo {version} already holds files: a photo is written once")
    month = db.month()

    dumps: dict[str, dict[str, Any]] = {}
    workdir.mkdir(parents=True, exist_ok=True)
    for name in databases:
        path = workdir / f"{name}.dump"
        db.dump(name, path)
        dumps[name] = {"file": f"db/{name}.dump", "sha256": _sha256(path),
                       "bytes": path.stat().st_size}  # fmt: skip
        s3.upload_file(str(path), bucket, f"{target}/db/{name}.dump")
        path.unlink()
        log.info("saved the database %s (%d bytes)", name, dumps[name]["bytes"])

    found = _objects(s3, bucket, session)
    for relative in sorted(found):
        _copy(s3, bucket, f"{session}/{relative}", f"{target}/files/{relative}")
    log.info("saved %d files of %s", len(found), session)

    manifest = Manifest(
        version=version,
        commit=commit,
        month=month,
        created_at=now().astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        database_bytes=db.size(databases),
        databases=dumps,
        files=found,
        resumed_from=resumed_from,
    )
    s3.put_object(Bucket=bucket, Key=f"{target}/{MANIFEST}", Body=manifest.to_json().encode())
    if manifest.database_bytes > MAX_SHARE * storage_bytes:
        raise TooFullError(
            f"the databases take {manifest.database_bytes} bytes, more than "
            f"{MAX_SHARE:.0%} of {storage_bytes}: the months still to come would not fit"
        )
    return manifest


def complete(s3: Any, bucket: str, version: str) -> Manifest:
    """The manifest of ``version``, if it is whole: every dump and every file it lists is
    there with its size. Otherwise ``GoldenError``: such a photo is never restored."""
    prefix = version_prefix(version)
    text = _read(s3, bucket, f"{prefix}/{MANIFEST}")
    if text is None:
        raise GoldenError(f"the photo {version} has no manifest: it is missing or incomplete")
    try:
        manifest = Manifest.from_json(text)
    except (ValueError, KeyError, TypeError) as error:
        raise GoldenError(f"the manifest of {version} cannot be read") from error
    if manifest.version != version:
        raise GoldenError(f"the manifest under {version} is of {manifest.version}")
    present = _objects(s3, bucket, prefix)
    wanted = {f"files/{name}": size for name, size in manifest.files.items()}
    wanted |= {d["file"]: d["bytes"] for d in manifest.databases.values()}
    wrong = sorted(name for name, size in wanted.items() if present.get(name) != size)
    if wrong:
        raise GoldenError(f"the photo {version} lacks {len(wrong)} files, e.g. {wrong[0]}")
    return manifest


def restore(
    version: str,
    *,
    s3: Any,
    root: str,
    databases: list[str],
    db: Databases,
    workdir: Path,
) -> Manifest:
    """Bring the photo ``version`` into the empty session at ``root`` and into empty
    ``databases``.

    Everything that can refuse is checked before anything is written (T46.3): the photo
    is whole, every dump has its hash, every database is empty. The photo itself is only
    read; its files are copied by S3 into the session's own folder (T46.4).
    """
    bucket, session = _session(root)
    manifest = complete(s3, bucket, version)
    if sorted(manifest.databases) != sorted(databases):
        raise GoldenError(f"the photo has {sorted(manifest.databases)}, not {sorted(databases)}")
    prefix = version_prefix(version)

    workdir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}
    for name, dump in sorted(manifest.databases.items()):
        path = workdir / f"{name}.dump"
        s3.download_file(bucket, f"{prefix}/{dump['file']}", str(path))
        if _sha256(path) != dump["sha256"]:
            raise GoldenError(f"the dump of {name} does not match its manifest")
        paths[name] = path
    taken = [name for name in databases if not db.is_empty(name)]
    if taken:
        raise GoldenError(f"these databases are not empty: {', '.join(taken)}")
    if _objects(s3, bucket, session):
        raise GoldenError(f"the session {session} already has files")

    for relative in sorted(manifest.files):
        _copy(s3, bucket, f"{prefix}/files/{relative}", f"{session}/{relative}")
    db.prepare_roles()
    for name in databases:
        db.create(name)
        db.restore(name, paths[name])
        paths[name].unlink()
        log.info("restored the database %s", name)
    return manifest


# ---------------------------------------------------------------- resuming a build


def resume_point(s3: Any, bucket: str, run: str, commit: str) -> Manifest:
    """The checkpoint a failed build ``run`` resumes from (D-220): its newest whole one,
    and only if it was made with ``commit``, the commit of the images that will continue
    it. A checkpoint cut halfway is skipped; none at all (or none left after the 7 days
    of D-217) is refused, as is one of other code: a photo comes from one commit (T46.15).
    """
    if not re.fullmatch(r"[0-9]{1,20}", run):
        raise GoldenError(f"not the number of a run: {run!r}")
    if not re.fullmatch(r"[0-9a-f]{7,40}", commit):
        raise GoldenError(f"not a commit: {commit!r}")
    months = {key.split("/", 1)[0] for key in _objects(s3, bucket, f"{CHECKPOINTS}/v{run}")}
    for month in sorted(months, reverse=True):
        try:
            manifest = complete(s3, bucket, f"v{run}/{month}")
        except GoldenError:
            continue  # cut halfway, or not a checkpoint
        if not same_commit(manifest.commit, commit):
            raise GoldenError(
                f"the checkpoint v{run}/{month} was made with {manifest.commit}, not {commit}: "
                "a photo comes from one commit, so a build with other code starts from T0"
            )
        return manifest
    raise GoldenError(f"the build {run} left no whole checkpoint (they last 7 days)")


# ---------------------------------------------------------------- the pointer


def current(s3: Any, bucket: str) -> str | None:
    """The version the demos restore, or None before the first build."""
    text = _read(s3, bucket, CURRENT)
    if text is None:
        return None
    try:
        return str(json.loads(text)["version"])
    except (ValueError, KeyError, TypeError) as error:
        raise GoldenError("the pointer to the current photo cannot be read") from error


def promote(s3: Any, bucket: str, version: str, final: str = FINAL_MONTH) -> Manifest:
    """Point the demos at ``version``: only the whole photo of a build that reached
    ``final``, never one of its checkpoints."""
    if not FINAL.fullmatch(version):
        version_prefix(version)  # what is no name at all says so
        raise GoldenError(f"{version!r} is a checkpoint, not the photo of a build")
    manifest = complete(s3, bucket, version)
    if manifest.month != final:
        raise GoldenError(f"the photo {version} reaches {manifest.month}, not {final}")
    pointer = {"version": version, "commit": manifest.commit, "month": manifest.month}
    s3.put_object(Bucket=bucket, Key=CURRENT, Body=json.dumps(pointer).encode())
    return manifest


def prune(s3: Any, bucket: str, keep: int = KEEP, final: str = FINAL_MONTH) -> list[str]:
    """Delete every photo but the current one and the newest other whole ones that reached
    ``final``, ``keep`` in all, with everything they hold; return the versions deleted.

    The photos of builds that failed go, whole or not, and so do the yearly chunks older
    builds left under golden/ (D-206). Checkpoints are not touched: they expire by
    themselves (D-217). The current photo is never deleted, and nothing is without one.
    """
    pointed = current(s3, bucket)
    if pointed is None:
        raise GoldenError("there is no current photo: nothing is deleted")
    finals: dict[str, str] = {}
    names = {key.split("/", 1)[0] for key in _objects(s3, bucket, GOLDEN)} - {"current.json"}
    for name in sorted(names):
        try:
            manifest = complete(s3, bucket, name)
        except GoldenError:
            continue  # incomplete, or not a version: the remains of a build that failed
        if manifest.month == final and name != pointed:
            finals[name] = manifest.created_at
    others = sorted(finals, key=finals.__getitem__, reverse=True)
    kept = {pointed, *others[: max(0, keep - 1)]}
    gone = sorted(names - kept)
    for name in gone:
        _delete(s3, bucket, (f"{GOLDEN}/{name}/{key}"
                             for key in _objects(s3, bucket, f"{GOLDEN}/{name}")))  # fmt: skip
    return gone


def download_system(
    s3: Any, bucket: str, workdir: Path, final: str = FINAL_MONTH
) -> tuple[Manifest, str, Path]:
    """The dump of the system's own database in the current photo, and nothing else, for
    the single measurement of the business value (D-315, T67.3): only from a whole photo
    that reached ``final``, and only once its hash is the manifest's. The databases of
    MLflow and Prefect, and the files of the photo, are never downloaded."""
    version = current(s3, bucket)
    if version is None:
        raise GoldenError("there is no photo yet: build one first")
    manifest = complete(s3, bucket, version)
    if manifest.month != final:
        raise GoldenError(f"the photo {version} reaches {manifest.month}, not {final}")
    own = sorted(set(manifest.databases) - set(OTHER_DATABASES))
    if len(own) != 1:
        raise GoldenError(f"the photo {version} has no single database of the system: {own}")
    name, dump = own[0], manifest.databases[own[0]]
    workdir.mkdir(parents=True, exist_ok=True)
    path = workdir / f"{name}.dump"
    s3.download_file(bucket, f"{version_prefix(version)}/{dump['file']}", str(path))
    if _sha256(path) != dump["sha256"]:
        path.unlink()
        raise GoldenError(f"the dump of {name} does not match its manifest")
    return manifest, name, path


def _whole_final(s3: Any, bucket: str, final: str) -> Manifest:
    version = current(s3, bucket)
    if version is None:
        raise GoldenError("there is no photo yet: build one first")
    manifest = complete(s3, bucket, version)
    if manifest.month != final:
        raise GoldenError(f"the photo {version} reaches {manifest.month}, not {final}")
    return manifest


def _download_dump(s3: Any, bucket: str, manifest: Manifest, name: str, workdir: Path) -> Path:
    dump = manifest.databases[name]
    workdir.mkdir(parents=True, exist_ok=True)
    path = workdir / f"{name}.dump"
    s3.download_file(bucket, f"{version_prefix(manifest.version)}/{dump['file']}", str(path))
    if _sha256(path) != dump["sha256"]:
        path.unlink()
        raise GoldenError(f"the dump of {name} does not match its manifest")
    return path


def _download_files(
    s3: Any, bucket: str, manifest: Manifest, folder: str, workdir: Path
) -> list[str]:
    """Every file of the photo under ``folder``, each checked against the size the
    manifest gives; only names the manifest holds are ever written."""
    names = sorted(n for n in manifest.files if n.startswith(f"{folder}/"))
    if not names:
        raise GoldenError(f"the photo {manifest.version} has no files under {folder}/")
    for relative in names:
        target = workdir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        s3.download_file(
            bucket, f"{version_prefix(manifest.version)}/files/{relative}", str(target)
        )
        if target.stat().st_size != manifest.files[relative]:
            raise GoldenError(f"{relative} does not have the size of its manifest")
    return names


#: What the file of the demo needs of the photo (D-245): the system's database, MLflow's
#: and its models; never Prefect's, the listings delivered nor the other training sets.
DEMO_DATABASES: Final = ("mlflow",)
DEMO_FILES: Final = "mlflow"


def download_demo(
    s3: Any, bucket: str, workdir: Path, final: str = FINAL_MONTH
) -> tuple[Manifest, dict[str, Path]]:
    """The dumps of the system's database and of MLflow's, and the models of MLflow, of
    the current photo, for the file of the demo (D-245, T69.15). Only from a whole photo
    that reached ``final``; every dump checked against its hash, every file against its
    size."""
    manifest = _whole_final(s3, bucket, final)
    own = sorted(set(manifest.databases) - set(OTHER_DATABASES))
    if len(own) != 1 or not set(DEMO_DATABASES) <= set(manifest.databases):
        raise GoldenError(f"the photo {manifest.version} lacks a database the demo needs")
    dumps = {
        name: _download_dump(s3, bucket, manifest, name, workdir / "db")
        for name in (own[0], *DEMO_DATABASES)
    }
    _download_files(s3, bucket, manifest, DEMO_FILES, workdir / "files")
    return manifest, dumps


def download_training_set(
    s3: Any, bucket: str, version: str, training_set: str, workdir: Path
) -> Path:
    """One training set of the photo ``version`` (its hash is checked when it is read,
    D-061): the demo tells which loans the champion learnt from (T69.5)."""
    if not training_set.isalnum():
        raise GoldenError(f"not a training set: {training_set!r}")
    manifest = complete(s3, bucket, version)
    _download_files(s3, bucket, manifest, f"training_sets/{training_set}", workdir)
    return workdir / "training_sets"


# ---------------------------------------------------------------- command line


def _databases(settings: Settings) -> list[str]:  # pragma: no cover - inside the image (T46.1)
    named = [n.strip() for n in os.environ.get("GOLDEN_DATABASES", "").split(",") if n.strip()]
    return named or [settings.postgres_db, *OTHER_DATABASES]


def _workdir() -> Path:  # pragma: no cover - inside the image (T46.1)
    return Path(os.environ.get("GOLDEN_WORKDIR") or "/tmp/golden")  # noqa: S108


def data_bucket() -> str:  # pragma: no cover - inside the image (T46.12)
    """The bucket of the session this task runs in (``DATA_LOCATION``)."""
    return _session(files.data_root())[0]


def save_here(  # pragma: no cover - inside the image (T46.1, T46.12)
    version: str, *, s3: Any, resumed_from: str = ""
) -> Manifest:
    """``save`` of the session and the databases this task runs with, from its
    environment: the storage of the database and the commit of its images come from
    Terraform (``DB_STORAGE_GB``, ``CREDIT_RISK_COMMIT``)."""
    settings = Settings()
    return save(
        version, s3=s3, root=files.data_root(), databases=_databases(settings),
        db=Postgres(settings), commit=os.environ.get("CREDIT_RISK_COMMIT", ""),
        storage_bytes=int(os.environ["DB_STORAGE_GB"]) * 1024**3, workdir=_workdir(),
        resumed_from=resumed_from,
    )  # fmt: skip


def parser() -> argparse.ArgumentParser:
    """The command line, as the tasks and the workflows run it (T43.16)."""
    found = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = found.add_subparsers(dest="command", required=True)
    for name in ("save", "restore"):
        commands.add_parser(name).add_argument("--version", required=True)
    for name in ("check", "promote"):
        command = commands.add_parser(name)
        command.add_argument("--bucket", required=True)
        command.add_argument("--version", required=True, help="a version, or 'current'")
    commands.add_parser("prune").add_argument("--bucket", required=True)
    commands.add_parser("pointer").add_argument("--bucket", required=True)
    resume = commands.add_parser("resume-point")
    resume.add_argument("--bucket", required=True)
    resume.add_argument("--run", required=True)
    resume.add_argument("--commit", required=True)
    fetch = commands.add_parser("download")
    fetch.add_argument("--bucket", required=True)
    fetch.add_argument("--to", type=Path, required=True)
    demo = commands.add_parser("download-demo")
    demo.add_argument("--bucket", required=True)
    demo.add_argument("--to", type=Path, required=True)
    training = commands.add_parser("download-training-set")
    training.add_argument("--bucket", required=True)
    training.add_argument("--version", required=True)
    training.add_argument("--training-set", required=True)
    training.add_argument("--to", type=Path, required=True)
    return found


def main(argv: list[str] | None = None) -> int:  # pragma: no cover - tasks and runs (T46)
    """``python -m credit_risk.simulator.golden
    save|restore|check|promote|prune|pointer|download|download-demo|download-training-set|
    resume-point``."""
    args = parser().parse_args(argv)
    logs.setup()
    s3 = _client()
    try:
        if args.command == "save":
            manifest = save_here(args.version, s3=s3)
        elif args.command == "restore":
            settings = Settings()
            manifest = restore(args.version, s3=s3, root=files.data_root(),
                               databases=_databases(settings), db=Postgres(settings),
                               workdir=_workdir())  # fmt: skip
        elif args.command == "check":
            version = current(s3, args.bucket) if args.version == "current" else args.version
            if version is None:
                raise GoldenError("there is no photo yet: start from t0, or build one")
            manifest = complete(s3, args.bucket, version)
        elif args.command == "promote":
            manifest = promote(s3, args.bucket, args.version)
        elif args.command == "resume-point":
            manifest = resume_point(s3, args.bucket, args.run, args.commit)
        elif args.command == "download":
            manifest, name, path = download_system(s3, args.bucket, args.to)
            found = {"version": manifest.version, "commit": manifest.commit,
                     "month": manifest.month, "database": name, "dump": str(path)}  # fmt: skip
            print(json.dumps(found))
            return 0
        elif args.command == "download-demo":
            manifest, dumps = download_demo(s3, args.bucket, args.to)
            print(json.dumps({"version": manifest.version, "commit": manifest.commit,
                              "month": manifest.month,
                              "dumps": {k: str(v) for k, v in dumps.items()},
                              "files": str(args.to / "files")}))  # fmt: skip
            return 0
        elif args.command == "download-training-set":
            root = download_training_set(s3, args.bucket, args.version, args.training_set, args.to)
            print(json.dumps({"training_sets": str(root)}))
            return 0
        elif args.command == "pointer":
            # The pointer as it is, or nothing before the first photo (T46.9).
            print(_read(s3, args.bucket, CURRENT) or "")
            return 0
        else:
            print(json.dumps({"deleted": prune(s3, args.bucket)}))
            return 0
    except TooFullError as error:
        print(f"::error::{error}", file=sys.stderr)
        return TOO_FULL
    except GoldenError as error:
        print(f"::error::{error}", file=sys.stderr)
        return 1
    summary = {k: v for k, v in asdict(manifest).items() if k not in ("files", "databases")}
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
