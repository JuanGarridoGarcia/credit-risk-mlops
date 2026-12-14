"""T16.1 to T16.6: retries (D-102), idempotent training and promotion (D-101) and the
PD and LGD tasks apart (D-100), approved by Juan on 2026-11-24.

The MLflow tests run against a local SQLite store in a temporary folder: no Docker. The
flow itself, with Postgres, MLflow and the Prefect server, is tested in
``tests/integration/test_flows.py`` (T16.7 to T16.10).
"""

import http.server
import os
import socket
import threading
import time
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import mlflow
import numpy as np
import polars as pl
import psycopg
import pytest
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException
from mlflow.protos.databricks_pb2 import (
    INVALID_PARAMETER_VALUE,
    RESOURCE_DOES_NOT_EXIST,
    TEMPORARILY_UNAVAILABLE,
)
from prefect import flow, task
from prefect.testing.utilities import prefect_test_harness

from credit_risk import alerts, flows, pipeline, registry
from credit_risk.ingest import DeliveryError
from credit_risk.lgd import train_lgd
from credit_risk.snapshot import FEATURES, SPLIT, SnapshotError, content_hash
from credit_risk.storage import StoreError
from credit_risk.train import SEED, prepare_frame, train_pd
from credit_risk.validation.report import ValidationFailed
from tests.synthetic import CUTOFF, training_set

TRIALS = 3
COMMIT = "c" * 40

# The SQLite store of MLflow uses a SQLAlchemy loader deprecated in SQLAlchemy 2.1 (E-037);
# it is MLflow's code, not ours, and the server of docker compose runs the same code.
pytestmark = pytest.mark.filterwarnings(
    "ignore:The ``noload`` loader strategy is deprecated:sqlalchemy.exc.SADeprecationWarning"
)


@pytest.fixture(scope="module")
def local_mlflow(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Path]:
    """A tracking store and artefact folder of their own, in a temporary folder."""
    folder = tmp_path_factory.mktemp("mlflow")
    previous_cwd, previous_uri = Path.cwd(), mlflow.get_tracking_uri()
    previous_commit = os.environ.get("CREDIT_RISK_COMMIT")
    # Artefacts of a SQLite store go under the working directory.
    os.chdir(folder)
    mlflow.set_tracking_uri(f"sqlite:///{folder / 'mlflow.db'}")
    os.environ["CREDIT_RISK_COMMIT"] = COMMIT
    yield folder
    os.chdir(previous_cwd)
    mlflow.set_tracking_uri(previous_uri)
    if previous_commit is None:
        os.environ.pop("CREDIT_RISK_COMMIT", None)
    else:
        os.environ["CREDIT_RISK_COMMIT"] = previous_commit


@pytest.fixture(scope="module")
def data() -> tuple[pl.DataFrame, str]:
    listings = training_set(seed=21)
    return listings, content_hash({FEATURES: listings})


class Calls:
    """Counts the calls to a training function, letting each one through."""

    def __init__(self, function: Any) -> None:
        self.function = function
        self.count = 0
        self.args: list[Any] = []

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        self.count += 1
        self.args.append(args)
        return self.function(*args, **kwargs)


def _versions(name: str) -> list[str]:
    return sorted(v.version for v in MlflowClient().search_model_versions(f"name='{name}'"))


# T16.1
@pytest.mark.parametrize(
    "error",
    [
        psycopg.OperationalError("connection to server at postgres failed"),
        MlflowException(
            "API request to http://mlflow:5000/api/2.0/mlflow/runs/create failed with "
            "exception HTTPConnectionPool(host='mlflow', port=5000): Max retries exceeded"
        ),
        MlflowException(
            "API request to http://mlflow:5000/api/2.0/mlflow/runs/get failed with timeout "
            "exception ReadTimeout"
        ),
        MlflowException("service unavailable", error_code=TEMPORARILY_UNAVAILABLE),
        MlflowException("API request to endpoint failed with error code 502 != 200"),
    ],
    ids=["postgres", "mlflow-connection", "mlflow-timeout", "mlflow-503", "mlflow-500"],
)
def test_transient_errors_are_retried(error: BaseException) -> None:
    assert flows.is_transient(error)


@pytest.mark.parametrize(
    "error",
    [
        ValidationFailed.__new__(ValidationFailed),
        DeliveryError("columns do not match the listings contract"),
        StoreError("checksum differs"),
        SnapshotError("no training set at 2014-01"),
        registry.RegistryError("no champion of pd and no baseline to compare with"),
        MlflowException("bad parameter", error_code=INVALID_PARAMETER_VALUE),
        MlflowException("no such run", error_code=RESOURCE_DOES_NOT_EXIST),
        psycopg.errors.UniqueViolation("duplicate key"),
        FileNotFoundError("no listings delivery for 2014-01"),
        KeyError("something we did not foresee"),
    ],
    ids=lambda e: type(e).__name__,
)
def test_permanent_and_unknown_errors_are_not_retried(error: BaseException) -> None:
    assert not flows.is_transient(error)


