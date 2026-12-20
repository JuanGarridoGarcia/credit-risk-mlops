"""T46.3, T46.4, T46.8 and T46.10: the photo of the system (D-200 to D-204), approved by
Juan on 2026-12-01, and T46.15, resuming a build from its checkpoint (D-220), approved on
2026-12-12. S3 is moto's, in this process; Postgres is a fake that records what it was
asked, since what Postgres does with a dump is T46.1 and T46.2."""

import re
from collections.abc import Iterable, Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import boto3
import pytest
from moto import mock_aws

from credit_risk.settings import Settings
from credit_risk.simulator import golden
from credit_risk.simulator.golden import GoldenError, TooFullError

BUCKET = "credit-risk-data-123456789012"
ROOT = f"s3://{BUCKET}/sessions/gh-1"
DATABASES = ["credit_risk", "mlflow", "prefect"]
GB = 1024**3


class FakePostgres:
    """Databases that hold the text of their dump, and remember what was done to them."""

    def __init__(self, month: str = "2014-12", size: int = GB) -> None:
        self.content = {name: f"rows of {name} at {month}" for name in DATABASES}
        self.clock, self.bytes = month, size
        self.empty: set[str] = set()
        self.done: list[str] = []
        self.fail_size = False

    def size(self, names: Iterable[str]) -> int:
        if self.fail_size:
            raise RuntimeError("the connection dropped")
        return self.bytes

    def month(self) -> str:
        return self.clock

    def is_empty(self, name: str) -> bool:
        return name in self.empty

    def create(self, name: str) -> None:
        self.done.append(f"create {name}")

    def prepare_roles(self) -> None:
        self.done.append("roles")

    def dump(self, name: str, path: Path) -> None:
        path.write_text(self.content[name])

    def restore(self, name: str, path: Path) -> None:
        self.done.append(f"restore {name}: {path.read_text()}")


@pytest.fixture
def s3() -> Iterator[Any]:
    with mock_aws():
        client = boto3.client("s3", region_name="eu-north-1")
        client.create_bucket(
            Bucket=BUCKET, CreateBucketConfiguration={"LocationConstraint": "eu-north-1"}
        )
        yield client


def _put(s3: Any, key: str, body: str = "x") -> None:
    s3.put_object(Bucket=BUCKET, Key=key, Body=body.encode())


def _keys(s3: Any, prefix: str = "") -> dict[str, str]:
    """Every object under ``prefix`` with its ETag (its content, for small objects)."""
    pages = s3.get_paginator("list_objects_v2").paginate(Bucket=BUCKET, Prefix=prefix)
    return {item["Key"]: item["ETag"] for page in pages for item in page.get("Contents", [])}


def _session(s3: Any, name: str = "gh-1") -> None:
    _put(s3, f"sessions/{name}/landing/2014-12/listings.csv.gz", "listings")
    _put(s3, f"sessions/{name}/training_sets/abc/train.parquet", "train")
    _put(s3, f"sessions/{name}/mlflow/1/run/artifacts/model.pkl", "model")


def _save(s3: Any, db: FakePostgres, version: str, tmp_path: Path, **kwargs: Any) -> Any:
    options: dict[str, Any] = {
        "s3": s3, "root": ROOT, "databases": DATABASES, "db": db, "commit": "c" * 40,
        "storage_bytes": 20 * GB, "workdir": tmp_path / "work",
    } | kwargs  # fmt: skip
    return golden.save(version, **options)


def _restore(s3: Any, db: FakePostgres, version: str, tmp_path: Path, root: str) -> Any:
    return golden.restore(version, s3=s3, root=root, databases=DATABASES, db=db,
                          workdir=tmp_path / "restore")  # fmt: skip


def _empty_target() -> FakePostgres:
    target = FakePostgres()
    target.empty = set(DATABASES)
    return target


