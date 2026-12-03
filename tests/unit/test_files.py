"""T40.1 and T40.4: the files of the system in a local folder or in S3 (D-194), approved by
Juan on 2026-12-01.

S3 is moto's, served from the test process (``tests/s3_support.py``); the code talks to it
with the client it uses in AWS.
"""

from pathlib import Path

import boto3
import pytest

from credit_risk.files import Mirror
from credit_risk.flows import Paths
from credit_risk.simulator.clock import World, WorldSettings
from credit_risk.simulator.core import SourceError
from credit_risk.simulator.publish import load_prepared
from credit_risk.simulator.synthetic import write_source
from tests.s3_support import LocalS3


def _upload(local_s3: LocalS3, path: Path, key: str) -> str:
    client = boto3.client("s3", endpoint_url=local_s3.endpoint, region_name="eu-north-1")
    client.upload_file(str(path), local_s3.bucket, key)
    return local_s3.uri(key)


# T40.1
def test_every_location_is_a_local_folder_by_default(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.delenv("DATA_LOCATION", raising=False)
    paths = Paths()
    assert (paths.landing, paths.reports, paths.training_sets) == (
        "data/landing", "data/validation", "data/training_sets",
    )  # fmt: skip
    assert World().cache == "data/simulator"
    # A local folder is its own mirror: nothing to send or fetch.
    mirror = Mirror(str(tmp_path / "landing"))
    assert not mirror.remote
    assert mirror.local == tmp_path / "landing"
    (mirror.local / "2014-01").mkdir(parents=True)
    written = mirror.local / "2014-01" / "listings.csv.gz"
    written.write_bytes(b"rows")
    assert mirror.push([written]) == 0
    assert mirror.pull_all() == 0
    assert mirror.pull("2014-01/listings.csv.gz")
    assert not mirror.pull("2014-02/listings.csv.gz")


def test_every_location_moves_to_s3_by_configuration(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("DATA_LOCATION", "s3://bucket/system/")
    monkeypatch.setenv("MIRROR_DIR", str(tmp_path / "mirrors"))
    paths = Paths()
    assert (paths.landing, paths.reports, paths.training_sets) == (
        "s3://bucket/system/landing", "s3://bucket/system/validation",
        "s3://bucket/system/training_sets",
    )  # fmt: skip
    assert World().cache == "s3://bucket/system/simulator"
    # The prepared source may live apart, in a prefix that outlives the session (SIM_CACHE).
    for name in ("SIM_SOURCE", "SIM_SOURCE_SHA256"):  # the real world
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("SIM_CACHE", "s3://bucket/simulator/")
    assert WorldSettings().world().cache == "s3://bucket/simulator"
    monkeypatch.delenv("SIM_CACHE")
    assert WorldSettings().world().cache == "s3://bucket/system/simulator"
    mirror = Mirror(paths.landing)
    assert mirror.remote
    assert mirror.local == tmp_path / "mirrors" / "bucket" / "system" / "landing"


def test_a_file_sent_to_s3_comes_back_identical_in_another_mirror(
    s3: LocalS3, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    writer = Mirror(s3.uri("system/landing"))
    written = writer.local / "2014-01" / "listings.csv.gz"
    written.parent.mkdir(parents=True)
    written.write_bytes(b"\x1f\x8b listings of January")
    assert writer.push([written]) == 1
    assert s3.objects() == ["system/landing/2014-01/listings.csv.gz"]
    # Another task, with an empty disk of its own.
    monkeypatch.setenv("MIRROR_DIR", str(tmp_path / "another"))
    reader = Mirror(s3.uri("system/landing"))
    assert not written.is_relative_to(reader.local)
    assert reader.pull_all() == 1
    assert (reader.local / "2014-01" / "listings.csv.gz").read_bytes() == written.read_bytes()
    assert reader.pull_all() == 0  # nothing is fetched twice
    assert not reader.pull("2014-02/listings.csv.gz")
    with pytest.raises(ValueError, match="not in the mirror"):
        reader.push([tmp_path / "elsewhere.csv.gz"])


# T40.4
def test_the_source_is_read_from_s3_after_its_hash_is_checked(
    s3: LocalS3, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    sha = write_source(tmp_path / "source.csv.gz")
    source = _upload(s3, tmp_path / "source.csv.gz", "raw/source.csv.gz")
    cache = s3.uri("system/simulator")

    prepared = load_prepared(source, cache, sha)

    assert prepared.loans.collect().height > 0
    # The prepared snapshot is kept in S3, keyed by the hash, for the next task.
    assert s3.objects() == [
        "raw/source.csv.gz",
        f"system/simulator/prepared_{sha[:16]}.json",
        f"system/simulator/prepared_{sha[:16]}.parquet",
    ]
    monkeypatch.setenv("MIRROR_DIR", str(tmp_path / "another"))
    again = load_prepared(source, cache, sha)
    assert again.snapshot == prepared.snapshot
    assert again.loans.collect().equals(prepared.loans.collect())


def test_a_source_in_s3_with_another_hash_is_refused(s3: LocalS3, tmp_path: Path) -> None:
    write_source(tmp_path / "source.csv.gz")
    source = _upload(s3, tmp_path / "source.csv.gz", "raw/source.csv.gz")

    with pytest.raises(SourceError, match="does not match"):
        load_prepared(source, s3.uri("system/simulator"), "0" * 64)

    assert s3.objects() == ["raw/source.csv.gz"]  # nothing prepared, nothing to publish from
    with pytest.raises(FileNotFoundError):
        load_prepared(s3.uri("raw/missing.csv.gz"), s3.uri("system/simulator"), "0" * 64)
