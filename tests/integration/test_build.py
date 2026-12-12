"""T46.12 and T46.14: the task that builds the photo, for real (D-214 to D-220), approved by
Juan on 2026-12-12.

As in AWS, the clock serves its deployments from the train image, and
``python -m credit_risk.simulator.build`` runs in the train image too: it asks a real
Prefect server for one month at a time and saves its checkpoints and its photo in a session
of an S3 (moto's, served from this process). The made-up world of the clock story lives
2012-01 to 2012-04, with a checkpoint after every month (``--every-minutes 0``). Then a
second build resumes from the checkpoint of 2012-02, restored into a new Postgres server and
a new session, and must take the same decisions month by month (the fingerprint of D-316).

The Prefect server is one of the test's own, with an empty database: the deployments of the
clock have the names of compose's, whose clock would otherwise take these runs. The Prefect
database is not part of these photos; T47.2 restores it in AWS.
"""

import json
import os
import subprocess
import sys
import time
import uuid
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from datetime import date
from pathlib import Path
from typing import Any

import boto3
import httpx
import psycopg
import pytest
from prefect.client.orchestration import get_client
from prefect.client.schemas.filters import DeploymentFilter, DeploymentFilterName
from prefect.settings import PREFECT_API_URL, temporary_settings

from credit_risk.settings import Settings
from credit_risk.simulator import build, fingerprint, golden
from credit_risk.simulator.synthetic import write_source
from tests.api_support import ADMIN_KEY, PREDICT_KEY
from tests.s3_support import LocalS3, local_s3

from .api_process import api_process, free_port
from .conftest import IMAGES
from .test_golden import Side, _drop, _golden, _migrate, _mlflow, _postgres_server

pytestmark = pytest.mark.integration

START, FINAL = "2012-01", "2012-04"
UNTIL = date(2012, 6, 1)
COMMIT = "e" * 40
#: Each run of an image, at most: the build lives four months and takes four photos.
RUN_SECONDS = 1500


@contextmanager
def _prefect(folder: Path) -> Iterator[str]:
    """A Prefect server of its own, on a free port, with an empty database."""
    port = free_port()
    home = folder / "prefect"
    home.mkdir()
    server = subprocess.Popen(
        [str(Path(sys.executable).parent / "prefect"), "server", "start",
         "--host", "127.0.0.1", "--port", str(port)],
        env={**os.environ, "PREFECT_HOME": str(home), "PREFECT_UI_ENABLED": "false",
             "PREFECT_SERVER_ANALYTICS_ENABLED": "false",
             "PREFECT_API_DATABASE_CONNECTION_URL": f"sqlite+aiosqlite:///{home}/prefect.db"},
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )  # fmt: skip
    url = f"http://127.0.0.1:{port}/api"
    try:
        _until(lambda: _answers(f"{url}/health"), 120, "Prefect did not start", server)
        yield url
    finally:
        server.terminate()
        server.wait(timeout=30)
        if server.stderr is not None:
            server.stderr.close()


def _answers(url: str) -> bool:
    try:
        with httpx.Client(trust_env=False, timeout=5) as http:
            return http.get(url).status_code == 200
    except httpx.TransportError:
        return False


def _until(ready: Any, seconds: float, what: str, process: Any = None) -> None:
    deadline = time.monotonic() + seconds
    while not ready():
        if process is not None and process.poll() is not None:
            pytest.fail(f"{what}: {process.stderr.read() if process.stderr else ''}")
        assert time.monotonic() < deadline, what
        time.sleep(1)


def _aws(s3: LocalS3) -> dict[str, str]:
    return {
        "AWS_ENDPOINT_URL_S3": s3.endpoint, "AWS_ACCESS_KEY_ID": "testing",
        "AWS_SECRET_ACCESS_KEY": "testing", "AWS_DEFAULT_REGION": "eu-north-1",
        "NO_PROXY": "127.0.0.1,localhost",
    }  # fmt: skip


def _flags(env: dict[str, str]) -> list[str]:
    return [part for name in env for part in ("-e", name)]