# T16.2
def test_retries_three_times_on_transient_errors_only() -> None:
    assert flows.RETRY["retries"] == 3
    assert flows.RETRY["retry_delay_seconds"] == [10, 30, 90]
    attempts = {"transient": 0, "permanent": 0}

    @task(**{**flows.RETRY, "retry_delay_seconds": 0})
    def flaky() -> str:
        attempts["transient"] += 1
        if attempts["transient"] < 3:
            raise psycopg.OperationalError("server closed the connection unexpectedly")
        return "done"

    @task(**{**flows.RETRY, "retry_delay_seconds": 0})
    def broken() -> str:
        attempts["permanent"] += 1
        raise DeliveryError("columns do not match the listings contract")

    @flow
    def both() -> tuple[str, Any]:
        return flaky(), broken(return_state=True)

    with prefect_test_harness():
        done, failed = both()

    assert done == "done"
    assert attempts["transient"] == 3
    assert failed.is_failed()
    assert attempts["permanent"] == 1


# T16.3
def test_the_same_key_twice_reuses_the_registered_version(
    local_mlflow: Path, data: tuple[pl.DataFrame, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    listings, version = data
    calls = Calls(train_pd)
    monkeypatch.setattr(pipeline, "train_pd", calls)
    prefix = "t163-"

    first = pipeline.retrain_pd(listings, CUTOFF, version, prefix=prefix, trials=TRIALS)
    registered = _versions(f"{prefix}pd")
    again = pipeline.retrain_pd(listings, CUTOFF, version, prefix=prefix, trials=TRIALS)

    assert calls.count == 1
    assert not first.reused
    assert again.reused
    assert again.version == first.version
    assert again.covered_terms == first.covered_terms
    assert again.verdict.passed == first.verdict.passed
    assert _versions(f"{prefix}pd") == registered

    # Another commit is another procedure: it trains again.
    monkeypatch.setenv("CREDIT_RISK_COMMIT", "d" * 40)
    other = pipeline.retrain_pd(listings, CUTOFF, version, prefix=prefix, trials=TRIALS)
    assert calls.count == 2
    assert not other.reused
    assert other.version not in registered

    # Another training set too.
    changed = listings.with_columns(pl.col("dti") * 1.01)
    other_version = content_hash({FEATURES: changed})
    monkeypatch.setenv("CREDIT_RISK_COMMIT", COMMIT)
    pipeline.retrain_pd(changed, CUTOFF, other_version, prefix=prefix, trials=TRIALS)
    assert calls.count == 3


# T16.4
def test_a_run_never_registered_is_trained_again_and_marked_failed(
    local_mlflow: Path, data: tuple[pl.DataFrame, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    listings, version = data
    prefix = "t164-"

    def lost(*args: Any, **kwargs: Any) -> str:
        raise MlflowException("API request failed with exception: connection reset")

    with monkeypatch.context() as patch:
        patch.setattr(registry, "register", lost)
        with pytest.raises(MlflowException):
            pipeline.retrain_pd(listings, CUTOFF, version, prefix=prefix, trials=TRIALS)
    client = MlflowClient()
    experiment = client.get_experiment_by_name(f"{prefix}pd")
    assert experiment is not None
    left = {r.info.run_id for r in client.search_runs([experiment.experiment_id])}
    assert left, "the first attempt logged its runs"
    assert not _versions(f"{prefix}pd")

    calls = Calls(train_pd)
    monkeypatch.setattr(pipeline, "train_pd", calls)
    outcome = pipeline.retrain_pd(listings, CUTOFF, version, prefix=prefix, trials=TRIALS)

    assert calls.count == 1
    assert not outcome.reused
    for run_id in left:
        run = client.get_run(run_id)
        assert run.info.status == "FAILED"
        assert run.data.tags["orphan"] == "true"
    registered = {str(v.run_id) for v in client.search_model_versions(f"name='{prefix}pd'")}
    assert registered.isdisjoint(left)


# T16.5
def test_promoting_the_same_version_twice_changes_nothing(
    local_mlflow: Path, data: tuple[pl.DataFrame, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    listings, version = data
    prefix = "t165-"
    name = f"{prefix}pd"
    validation = listings.filter(pl.col(SPLIT) == "validation")
    client = MlflowClient()

    # A promotion that stops after deciding, before the alias moves.
    real_move = registry._move
    with monkeypatch.context() as patch:

        def stops(*args: Any, **kwargs: Any) -> None:
            raise MlflowException("API request failed with exception: connection reset")

        patch.setattr(registry, "_move", stops)
        with pytest.raises(MlflowException):
            pipeline.retrain_pd(listings, CUTOFF, version, prefix=prefix, trials=TRIALS)
    assert registry.champion(name) is None
    assert registry._move is real_move

    judged = Calls(registry.judge)
    monkeypatch.setattr(registry, "judge", judged)
    outcome = pipeline.retrain_pd(listings, CUTOFF, version, prefix=prefix, trials=TRIALS)
    assert outcome.reused
    assert judged.count == 0, "the decision taken before is carried out, not taken again"
    champion = registry.champion(name)
    assert champion is not None

    def state() -> tuple[Any, ...]:
        run = client.get_run(str(client.get_model_version(name, outcome.version).run_id))
        tags = {v.version: dict(v.tags) for v in client.search_model_versions(f"name='{name}'")}
        history = client.get_metric_history(run.info.run_id, "promotion.auc.new")
        return registry.champion(name), tags, dict(run.data.tags), len(history)

    before = state()
    verdict = registry.promote(
        name, outcome.version, validation, target="pd", baseline_version=None
    )
    assert judged.count == 0
    assert verdict.passed == outcome.verdict.passed
    assert verdict.rules == outcome.verdict.rules
    assert state() == before


# T16.6
def test_the_lgd_gets_the_terms_of_the_pd_and_the_same_models(
    local_mlflow: Path, data: tuple[pl.DataFrame, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    listings, version = data
    prefix = "t166-"
    lgd_calls = Calls(train_lgd)
    monkeypatch.setattr(pipeline, "train_lgd", lgd_calls)

    verdicts = pipeline.retrain(listings, CUTOFF, version, prefix=prefix, trials=TRIALS)

    frame = prepare_frame(listings)
    pd_direct = train_pd(frame, CUTOFF, SEED, trials=TRIALS)
    assert lgd_calls.count == 1
    assert lgd_calls.args[0][2] == pd_direct.covered_terms
    lgd_direct = train_lgd(frame, CUTOFF, pd_direct.covered_terms, SEED, trials=TRIALS)
    validation = frame.filter(pl.col(SPLIT) == "validation")
    for target, direct, predict in (
        ("pd", pd_direct.chosen, "predict_pd"),
        ("lgd", lgd_direct.chosen, "predict_lgd"),
    ):
        name = f"{prefix}{target}"
        challenger = registry.trained(name, version, COMMIT)["challenger"]
        stored = registry.load(name, challenger)
        np.testing.assert_allclose(
            getattr(stored, predict)(validation).to_numpy(),
            getattr(direct, predict)(validation).to_numpy(),
        )
        assert set(verdicts) == {"pd", "lgd"}


# T16.11 (E-103): in ECS every service starts at once, and a worker or clock that failed
# three starts in a row would never be started again.
def test_a_process_that_serves_waits_for_the_prefect_server_with_a_limit(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("PREFECT_API_URL", "http://prefect.local:4200/api/")
    asked: list[str] = []
    pauses: list[float] = []
    ticks = iter(range(0, 10_000, 5))

    def answers_on_the_fourth(url: str) -> bool:
        asked.append(url)
        return len(asked) == 4

    flows.wait_for_prefect(600, answers_on_the_fourth, pauses.append, lambda: next(ticks))
    assert asked == ["http://prefect.local:4200/api/health"] * 4
    assert pauses == [5, 5, 5]
    # A server that never answers fails the start at the limit, with its address.
    ticks = iter(range(0, 10_000, 5))
    with pytest.raises(RuntimeError, match=r"did not answer within 60 s: http://prefect\.local"):
        flows.wait_for_prefect(60, lambda _: False, lambda _: None, lambda: next(ticks))
    # The health is asked over HTTP: 200 is an answer; another code, no server or an address
    # that is not one is not.
    codes = iter([200, 503])

    class Health(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self.send_response(next(codes))
            self.end_headers()

        def log_message(self, *_: Any) -> None:
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), Health)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_port}/api/health"
        assert flows._answers(url)
        assert not flows._answers(url)
    finally:
        server.shutdown()
        server.server_close()
    assert not flows._answers(f"http://127.0.0.1:{server.server_port}/api/health")
    assert not flows._answers("not-an-address")
    # Both processes that serve deployments start through the shared start (D-234), which
    # waits for the server before it registers anything.
    for module in ("flows.py", "simulator/clock.py"):
        text = (Path(flows.__file__).parent / module).read_text()
        serve = text[text.index("def serve() -> None:") :]
        assert "start_serving(" in serve.split("\ndef ")[0], module
    order: list[str] = []
    monkeypatch.setattr(flows, "wait_for_prefect", lambda: order.append("wait"))

    def build() -> list[Any]:
        order.append("build")
        return []

    flows.start_serving(build, tmp_path / "ready")
    assert order == ["wait", "build"]


class _Deployment:
    """Stands for a RunnerDeployment: only ``apply``, which registers it on the server."""

    def __init__(self, flow_name: str, name: str, applied: list[str], fails: bool = False):
        self.flow_name, self.name, self._applied, self._fails = flow_name, name, applied, fails

    def apply(self) -> None:
        if self._fails:
            raise ConnectionError("the Prefect server did not answer")
        self._applied.append(f"{self.flow_name}/{self.name}")


# T16.12
def test_the_ready_file_comes_only_after_every_deployment_exists(tmp_path: Path) -> None:
    ready = tmp_path / "ready"
    applied: list[str] = []
    seen: list[bool] = []

    class Watched(_Deployment):
        def apply(self) -> None:
            seen.append(ready.exists())  # never written before every one is registered
            super().apply()

    flows.register(
        [Watched("advance", "advance", applied), Watched("replay", "replay", applied)], ready
    )
    assert seen == [False, False]
    assert applied == ["advance/advance", "replay/replay"]
    assert ready.read_text().split() == applied


# T16.12
def test_a_deployment_that_cannot_be_registered_leaves_no_ready_file(tmp_path: Path) -> None:
    ready = tmp_path / "ready"
    ready.write_text("monthly/monthly\n")  # left by an earlier start of the container
    applied: list[str] = []
    with pytest.raises(ConnectionError):
        flows.register(
            [_Deployment("advance", "advance", applied),
             _Deployment("replay", "replay", applied, fails=True)],
            ready,
        )  # fmt: skip
    assert not ready.exists()


# T16.12
def test_a_ready_file_left_by_an_earlier_start_is_gone_before_waiting(tmp_path: Path) -> None:
    # In compose a restarted container keeps its /tmp (E-130).
    ready = tmp_path / "ready"
    ready.write_text("monthly/monthly\n")
    applied: list[str] = []
    seen: list[bool] = []
    served = flows.start_serving(
        lambda: [_Deployment("monthly", "monthly", applied)],
        ready,
        wait=lambda: seen.append(ready.exists()),
    )
    assert seen == [False]  # not healthy while it waits for the Prefect server
    assert applied == ["monthly/monthly"]
    assert [f"{d.flow_name}/{d.name}" for d in served] == applied
    assert ready.read_text().split() == applied


# T16.12
def test_the_ready_file_is_the_one_the_health_checks_read() -> None:
    root = Path(__file__).parents[2]
    compose = (root / "docker-compose.yml").read_text()
    ecs = (root / "infra" / "system" / "services.tf").read_text()
    assert compose.count(str(flows.READY)) == 2  # worker and clock
    assert ecs.count(str(flows.READY)) == 2


def _closed_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])  # free again once closed: nothing listens there


# T16.15 (D-230): with the database down, the record of a task never fails the task
def test_with_the_database_down_a_recorded_task_ends_with_its_own_result(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    for key, value in {
        "POSTGRES_HOST": "127.0.0.1",
        "POSTGRES_PORT": str(_closed_port()),
        "POSTGRES_DB": "x",
        "POSTGRES_USER": "x",
        "POSTGRES_PASSWORD": "x",
    }.items():
        monkeypatch.setenv(key, value)  # fmt: skip
    monkeypatch.setattr(flows, "BEAT_SECONDS", 0.01)
    started = datetime.now(UTC)
    assert flows.start_task_run("load", "2014-01", started) is None
    with caplog.at_level("ERROR", logger="credit_risk.flows"):
        with flows.Beat(41):
            time.sleep(0.2)  # the beat fails and goes on beating
        flows.end_task_run(41, 1.0, None)

    @flows.recorded("load")
    def load(period: str) -> str:
        return f"loaded {period}"

    assert load(period="2014-01") == "loaded 2014-01"
    messages = [r.getMessage() for r in caplog.records]
    assert sum("could not say that task run 41 is alive" in m for m in messages) >= 2
    assert "could not record the end of task run 41" in messages


# T16.15 (D-230): the alert of a task that died names it and when it was last seen
def test_the_alert_of_a_dead_task_names_it() -> None:
    seen = datetime(2014, 2, 1, 10, 5, tzinfo=UTC)
    alert = alerts.task_killed(7, "monthly", "train-pd", seen.date(), seen.replace(minute=0), seen)
    assert (alert.kind, alert.severity, alert.version) == ("task_killed", "error", "7")
    assert (alert.flow, alert.task) == ("monthly", "train-pd")
    assert "died without ending" in alert.message