# T46.3
def test_a_photo_is_whole_only_once_its_manifest_is_written_last(s3: Any, tmp_path: Path) -> None:
    _session(s3)
    db = FakePostgres("2014-12")
    manifest = _save(s3, db, "v1", tmp_path)
    assert golden.complete(s3, BUCKET, "v1") == manifest
    assert manifest.month == "2014-12"
    assert sorted(manifest.databases) == sorted(DATABASES)
    assert sorted(manifest.files) == sorted(
        k.removeprefix("sessions/gh-1/") for k in _keys(s3, "sessions/gh-1/")
    )
    # The next photo is cut halfway, after its dumps and files: it has no manifest, so it
    # is no photo at all.
    db.clock, db.fail_size = "2015-12", True
    with pytest.raises(RuntimeError):
        _save(s3, db, "v2", tmp_path)
    assert "golden/v2/db/mlflow.dump" in _keys(s3, "golden/v2/")
    with pytest.raises(GoldenError, match="no manifest"):
        golden.complete(s3, BUCKET, "v2")
    target = _empty_target()
    with pytest.raises(GoldenError, match="no manifest"):
        _restore(s3, target, "v2", tmp_path, f"s3://{BUCKET}/sessions/gh-2")
    assert target.done == []
    assert _keys(s3, "sessions/gh-2/") == {}


# T46.3 (a photo is written once: the task that builds may not delete, D-214)
@pytest.mark.parametrize("name", ["v1", "v1/2016-07"])
def test_a_photo_is_written_once_and_never_over_another(s3: Any, tmp_path: Path, name: str) -> None:
    _session(s3)
    _save(s3, FakePostgres("2016-07"), name, tmp_path)
    before = _keys(s3)
    # Whole or cut halfway, a photo that holds anything is never written again: the
    # second save is refused before it dumps, copies or deletes anything.
    db = FakePostgres("2016-08")
    with pytest.raises(GoldenError, match="already holds files: a photo is written once"):
        _save(s3, db, name, tmp_path)
    assert _keys(s3) == before
    prefix = golden.version_prefix(name)
    s3.delete_object(Bucket=BUCKET, Key=f"{prefix}/manifest.json")
    with pytest.raises(GoldenError, match="already holds files"):
        _save(s3, db, name, tmp_path)
    assert not (tmp_path / "work").exists() or list((tmp_path / "work").iterdir()) == []


def test_a_photo_that_lacks_a_file_of_its_manifest_is_not_whole(s3: Any, tmp_path: Path) -> None:
    _session(s3)
    _save(s3, FakePostgres(), "v1", tmp_path)
    s3.delete_object(Bucket=BUCKET, Key="golden/v1/files/training_sets/abc/train.parquet")
    with pytest.raises(GoldenError, match="lacks 1 files"):
        golden.complete(s3, BUCKET, "v1")
    _save(s3, FakePostgres(), "v2", tmp_path)
    _put(s3, "golden/v2/db/prefect.dump", "a dump of another size")
    with pytest.raises(GoldenError, match="lacks 1 files"):
        golden.complete(s3, BUCKET, "v2")
    # A manifest that cannot be read, or that is of another version, is not whole either.
    _put(s3, "golden/v3/manifest.json", "{not json")
    with pytest.raises(GoldenError, match="manifest of v3 cannot be read"):
        golden.complete(s3, BUCKET, "v3")
    s3.copy_object(Bucket=BUCKET, Key="golden/v4/manifest.json",
                   CopySource={"Bucket": BUCKET, "Key": "golden/v1/manifest.json"})  # fmt: skip
    with pytest.raises(GoldenError, match="the manifest under v4 is of v1"):
        golden.complete(s3, BUCKET, "v4")


def test_restore_refuses_a_dump_that_is_not_the_one_saved_before_touching_anything(
    s3: Any, tmp_path: Path
) -> None:
    _session(s3)
    db = FakePostgres("2014-12")
    _save(s3, db, "v1", tmp_path)
    # Same size, other bytes: only the hash can tell.
    saved = db.content["mlflow"]
    _put(s3, "golden/v1/db/mlflow.dump", saved[::-1])
    target = _empty_target()
    with pytest.raises(GoldenError, match="dump of mlflow does not match"):
        _restore(s3, target, "v1", tmp_path, f"s3://{BUCKET}/sessions/gh-2")
    assert target.done == []
    assert _keys(s3, "sessions/gh-2/") == {}
    # A photo of other databases than the system's is refused too, before anything.
    with pytest.raises(GoldenError, match="the photo has"):
        golden.restore("v1", s3=s3, root=f"s3://{BUCKET}/sessions/gh-2",
                       databases=["credit_risk", "mlflow"], db=target,
                       workdir=tmp_path / "restore")  # fmt: skip
    assert target.done == []