@contextmanager
def _clock(side: Side, s3: LocalS3, prefect: str, world: dict[str, str]) -> Iterator[None]:
    """The clock of a side, serving its deployments from the train image, with the
    environment of the clock of AWS (services.tf): its database, the session, the world in
    S3, its MLflow, its API and the Prefect server."""
    with ExitStack() as stack:
        mlflow_url = stack.enter_context(_mlflow(side, s3))
        api = stack.enter_context(api_process(side.app, "", ready=False, **side.env(),
                                              MLFLOW_TRACKING_URI=mlflow_url))  # fmt: skip
        env = {
            **side.env(), **_aws(s3), **world, "POSTGRES_SSLMODE": "disable",
            "MLFLOW_TRACKING_URI": mlflow_url, "PREFECT_API_URL": prefect, "API_URL": api,
            "API_PREDICT_KEY": PREDICT_KEY, "API_ADMIN_KEY": ADMIN_KEY,
            "CREDIT_RISK_COMMIT": COMMIT,
        }  # fmt: skip
        name = f"clock-{uuid.uuid4().hex[:8]}"
        subprocess.run(
            ["docker", "run", "--detach", "--rm", "--name", name, "--network", "host",
             *_flags(env), IMAGES["train"], "python", "-m", "credit_risk.simulator.clock",
             "serve"],
            env={**os.environ, **env}, check=True, capture_output=True, text=True,
        )  # fmt: skip
        stack.callback(subprocess.run, ["docker", "rm", "--force", name], check=False,
                       capture_output=True)  # fmt: skip
        _until(lambda: _answers(f"{prefect}/deployments/name/{build.REPLAY}"), 180,
               "the clock did not serve its deployments")  # fmt: skip
        yield


def _build(side: Side, s3: LocalS3, prefect: str, version: str, resumed_from: str = "") -> Any:
    """``python -m credit_risk.simulator.build`` in the train image, as the task build of
    AWS runs it (services.tf), with a checkpoint after every month."""
    env = {
        **side.env(), **_aws(s3), "GOLDEN_DATABASES": ",".join(side.databases),
        "POSTGRES_SSLMODE": "disable", "DB_STORAGE_GB": "20", "CREDIT_RISK_COMMIT": COMMIT,
        "RESUMED_FROM": resumed_from, "PREFECT_API_URL": prefect, "SIM_T0": START,
    }  # fmt: skip
    return subprocess.run(
        ["docker", "run", "--rm", "--network", "host", *_flags(env), IMAGES["train"],
         "python", "-m", "credit_risk.simulator.build", "--version", version, "--final", FINAL,
         "--every-minutes", "0"],
        env={**os.environ, **env}, capture_output=True, text=True, check=False,
        timeout=RUN_SECONDS,
    )  # fmt: skip


def _fingerprint(side: Side) -> list[dict[str, Any]]:
    with psycopg.connect(side.conninfo()) as conn:
        return fingerprint.take(conn)


@pytest.fixture(scope="module")
def built(settings: Settings, tmp_path_factory: pytest.TempPathFactory) -> Iterator[dict[str, Any]]:
    """A build from an empty system to 2012-04, then one resumed from its checkpoint of
    2012-02 on a new server and session."""
    folder = tmp_path_factory.mktemp("build")
    tag = uuid.uuid4().hex[:8]
    app, mlflow_db = f"build_{tag}", f"build_{tag}_mlflow"
    source = folder / "source.csv.gz"
    sha = write_source(source, until=UNTIL)
    found: dict[str, Any] = {}
    with ExitStack() as stack:
        patch = stack.enter_context(pytest.MonkeyPatch.context())
        s3 = stack.enter_context(local_s3(patch, folder / "mirrors"))
        client = boto3.client("s3", endpoint_url=s3.endpoint, region_name="eu-north-1")
        client.upload_file(str(source), s3.bucket, "raw/source.csv.gz")
        world = {"SIM_SOURCE": s3.uri("raw/source.csv.gz"), "SIM_SOURCE_SHA256": sha,
                 "SIM_CACHE": s3.uri("simulator"), "SIM_T0": START}  # fmt: skip
        prefect = stack.enter_context(_prefect(folder))

        original = Side(settings, app, mlflow_db, s3.uri("sessions/gh-a"), folder / "mirror-a")
        with psycopg.connect(settings.postgres_conninfo(), autocommit=True) as admin:
            for name in original.databases:
                admin.execute(f'CREATE DATABASE "{name}"')
        stack.callback(_drop, settings, original.databases)
        _migrate(original)
        with _clock(original, s3, prefect, world):
            found["first"] = _build(original, s3, prefect, "v1")
        found["original"] = _fingerprint(original)
        found["photos"] = {
            name: golden.complete(client, s3.bucket, name)
            for name in ("v1/2012-01", "v1/2012-02", "v1/2012-03", "v1")
        }

        server = stack.enter_context(_postgres_server(settings))
        resumed = Side(server, app, mlflow_db, s3.uri("sessions/gh-b"), folder / "mirror-b")
        restored = _golden(resumed, s3, "restore", "--version", "v1/2012-02")
        assert restored.returncode == 0, restored.stderr
        _migrate(resumed)
        with _clock(resumed, s3, prefect, world):
            found["second"] = _build(resumed, s3, prefect, "v2", resumed_from="v1/2012-02")
        found["resumed"] = _fingerprint(resumed)
        found["resumed_photo"] = golden.complete(client, s3.bucket, "v2")
        found["keys"] = s3.objects()
        yield found


