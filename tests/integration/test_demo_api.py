"""T69.1 to T69.4: the read-only endpoints of the demo against the services of docker
compose (step 8.2, D-241 to D-243).

The story of a real loan, made up small: loans are listed and scored by the champions of
the time (PD, LGD and rule version 1), then a new pair (version 2) becomes champion. The
demo must answer each loan with what was stored then, score its changes with the models
of then, show the champion of now beside them, and leave every table but
``serving.requests`` exactly as it was.
"""

import os
import random
import uuid
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any

import mlflow
import psycopg
import pytest
from fastapi.testclient import TestClient
from mlflow import MlflowClient

from credit_risk import alerts, registry
from credit_risk.api.app import create_app
from credit_risk.api.champions import Holder, Registry
from credit_risk.api.scoring import Champions, frame_of, score
from credit_risk.api.store import Store
from credit_risk.buy_rule import NAME as RULE
from credit_risk.cleaning import clean_listings
from credit_risk.features import build_features
from credit_risk.settings import Settings
from tests.api_support import PREDICT_KEY, loan, rule, settings, toy_models

from .test_api import _register, _remove

pytestmark = pytest.mark.integration

PREDICT = {"X-API-Key": PREDICT_KEY}
#: Loans listed and scored while version 1 was champion.
LOANS = (72_001, 72_002, 72_003)
#: The threshold the flow computed for the month of the loans, for the pair of then: a
#: /predict now (pair 2) would alert that it is missing (D-225); the demo must not.
THRESHOLD = (
    "INSERT INTO serving.thresholds (month, investor, pd_version, lgd_version, rule_version,"
    " threshold, k, eligible) VALUES ('2015-03-01', 'model', '1', '1', '1', 0.05, 10, 100)"
)
#: What the demo shows of a stored prediction, by its column in serving.predictions.
RISK = ("pd", "lgd", "ead", "expected_loss", "el_rate", "expected_return", "reasons")


@dataclass(frozen=True)
class Story:
    prefix: str
    conninfo: str
    then: Champions
    now: Champions


@pytest.fixture(scope="module")
def story(settings: Settings, migrated_database: str) -> Iterator[Story]:
    mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", "http://localhost:5000"))
    prefix = f"test-demo-{uuid.uuid4().hex[:8]}-"
    first, second = toy_models(), toy_models(seed=29)
    conninfo = settings.postgres_conninfo().replace(
        f"dbname={settings.postgres_db}", f"dbname={migrated_database}"
    )
    try:
        assert _register(f"{prefix}pd", first[0]) == "1"
        assert _register(f"{prefix}lgd", first[1]) == "1"
        assert _register(f"{prefix}{RULE}", rule("1", "1")) == "1"
        with psycopg.connect(conninfo, autocommit=True) as conn:
            conn.execute(
                "TRUNCATE serving.purchases, serving.predictions, serving.requests,"
                " serving.thresholds"
            )
            conn.execute(THRESHOLD)
        with _client(prefix, conninfo) as client:
            for loan_id in LOANS:
                answer = client.post("/predict", json=loan(loan_id), headers=PREDICT)
                assert answer.status_code == 200, answer.text
        # A new pair becomes champion, as after a retraining.
        assert _register(f"{prefix}pd", second[0]) == "2"
        assert _register(f"{prefix}lgd", second[1]) == "2"
        assert _register(f"{prefix}{RULE}", rule("2", "2")) == "2"
        then = Champions(first[0], first[1], "1", "1", rule("1", "1"), "1")
        now = Champions(second[0], second[1], "2", "2", rule("2", "2"), "2")
        yield Story(prefix, conninfo, then, now)
    finally:
        _remove(prefix)


def _client(prefix: str, conninfo: str) -> TestClient:
    holder = Holder(Registry(prefix), alert=alerts.record)
    app = create_app(settings(model_prefix=prefix), holder, Store(conninfo, 4), polling=False)
    return TestClient(app)


