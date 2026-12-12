"""A local S3 for the tests of the files in S3 (T40, D-194).

moto serves the S3 API from a thread of the test process, so the code under test talks
to a real endpoint with the same client it uses in AWS (s3fs). Each test gets an empty
bucket and an empty folder for the mirrors.
"""

import urllib.request
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

import boto3
import pytest
from moto.server import ThreadedMotoServer

BUCKET = "credit-risk-test"


@dataclass(frozen=True)
class LocalS3:
    endpoint: str
    bucket: str

    def uri(self, key: str) -> str:
        return f"s3://{self.bucket}/{key.lstrip('/')}"

    def objects(self) -> list[str]:
        client = boto3.client("s3", endpoint_url=self.endpoint, region_name="eu-north-1")
        # Every page: one listing stops at 1,000 keys, and a photo alone has more.
        pages = client.get_paginator("list_objects_v2").paginate(Bucket=self.bucket)
        return sorted(item["Key"] for page in pages for item in page.get("Contents", []))


@contextmanager
def local_s3(environ: pytest.MonkeyPatch, mirrors: Path) -> Iterator[LocalS3]:
    """Serve an S3 with one empty bucket while the block runs; ``environ`` points the
    clients of this process at it (and is undone by its owner)."""
    server = ThreadedMotoServer(ip_address="127.0.0.1", port=0, verbose=False)
    server.start()
    host, port = server.get_host_and_port()
    endpoint = f"http://{host}:{port}"
    for name, value in {
        "AWS_ENDPOINT_URL_S3": endpoint,
        "AWS_ACCESS_KEY_ID": "testing",
        "AWS_SECRET_ACCESS_KEY": "testing",
        "AWS_DEFAULT_REGION": "eu-north-1",
        "MIRROR_DIR": str(mirrors),
        "NO_PROXY": "127.0.0.1,localhost",
        "no_proxy": "127.0.0.1,localhost",
    }.items():
        environ.setenv(name, value)
    environ.delenv("AWS_SESSION_TOKEN", raising=False)
    environ.delenv("AWS_PROFILE", raising=False)
    # moto keeps its state in the process: start from an empty S3.
    reset = urllib.request.Request(f"{endpoint}/moto-api/reset", method="POST")  # noqa: S310
    urllib.request.urlopen(reset, timeout=10).close()  # noqa: S310 - the local server
    boto3.client("s3", endpoint_url=endpoint, region_name="eu-north-1").create_bucket(
        Bucket=BUCKET, CreateBucketConfiguration={"LocationConstraint": "eu-north-1"}
    )
    try:
        yield LocalS3(endpoint, BUCKET)
    finally:
        server.stop()


@pytest.fixture
def s3(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[LocalS3]:
    with local_s3(monkeypatch, tmp_path / "mirrors") as found:
        yield found