def test_restore_never_writes_over_a_database_or_a_session_that_holds_something(
    s3: Any, tmp_path: Path
) -> None:
    _session(s3)
    _save(s3, FakePostgres(), "v1", tmp_path)
    target = _empty_target()
    target.empty.discard("mlflow")
    with pytest.raises(GoldenError, match="not empty: mlflow"):
        _restore(s3, target, "v1", tmp_path, f"s3://{BUCKET}/sessions/gh-2")
    assert target.done == []
    assert _keys(s3, "sessions/gh-2/") == {}

    _put(s3, "sessions/gh-3/landing/x.csv.gz")
    target = _empty_target()
    with pytest.raises(GoldenError, match="already has files"):
        _restore(s3, target, "v1", tmp_path, f"s3://{BUCKET}/sessions/gh-3")
    assert target.done == []


# T46.4
def test_restore_copies_the_photo_into_the_sessions_own_folder_and_only_reads_the_photo(
    s3: Any, tmp_path: Path
) -> None:
    _session(s3)
    db = FakePostgres("2014-12")
    _save(s3, db, "v1", tmp_path)
    photo = _keys(s3, "golden/")
    target = _empty_target()
    manifest = _restore(s3, target, "v1", tmp_path, f"s3://{BUCKET}/sessions/gh-2")
    assert manifest.month == "2014-12"
    # The same files, by name and content, in the new session's folder.
    original = {k.removeprefix("sessions/gh-1/"): e for k, e in _keys(s3, "sessions/gh-1/").items()}
    copied = {k.removeprefix("sessions/gh-2/"): e for k, e in _keys(s3, "sessions/gh-2/").items()}
    assert copied == original
    # The photo is exactly as it was, and nothing was written outside sessions/gh-2.
    assert _keys(s3, "golden/") == photo
    assert set(_keys(s3)) == set(photo) | {f"sessions/gh-{n}/{k}" for n in (1, 2) for k in original}
    # Grafana's role before any dump (its grants are in them), then every database.
    assert target.done[0] == "roles"
    assert [step for step in target.done if step.startswith("restore")] == [
        f"restore {name}: rows of {name} at 2014-12" for name in DATABASES
    ]


@pytest.mark.parametrize(
    "root",
    [
        f"s3://{BUCKET}/golden/v1",
        f"s3://{BUCKET}/raw",
        f"s3://{BUCKET}/sessions",
        f"s3://{BUCKET}/sessions/gh-2/landing",
        f"s3://{BUCKET}",
        "data",
    ],
)
def test_a_photo_is_restored_only_into_the_folder_of_a_session(
    s3: Any, tmp_path: Path, root: str
) -> None:
    _session(s3)
    _save(s3, FakePostgres(), "v1", tmp_path)
    with pytest.raises(GoldenError):
        _restore(s3, _empty_target(), "v1", tmp_path, root)
    with pytest.raises(GoldenError):
        _save(s3, FakePostgres(), "v2", tmp_path, root=root)


# T46.8
def test_the_pointer_moves_only_to_a_whole_photo_of_the_last_month(s3: Any, tmp_path: Path) -> None:
    _session(s3)
    assert golden.current(s3, BUCKET) is None
    _put(s3, "golden/current.json", "{not json")
    with pytest.raises(GoldenError, match="pointer to the current photo cannot be read"):
        golden.current(s3, BUCKET)
    s3.delete_object(Bucket=BUCKET, Key="golden/current.json")
    _save(s3, FakePostgres("2017-12"), "v1", tmp_path)
    with pytest.raises(GoldenError, match="reaches 2017-12, not 2018-10"):
        golden.promote(s3, BUCKET, "v1")
    with pytest.raises(GoldenError, match="no manifest"):
        golden.promote(s3, BUCKET, "v9")
    # A checkpoint never becomes the photo of the demos, whatever its month; nor do the
    # names of the chunks of before (D-206), which are names no more.
    _save(s3, FakePostgres("2018-10"), "v2/2018-10", tmp_path)
    with pytest.raises(GoldenError, match="not the photo of a build"):
        golden.promote(s3, BUCKET, "v2/2018-10")
    for name in ("current.json", "v1-1", "v1-4", "1", "v", "v1/x", "v1/2018-13", "../raw"):
        with pytest.raises(GoldenError, match="not a version"):
            golden.promote(s3, BUCKET, name)
    assert golden.current(s3, BUCKET) is None
    _save(s3, FakePostgres("2018-10"), "v3", tmp_path)
    golden.promote(s3, BUCKET, "v3")
    assert golden.current(s3, BUCKET) == "v3"