def _stored(story: Story, loan_id: int) -> dict[str, Any]:
    with psycopg.connect(story.conninfo) as conn:
        cur = conn.execute(
            f"SELECT {', '.join(RISK)}, pd_version, lgd_version, rule_version, request"  # noqa: S608
            " FROM serving.predictions WHERE loan_id = %s ORDER BY prediction_id LIMIT 1",
            (loan_id,),
        )
        row = cur.fetchone()
    assert row is not None
    return dict(
        zip([*RISK, "pd_version", "lgd_version", "rule_version", "request"], row, strict=True)
    )


def _scored(champions: Champions, item: dict[str, Any]) -> dict[str, Any]:
    raw = frame_of([item])
    s = score(champions, clean_listings(raw), raw)[0]
    return {k: getattr(s, k) for k in RISK} | {"features": s.features}


# T69.1
def test_a_loan_shows_what_the_system_answered_then(story: Story) -> None:
    loan_id = LOANS[0]
    stored = _stored(story, loan_id)
    with _client(story.prefix, story.conninfo) as client:
        # The champion of now scores the loan too: a second row, which must not be shown.
        assert client.post("/predict", json=loan(loan_id), headers=PREDICT).status_code == 200
        answer = client.get(f"/demo/loans/{loan_id}")
    assert answer.status_code == 200, answer.text
    body = answer.json()
    assert {k: body["at_the_time"][k] for k in RISK} == {k: stored[k] for k in RISK}
    assert body["at_the_time"]["versions"] == {"pd": "1", "lgd": "1", "buy_rule": "1"}
    assert body["listed"] == "2015-03-01"
    # The champion of now, scored on the same listing and never saved again.
    expected = _scored(story.now, loan(loan_id))
    assert {k: body["champion"][k] for k in RISK} == {k: expected[k] for k in RISK}
    assert body["champion"]["versions"] == {"pd": "2", "lgd": "2", "buy_rule": "2"}
    assert body["champion"]["pd"] != body["at_the_time"]["pd"]
    assert body["inputs"]["annual_inc"] == float(loan(loan_id)["annual_inc"])


# T69.2
def test_what_if_with_nothing_changed_is_the_stored_answer(story: Story) -> None:
    loan_id = LOANS[1]
    stored = _stored(story, loan_id)
    with _client(story.prefix, story.conninfo) as client:
        same = client.post("/demo/what-if", json={"loan_id": loan_id}).json()
        shown = client.get(f"/demo/loans/{loan_id}").json()
        poorer = client.post(
            "/demo/what-if", json={"loan_id": loan_id, "changes": {"annual_inc": 21_000}}
        ).json()
    # Bit for bit: the same code as /predict on the listing as it was delivered.
    assert {k: same["at_the_time"][k] for k in RISK} == {k: stored[k] for k in RISK}
    assert same["champion"] == shown["champion"]
    # A change of income: every feature is that of the changed listing, as build_features
    # computes it, and the risk is that of the models of then on it.
    item = {**loan(loan_id), "annual_inc": "21000.0"}
    expected = build_features(clean_listings(frame_of([item]))).to_dicts()[0]
    expected.pop("id")
    assert poorer["features"] == expected
    assert poorer["inputs"]["annual_inc"] == 21_000.0
    then = _scored(story.then, item)
    assert {k: poorer["at_the_time"][k] for k in RISK} == {k: then[k] for k in RISK}
    assert {k: poorer["champion"][k] for k in RISK} == {
        k: v for k, v in _scored(story.now, item).items() if k in RISK
    }


def _fingerprint(conninfo: str) -> dict[str, tuple[int, str | None]]:
    """Rows and a hash of the content of every table of the database but the requests."""
    with psycopg.connect(conninfo) as conn:
        tables = conn.execute(
            "SELECT table_schema, table_name FROM information_schema.tables"
            " WHERE table_type = 'BASE TABLE'"
            " AND table_schema NOT IN ('pg_catalog', 'information_schema')"
            " ORDER BY 1, 2"
        ).fetchall()
        out = {}
        for schema, table in tables:
            if (schema, table) == ("serving", "requests"):
                continue
            row = conn.execute(
                f"SELECT count(*), md5(string_agg(t::text, '|' ORDER BY t::text))"  # noqa: S608
                f' FROM "{schema}"."{table}" t'
            ).fetchone()
            assert row is not None
            out[f"{schema}.{table}"] = (row[0], row[1])
    return out