# T46.12
def test_the_build_lives_month_by_month_with_a_checkpoint_each_and_ends_in_a_whole_photo(
    built: dict[str, Any],
) -> None:
    first = built["first"]
    assert first.returncode == 0, first.stderr[-4000:]
    out = first.stdout + first.stderr
    for month in ("2012-01", "2012-02", "2012-03", "2012-04"):
        assert f"build: month {month} done in" in out, month
    for name in ("v1/2012-01", "v1/2012-02", "v1/2012-03", "v1"):
        assert f"build: saving the photo {name}" in out, name
        assert f"build: photo {name} of " in out, name
    assert "build: the photo v1 of 2012-04 is whole" in out
    # Each photo is whole, of its month, made with the commit of the images.
    for name, manifest in built["photos"].items():
        assert manifest.month == (name.split("/")[1] if "/" in name else FINAL), name
        assert manifest.commit == COMMIT, name
        assert manifest.resumed_from == "", name
    # Checkpoints where they expire, the photo where it stays (D-216, D-217).
    keys = built["keys"]
    assert any(k.startswith("checkpoints/v1/2012-01/") for k in keys)
    assert any(k.startswith("golden/v1/") for k in keys)
    assert not any(k.startswith("golden/v1/2012") for k in keys)
    # The system it leaves decided something every month it lived: each month lived
    # decides for the month after it, as in the rehearsal (lived from 2014-01, its
    # fingerprint starts at 2014-02).
    months = [m["month"][:7] for m in built["original"]]
    assert months == ["2012-02", "2012-03", "2012-04", "2012-05"], months


def test_a_build_resumed_from_a_checkpoint_decides_exactly_as_the_build_that_went_on(
    built: dict[str, Any],
) -> None:
    second = built["second"]
    assert second.returncode == 0, second.stderr[-4000:]
    out = second.stdout + second.stderr
    # It starts after the checkpoint, never lives a month twice, and says from where.
    assert "build: starting with 2012-03, building v2 up to 2012-04" in out
    assert "build: month 2012-02 done" not in out
    assert built["resumed_photo"].resumed_from == "v1/2012-02"
    assert built["resumed_photo"].month == FINAL
    # Every month, the restored ones and the two it lived itself: the same thresholds,
    # scores, predictions, purchases, K and notes (D-316).
    comparison = fingerprint.compare(built["original"], built["resumed"])
    assert comparison["identical"], json.dumps(comparison, indent=1, default=str)[:4000]
    assert comparison["months"] == 4


# T46.14: a month that does not end in its limit is cancelled on the server, not left to
# run (and cost) on its own; one that ends badly fails the build.
SLOW_FLOWS = """
import time
from prefect import flow, serve

@flow(name="slow")
def slow(until: str) -> None:
    time.sleep(900)

@flow(name="quick")
def quick(until: str) -> str:
    return until

@flow(name="broken")
def broken(until: str) -> None:
    raise RuntimeError(f"no month {until}")

# The runner imports this file to run each flow: only the first process serves.
if __name__ == "__main__":
    serve(slow.to_deployment("slow"), quick.to_deployment("quick"),
          broken.to_deployment("broken"))
"""


def test_a_month_past_its_limit_is_cancelled_on_the_server_and_fails_the_build(
    tmp_path: Path,
) -> None:
    script = tmp_path / "slow_flows.py"
    script.write_text(SLOW_FLOWS)
    with _prefect(tmp_path) as prefect, temporary_settings(updates={PREFECT_API_URL: prefect}):
        runner = subprocess.Popen(
            [sys.executable, str(script)], env={**os.environ, "PREFECT_API_URL": prefect},
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True,
        )  # fmt: skip
        try:
            for name in ("slow/slow", "quick/quick", "broken/broken"):
                _until(lambda n=name: _answers(f"{prefect}/deployments/name/{n}"), 120,
                       f"{name} was not served", runner)  # fmt: skip
            run = build.advance("2012-01", 120, deployment="quick/quick")
            assert run.state is not None
            assert run.state.is_completed()
            with pytest.raises(build.BuildError, match="the run of 2012-02 ended Failed"):
                build.advance("2012-02", 120, deployment="broken/broken")
            started = time.monotonic()
            with pytest.raises(
                build.BuildError,
                match="the month 2012-03 did not end within 20 s: its run was cancelled",
            ):
                build.advance("2012-03", 20, deployment="slow/slow")
            assert time.monotonic() - started < 60

            # On the server the run ends cancelled, and its process is stopped.
            def state() -> str:
                with get_client(sync_client=True) as client:
                    runs = client.read_flow_runs(deployment_filter=DeploymentFilter(
                        name=DeploymentFilterName(any_=["slow"])))  # fmt: skip
                assert len(runs) == 1
                return str(runs[0].state.type.value) if runs[0].state else ""

            _until(lambda: state() == "CANCELLED", 120, "the run was not cancelled")
        finally:
            runner.kill()  # a runner waits for its flow runs on SIGTERM
            runner.wait(timeout=30)
            if runner.stderr is not None:
                runner.stderr.close()