def test_pruning_keeps_the_current_photo_and_the_one_before_and_deletes_all_of_the_rest(
    s3: Any, tmp_path: Path
) -> None:
    _session(s3)
    with pytest.raises(GoldenError, match="no current photo"):
        golden.prune(s3, BUCKET)
    start = datetime(2026, 12, 3, tzinfo=UTC)
    for day, version in enumerate(["v1", "v2", "v3", "v4"]):
        _save(s3, FakePostgres("2018-10"), version, tmp_path,
              now=lambda day=day: start + timedelta(days=day))  # fmt: skip
    # The remains of builds of before (D-206): whole chunks newer than every other, that
    # never reached 2018-10, and a build that left only a dump.
    for chunk in (1, 2):
        for key, body in ((f"golden/v5-{chunk}/manifest.json", "{}"),
                          (f"golden/v5-{chunk}/db/credit_risk.dump", "rows")):  # fmt: skip
            _put(s3, key, body)
    _put(s3, "golden/v5/db/credit_risk.dump")
    # The checkpoints of a build live apart and are no business of pruning (D-217).
    _save(s3, FakePostgres("2016-07"), "v6/2016-07", tmp_path)
    checkpoints = _keys(s3, "checkpoints/")
    # v2 is current, v4 the newest other photo of the last month.
    golden.promote(s3, BUCKET, "v2")
    assert golden.prune(s3, BUCKET) == ["v1", "v3", "v5", "v5-1", "v5-2"]
    versions = {key.split("/")[1] for key in _keys(s3, "golden/")}
    assert versions == {"current.json", "v2", "v4"}
    assert golden.current(s3, BUCKET) == "v2"
    golden.complete(s3, BUCKET, "v2")
    golden.complete(s3, BUCKET, "v4")
    assert _keys(s3, "checkpoints/") == checkpoints
    # Pruning again changes nothing.
    assert golden.prune(s3, BUCKET) == []


# T46.10
def test_a_build_stops_once_the_databases_fill_more_than_70_percent_of_their_storage(
    s3: Any, tmp_path: Path
) -> None:
    _session(s3)
    # Exactly 70 %: the photo is saved and the build goes on.
    _save(s3, FakePostgres("2014-12", size=14 * GB), "v1", tmp_path)
    # Above: the photo is saved (what was lived is not lost), and the build stops.
    with pytest.raises(TooFullError, match="more than 70%"):
        _save(s3, FakePostgres("2015-12", size=14 * GB + 1), "v2", tmp_path)
    manifest = golden.complete(s3, BUCKET, "v2")
    assert (manifest.month, manifest.database_bytes) == ("2015-12", 14 * GB + 1)