# T69.3
def test_a_hundred_demo_calls_change_nothing_but_the_requests(story: Story) -> None:
    before = _fingerprint(story.conninfo)
    assert {"serving.predictions", "serving.purchases", "serving.thresholds", "ops.alerts",
            "monitoring.business", "monitoring.business_scores"} <= set(before)  # fmt: skip
    assert before["serving.predictions"][0] > 0
    with psycopg.connect(story.conninfo) as conn:
        requests_before = conn.execute("SELECT count(*) FROM serving.requests").fetchone()
    pick = random.Random(69)  # noqa: S311 - a fixed mix of calls, not a secret
    calls = []
    with _client(story.prefix, story.conninfo) as client:
        for i in range(100):
            loan_id = pick.choice(LOANS)
            match i % 5:
                case 0:
                    calls.append(client.get(f"/demo/loans/{loan_id}"))
                case 1:
                    calls.append(client.get("/demo/loans/1"))  # never scored: 404
                case 2 | 3:
                    changes = {
                        "annual_inc": pick.randint(5, 300) * 1_000,
                        "fico": pick.randint(620, 840),
                        "dti": pick.uniform(0, 40),
                    }
                    calls.append(
                        client.post("/demo/what-if", json={"loan_id": loan_id, "changes": changes})
                    )
                case _:
                    calls.append(
                        client.post(
                            "/demo/what-if", json={"loan_id": loan_id, "changes": {"grade": "A"}}
                        )
                    )
    assert sorted({c.status_code for c in calls}) == [200, 404, 422]
    assert _fingerprint(story.conninfo) == before
    with psycopg.connect(story.conninfo) as conn:
        new = conn.execute(
            "SELECT endpoint, count(*) FROM serving.requests"
            " WHERE request_id = ANY(%s::uuid[]) GROUP BY endpoint ORDER BY endpoint",
            ([c.headers["X-Request-ID"] for c in calls],),
        ).fetchall()
        requests_after = conn.execute("SELECT count(*) FROM serving.requests").fetchone()
    assert new == [("/demo/loans", 40), ("/demo/what-if", 60)]
    assert requests_before is not None
    assert requests_after == (requests_before[0] + 100,)


# T69.4
def test_the_models_of_the_time_answer_even_after_the_champion_changed(story: Story) -> None:
    loan_id = LOANS[2]
    with _client(story.prefix, story.conninfo) as client:
        health = client.get("/health").json()
        answer = client.post(
            "/demo/what-if", json={"loan_id": loan_id, "changes": {"fico": 780}}
        ).json()
        again = client.post(
            "/demo/what-if", json={"loan_id": loan_id, "changes": {"fico": 780}}
        ).json()
    # The aliases point to version 2 only: version 1 is read from the registry by number.
    assert health["models"] == {"pd": "2", "lgd": "2", "buy_rule": "2"}
    assert (
        MlflowClient().get_model_version_by_alias(f"{story.prefix}pd", registry.CHAMPION).version
        == "2"
    )
    stored = _stored(story, loan_id)
    assert answer["at_the_time"]["versions"] == {
        "pd": stored["pd_version"], "lgd": stored["lgd_version"], "buy_rule": stored["rule_version"]
    }  # fmt: skip
    item = {**loan(loan_id), "fico_range_low": "778.0", "fico_range_high": "782.0"}
    then = _scored(story.then, item)
    assert {k: answer["at_the_time"][k] for k in RISK} == {k: then[k] for k in RISK}
    assert answer["at_the_time"]["pd"] != _scored(story.now, item)["pd"]
    assert again == {**answer, "request_id": again["request_id"]}
