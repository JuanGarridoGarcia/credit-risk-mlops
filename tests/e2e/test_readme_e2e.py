"""T38.3: the whole system on the made-up world, following only the README (D-176, D-177),
approved by Juan on 2026-11-29.

The test runs, in the repository and in order, the commands of the block of the README
marked ``e2e`` (``tests/readme_support.py``, T38.4), and then looks at what the system left:
the clock, the data, the registry, the API, the investor, the monitoring, the task runs and
Grafana. It needs an empty system: ``make test-e2e`` starts from ``docker compose down -v``,
and CI runs it on a fresh runner (job ``e2e``).
"""

import os
import shlex
import subprocess
import time
from datetime import date
from pathlib import Path
from typing import Any, Final

import httpx
import psycopg
import pytest
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException

from tests.api_support import loan
from tests.readme_support import commands

pytestmark = pytest.mark.e2e

ROOT: Final = Path(__file__).parents[2]
#: The months the README's replay lives, from the first month of the made-up world.
MONTHS: Final = [date(2012, m, 1) for m in (1, 2, 3, 4)]
#: Months the investor scores: from the month after the first (D-127).
SERVED: Final = MONTHS[1:]
DASHBOARDS: Final = {"credit-risk-system", "credit-risk-data", "credit-risk-model"}
#: The listing months found in each layer, through the load that brought them.
LOADED: Final = {
    "raw": "SELECT DISTINCT l.period FROM ops.ingest_log l JOIN raw.listings USING (load_id)",
    "clean": "SELECT DISTINCT l.period FROM ops.ingest_log l JOIN clean.listings USING (load_id)",
}
#: Each command of the README, at most (the build is the slowest on a fresh runner).
COMMAND_SECONDS: Final = 1200


def _env() -> dict[str, str]:
    """``.env`` as the Makefile loads it, after ``make install`` and ``make synthetic``."""
    values = {}
    for line in (ROOT / ".env").read_text().splitlines():
        if line.strip() and not line.lstrip().startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    return values


@pytest.fixture(scope="module")
def system() -> dict[str, str]:
    """Run the README's block, one command after the other; stop at the first that fails."""
    for command in commands():
        started = time.perf_counter()
        done = subprocess.run(
            shlex.split(command), cwd=ROOT, capture_output=True, text=True,
            timeout=COMMAND_SECONDS, check=False,
        )  # fmt: skip
        seconds = time.perf_counter() - started
        print(f"{command}: exit {done.returncode} in {seconds:.0f} s")
        assert done.returncode == 0, (
            f"{command} failed:\n{done.stdout[-4000:]}\n{done.stderr[-4000:]}"
        )
    env = _env()
    os.environ["MLFLOW_TRACKING_URI"] = env.get("MLFLOW_TRACKING_URI", "http://localhost:5000")
    return env


def _db(env: dict[str, str]) -> psycopg.Connection[Any]:
    return psycopg.connect(
        host="localhost", port=int(env.get("POSTGRES_PORT", "5432")), dbname=env["POSTGRES_DB"],
        user=env["POSTGRES_USER"], password=env["POSTGRES_PASSWORD"], autocommit=True,
    )  # fmt: skip


def _rows(env: dict[str, str], query: str, *args: Any) -> list[tuple[Any, ...]]:
    with _db(env) as conn:
        return conn.execute(query, args).fetchall()


# T38.3
def test_the_clock_is_at_the_last_month_of_the_readme(system: dict[str, str]) -> None:
    assert _rows(system, "SELECT month FROM sim.clock") == [(MONTHS[-1],)]
    assert system["SIM_T0"] == "2012-01"


def test_every_month_passed_validation_and_is_in_raw_and_clean(system: dict[str, str]) -> None:
    failed = _rows(
        system, "SELECT stream, layer, period FROM ops.ingest_log WHERE status = 'failed'"
    )
    assert failed == []
    for layer, query in LOADED.items():
        found = {period for (period,) in _rows(system, query)}
        assert set(MONTHS) <= found, (layer, sorted(found))


def test_there_is_a_champion_pd_and_lgd(system: dict[str, str]) -> None:
    client = MlflowClient()
    for name in ("pd", "lgd"):
        try:
            client.get_model_version_by_alias(name, "champion")
        except MlflowException as error:
            pytest.fail(f"no champion of {name}: {error}")


def test_the_api_answers_and_stores_the_prediction(system: dict[str, str]) -> None:
    url = system.get("API_URL", "http://localhost:8000")
    with httpx.Client(base_url=url, trust_env=False, timeout=30) as api:
        assert api.get("/health").status_code == 200
        answer = api.post(
            "/predict", json=loan(990_001, date(2012, 4, 1)),
            headers={"X-API-Key": system["API_PREDICT_KEY"]},
        )  # fmt: skip
    assert answer.status_code == 200, answer.text
    body = answer.json()
    assert 0 < body["pd"] < 1, body
    assert 0 <= body["lgd"] <= 1, body
    stored = _rows(
        system, "SELECT pd, lgd FROM serving.predictions WHERE prediction_id = %s",
        body["prediction_id"],
    )  # fmt: skip
    assert stored == [(pytest.approx(body["pd"]), pytest.approx(body["lgd"]))]


def test_the_investor_bought(system: dict[str, str]) -> None:
    [(bought,)] = _rows(system, "SELECT count(*) FROM serving.purchases")
    assert bought > 0


def test_every_month_served_has_its_monitoring(system: dict[str, str]) -> None:
    found = {p for (p,) in _rows(system, "SELECT DISTINCT period FROM monitoring.drift")}
    assert set(SERVED) <= found, sorted(found)


def test_no_task_failed(system: dict[str, str]) -> None:
    states = dict(_rows(system, "SELECT state, count(*) FROM ops.task_runs GROUP BY state"))
    assert states.get("completed", 0) > 0
    assert set(states) == {"completed"}, states


def test_grafana_answers_through_its_read_only_role(system: dict[str, str]) -> None:
    url = system.get("GRAFANA_URL", "http://localhost:3000")
    auth = ("admin", system["GRAFANA_ADMIN_PASSWORD"])
    with httpx.Client(base_url=url, auth=auth, trust_env=False, timeout=30) as grafana:
        assert grafana.get("/api/health").status_code == 200
        found = {d["uid"] for d in grafana.get("/api/search", params={"type": "dash-db"}).json()}
        assert found >= DASHBOARDS, found
        health = grafana.get("/api/datasources/uid/credit-risk-postgres/health")
    assert health.status_code == 200, health.text
    assert health.json()["status"] == "OK"