# T46.5 (the options of the tools)
def test_pg_dump_and_pg_restore_run_with_their_exact_options_and_the_password_in_the_env(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    password = "s3cret-of-the-test"
    settings = Settings(
        postgres_host="db.internal",
        postgres_port=5433,
        postgres_db="credit_risk",
        postgres_user="credit_risk",
        postgres_password=password,
    )
    monkeypatch.setenv("POSTGRES_SSLMODE", "require")
    calls: list[tuple[list[str], dict[str, str], bool]] = []

    def run(args: list[str], *, env: dict[str, str], check: bool) -> None:
        calls.append((args, env, check))

    monkeypatch.setattr("shutil.which", lambda name: f"/usr/bin/{name}")
    monkeypatch.setattr("subprocess.run", run)
    db = golden.Postgres(settings)
    dump = tmp_path / "mlflow.dump"
    db.dump("mlflow", dump)
    db.restore("mlflow", dump)
    assert [args for args, _, _ in calls] == [
        ["/usr/bin/pg_dump", "--format=custom", "--no-owner", f"--file={dump}"],
        ["/usr/bin/pg_restore", "--no-owner", "--exit-on-error", "--dbname=mlflow", str(dump)],
    ]
    for args, env, check in calls:
        # A failure of the tool fails the save or the restore.
        assert check is True
        # The password never shows in the arguments, which `ps` shows to everyone.
        assert not any(password in arg for arg in args)
        assert env["PGPASSWORD"] == password
        assert (env["PGHOST"], env["PGPORT"]) == ("db.internal", "5433")
        assert env["PGUSER"] == "credit_risk"
        assert (env["PGDATABASE"], env["PGSSLMODE"]) == ("mlflow", "require")
    # Without the tools, it says where they are.
    monkeypatch.setattr("shutil.which", lambda name: None)
    with pytest.raises(GoldenError, match="pg_dump is not installed"):
        db.dump("mlflow", dump)


class _Spy:
    """An S3 client that remembers every key it downloaded."""

    def __init__(self, s3: Any) -> None:
        self.s3 = s3
        self.downloaded: list[str] = []

    def __getattr__(self, name: str) -> Any:
        return getattr(self.s3, name)

    def download_file(self, bucket: str, key: str, path: str) -> None:
        self.downloaded.append(key)
        self.s3.download_file(bucket, key, path)


# T67.3 (the download of the single measurement, D-315)
def test_the_measurement_downloads_only_the_systems_database_of_a_whole_photo_of_2018_10(
    s3: Any, tmp_path: Path
) -> None:
    work = tmp_path / "measure"
    with pytest.raises(GoldenError, match="no photo yet"):
        golden.download_system(s3, BUCKET, work)
    _session(s3)
    _save(s3, FakePostgres("2018-10"), "v1", tmp_path)
    golden.promote(s3, BUCKET, "v1")
    spy = _Spy(s3)
    manifest, name, path = golden.download_system(spy, BUCKET, work)
    assert (manifest.version, manifest.month, name) == ("v1", "2018-10", "credit_risk")
    assert path.read_text() == "rows of credit_risk at 2018-10"
    # Only the system's database: neither MLflow's nor Prefect's, nor a file of the photo.
    assert spy.downloaded == ["golden/v1/db/credit_risk.dump"]
    assert [p.name for p in work.iterdir()] == ["credit_risk.dump"]
    path.unlink()

    # A pointer moved by hand to a photo of another month is refused.
    _save(s3, FakePostgres("2017-12"), "v2", tmp_path)
    _put(s3, golden.CURRENT, '{"version": "v2", "commit": "c", "month": "2017-12"}')
    with pytest.raises(GoldenError, match="reaches 2017-12, not 2018-10"):
        golden.download_system(s3, BUCKET, work)
    # A photo without the system's own database is refused.
    _save(s3, FakePostgres("2018-10"), "v3", tmp_path, databases=["mlflow", "prefect"])
    golden.promote(s3, BUCKET, "v3")
    with pytest.raises(GoldenError, match="no single database of the system"):
        golden.download_system(s3, BUCKET, work)
    # A dump that is not the one saved (same size, other bytes) is refused and not kept.
    golden.promote(s3, BUCKET, "v1")
    _put(s3, "golden/v1/db/credit_risk.dump", "rows of credit_risk at 2018-11")
    with pytest.raises(GoldenError, match="does not match its manifest"):
        golden.download_system(s3, BUCKET, work)
    assert list(work.iterdir()) == []


# T69.15 (the download of the file of the demo, D-245)
def test_the_demo_downloads_the_system_mlflow_and_its_models_and_nothing_else(
    s3: Any, tmp_path: Path
) -> None:
    work = tmp_path / "demo"
    with pytest.raises(GoldenError, match="no photo yet"):
        golden.download_demo(s3, BUCKET, work)
    _session(s3)
    _save(s3, FakePostgres("2018-10"), "v1", tmp_path)
    golden.promote(s3, BUCKET, "v1")
    spy = _Spy(s3)
    manifest, dumps = golden.download_demo(spy, BUCKET, work)
    assert (manifest.version, manifest.month) == ("v1", "2018-10")
    assert {k: v.read_text() for k, v in dumps.items()} == {
        "credit_risk": "rows of credit_risk at 2018-10",
        "mlflow": "rows of mlflow at 2018-10",
    }
    # Neither Prefect's database, nor the listings delivered, nor any training set.
    assert sorted(spy.downloaded) == [
        "golden/v1/db/credit_risk.dump",
        "golden/v1/db/mlflow.dump",
        "golden/v1/files/mlflow/1/run/artifacts/model.pkl",
    ]
    assert (work / "files" / "mlflow" / "1" / "run" / "artifacts" / "model.pkl").read_text() == (
        "model"
    )
    # One training set, by its name only, from the same photo.
    spy.downloaded.clear()
    root = golden.download_training_set(spy, BUCKET, "v1", "abc", tmp_path / "training")
    assert spy.downloaded == ["golden/v1/files/training_sets/abc/train.parquet"]
    assert (root / "abc" / "train.parquet").read_text() == "train"
    for bad in ("../abc", "abc/../../x", ""):
        with pytest.raises(GoldenError, match="not a training set"):
            golden.download_training_set(spy, BUCKET, "v1", bad, tmp_path / "training")
    with pytest.raises(GoldenError, match="no files under training_sets/zzz/"):
        golden.download_training_set(spy, BUCKET, "v1", "zzz", tmp_path / "training")
    # A photo of another month, or a file that is not the one saved, is refused.
    _save(s3, FakePostgres("2017-12"), "v2", tmp_path)
    _put(s3, golden.CURRENT, '{"version": "v2", "commit": "c", "month": "2017-12"}')
    with pytest.raises(GoldenError, match="reaches 2017-12, not 2018-10"):
        golden.download_demo(s3, BUCKET, tmp_path / "other")
    golden.promote(s3, BUCKET, "v1")
    _put(s3, "golden/v1/files/mlflow/1/run/artifacts/model.pkl", "a model of another size")
    with pytest.raises(GoldenError, match="lacks 1 files"):
        golden.download_demo(s3, BUCKET, tmp_path / "changed")


# T46.15
def test_a_build_resumes_from_its_newest_whole_checkpoint_made_with_the_same_commit(
    s3: Any, tmp_path: Path
) -> None:
    _session(s3)
    long, short = "c" * 40, "c" * 7
    with pytest.raises(GoldenError, match="left no whole checkpoint"):
        golden.resume_point(s3, BUCKET, "7", short)
    for month in ("2015-06", "2016-01"):
        _save(s3, FakePostgres(month), f"v7/{month}", tmp_path)
    # The newest one was cut halfway: no manifest, so it is skipped.
    _put(s3, "checkpoints/v7/2016-09/db/credit_risk.dump")
    # Another build's newer checkpoint is no business of this one.
    _save(s3, FakePostgres("2017-03"), "v8/2017-03", tmp_path)
    found = golden.resume_point(s3, BUCKET, "7", short)
    assert (found.version, found.month) == ("v7/2016-01", "2016-01")
    assert golden.resume_point(s3, BUCKET, "7", long).version == "v7/2016-01"
    # Made with other code: refused, a photo comes from one commit (D-220).
    with pytest.raises(GoldenError, match="made with " + "c" * 40 + ", not " + "d" * 7):
        golden.resume_point(s3, BUCKET, "7", "d" * 7)
    # What is not the number of a run, or not a commit, is refused before S3 is asked.
    for run in ("v7", "7/2016-01", "", "../7", "7 "):
        with pytest.raises(GoldenError, match="not the number of a run"):
            golden.resume_point(s3, BUCKET, run, short)
    with pytest.raises(GoldenError, match="not a commit"):
        golden.resume_point(s3, BUCKET, "7", "main")


def test_the_photo_of_a_build_that_resumed_says_from_where(s3: Any, tmp_path: Path) -> None:
    _session(s3)
    manifest = _save(s3, FakePostgres("2018-10"), "v9", tmp_path, resumed_from="v7/2016-01")
    assert golden.complete(s3, BUCKET, "v9").resumed_from == "v7/2016-01" == manifest.resumed_from
    # A manifest written before the field existed reads as a build from T0.
    old = golden.Manifest.from_json(
        '{"version": "v1", "commit": "c", "month": "2018-10", "created_at": "x", '
        '"database_bytes": 1, "databases": {}, "files": {}}'
    )
    assert old.resumed_from == ""


# T46.16: one pattern of names wherever a photo is named, so that what one part writes the
# others accept, find and may touch (D-214, D-216).
REPO = Path(__file__).parents[2]
FINALS = ["v1", "v48939259159", "v" + "9" * 20]
CHECKPOINTS = ["v1/2014-01", "v48939259159/2018-12", "v7/2016-10"]
NOT_NAMES = [
    "", "v", "1", "V1", "va", "v1 ", " v1", "v-1", "v1-1", "v1-4", "v" + "9" * 21, "current",
    "v1/", "v1/2014-13", "v1/2014-00", "v1/14-01", "v1/2014-1", "v1/2014-01/x", "../v1",
    "v1/../v2", "v1\n",
]  # fmt: skip


def _terraform_pattern(variable: str) -> re.Pattern[str]:
    text = (REPO / "infra" / "system" / "variables.tf").read_text()
    block = text[text.index(f'variable "{variable}"') :]
    found = re.search(r'can\(regex\("(.+)", var\.' + variable + r"\)\)", block)
    assert found, variable
    # In RE2, as Terraform runs it, $ is the end of the text; in Python that is \Z.
    return re.compile(found[1].replace("\\\\", "\\").removesuffix("$") + r"\Z")


def test_a_photo_is_named_the_same_way_by_the_code_terraform_iam_and_the_workflows() -> None:
    photo, save = _terraform_pattern("photo_version"), _terraform_pattern("save_version")
    for name in FINALS + CHECKPOINTS + NOT_NAMES:
        final = golden.FINAL.fullmatch(name) is not None
        checkpoint = golden.CHECKPOINT.fullmatch(name) is not None
        assert (final, checkpoint) == (name in FINALS, name in CHECKPOINTS), name
        assert (golden.VERSION.fullmatch(name) is not None) == (final or checkpoint), name
        # A session starts from either; a build saves only the photo of a build.
        empty = name == ""  # no photo: a demo from T0, a demo that saves nothing
        assert (photo.search(name) is not None) == (final or checkpoint or empty), name
        assert (save.search(name) is not None) == (final or empty), name
        if final or checkpoint:
            # IAM tells one from the other by a "/": as the code does.
            assert ("/" in name) == checkpoint, name
            assert golden.version_prefix(name) == (
                f"{golden.CHECKPOINTS}/{name}" if checkpoint else f"{golden.GOLDEN}/{name}"
            )
        else:
            with pytest.raises(GoldenError, match="not a version"):
                golden.version_prefix(name)

    # IAM: a session reads the photo it starts from where the code keeps it; the task that
    # builds writes where the code writes its checkpoints and its photo, and nowhere else.
    iam = (REPO / "infra" / "system" / "iam.tf").read_text()
    for prefix in (golden.CHECKPOINTS, golden.GOLDEN):
        assert f'"{prefix}/${{var.photo_version}}"' in iam, prefix
    (write,) = re.findall(r"^\s+write\s+=\s+\[(.*\$\{var\.save_version\}.*)\]$", iam, re.M)
    allowed = [w.replace("${var.save_version}", "v42") for w in re.findall(r'"([^"]+)"', write)]
    for written in (golden.version_prefix("v42/2016-07"), golden.version_prefix("v42")):
        assert any(f"{written}/".startswith(a.removesuffix("*")) for a in allowed), written
    assert not any(golden.version_prefix("v43").startswith(a.removesuffix("/*")) for a in allowed)
    # The bucket expires the checkpoints, and only them, under the same folder.
    bucket = (REPO / "infra" / "data" / "bucket.tf").read_text()
    assert f'prefix = "{golden.CHECKPOINTS}/"' in bucket

    # The workflows name the photo of a build after its run, which is a number.
    text = (REPO / ".github" / "workflows" / "aws-golden.yml").read_text()
    named = re.findall(r"v\$\{\{ github\.run_id \}\}\S*", text)
    assert named, "aws-golden names the photo after its run"
    for name in named:
        assert golden.FINAL.fullmatch(name.replace("${{ github.run_id }}", "48939259159")), name
    # The names of the yearly chunks of before (D-206) are left nowhere in the code.
    chunk = re.compile(r"run_id \}\}-\d|\(-\[1-4\]\)|v\d+-[1-4]\b")
    places = [*(REPO / ".github" / "workflows").glob("*.yml"), *(REPO / "infra").rglob("*.tf"),
              *(REPO / "src").rglob("*.py"), *(REPO / "ci").glob("*.py")]  # fmt: skip
    assert [str(p) for p in places if chunk.search(p.read_text())] == []
