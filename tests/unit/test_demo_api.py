"""T69.6 to T69.8 and T71.5: the read-only endpoints of the demo on made-up models (step 8.2).

The registry is a dictionary and the store keeps its promises in memory, as in T18; the
same endpoints against the real Postgres and MLflow are in
``tests/integration/test_demo_api.py`` (T69.1 to T69.4).
"""

import json
import logging
import shutil
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.routing import APIRoute
from fastapi.staticfiles import StaticFiles
from fastapi.testclient import TestClient
from starlette.routing import Mount

from credit_risk.api.app import RECORDED
from credit_risk.api.demo import EDITABLE, ContractError, LoadError, Versions, changed, rescore
from credit_risk.contracts import LISTING_COLUMNS
from credit_risk.model import LGDModel, PDModel
from tests.api_support import loan, rule, settings
from tests.api_support import toy_models as _toy_models
from tests.unit.test_api import PREDICT, Api

#: A value inside the limits of each value a visitor may change.
INSIDE = {"annual_inc": 45_000, "fico": 712, "inq_last_6mths": 3, "dti": 22.5, "loan_amnt": 15_000}
#: Just outside the limits, on each side.
OUTSIDE = {
    "annual_inc": (999, 1_000_001),
    "fico": (299, 851),
    "inq_last_6mths": (-1, 21),
    "dti": (-0.1, 100.1),
    "loan_amnt": (999, 40_001),
}
LOAN = 71_001


@pytest.fixture(scope="module")
def models() -> tuple[PDModel, LGDModel]:
    return _toy_models()


@pytest.fixture
def api(models: tuple[PDModel, LGDModel]) -> Iterator[tuple[Api, TestClient]]:
    a = Api(models, settings())
    with TestClient(a.app) as client:
        assert client.post("/predict", json=loan(LOAN), headers=PREDICT).status_code == 200
        yield a, client


def _what_if(client: TestClient, changes: dict[str, Any]) -> Any:
    return client.post("/demo/what-if", json={"loan_id": LOAN, "changes": changes})


# T69.6
def test_only_the_five_values_can_be_changed(api: tuple[Api, TestClient]) -> None:
    a, client = api
    assert EDITABLE == ("annual_inc", "fico", "inq_last_6mths", "dti", "loan_amnt")
    for name, value in INSIDE.items():
        answer = _what_if(client, {name: value})
        assert answer.status_code == 200, (name, answer.text)
        assert answer.json()["inputs"][name] == value
    assert _what_if(client, INSIDE).json()["inputs"] == {k: float(v) for k, v in INSIDE.items()}
    # Every other column of the listing, whatever its value, is refused.
    others = [c for c in LISTING_COLUMNS if c not in EDITABLE]
    assert {"int_rate", "grade", "term", "fico_range_low", "id", "emp_title"} <= set(others)
    for column in others:
        answer = _what_if(client, {column: 1})
        assert answer.status_code == 422, column
        assert answer.json()["errors"][0]["column"] == column
    assert _what_if(client, {"income": 1}).status_code == 422
    assert client.post("/demo/what-if", json={"loan_id": LOAN, "x": 1}).status_code == 422
    for name, (low, high) in OUTSIDE.items():
        assert _what_if(client, {name: low}).status_code == 422, name
        assert _what_if(client, {name: high}).status_code == 422, name
    for bad in ("45000", [1], True):
        assert _what_if(client, {"annual_inc": bad}).status_code == 422, bad
    assert _what_if(client, {"inq_last_6mths": 1.5}).status_code == 422
    # Each refusal is recorded as a rejected request of the endpoint, like /predict.
    refused = [r for r in a.store.requests if r.status == 422]
    assert refused
    assert {r.endpoint for r in refused} == {"/demo/what-if"}
    assert all(r.rejected == 1 for r in refused)


# T69.6: past the limits, the rules of the delivery contract, the same as /predict.
def test_a_changed_listing_goes_through_the_rules_of_the_contract(
    models: tuple[PDModel, LGDModel],
) -> None:
    a = Api(models, settings())
    champions = a.holder
    champions.refresh()
    item = changed({k: v for k, v in loan(LOAN).items() if v is not None}, {"annual_inc": 50_000.0})
    assert item["annual_inc"] == "50000.0"
    fico = changed({"fico_range_low": "690", "fico_range_high": "694"}, {"fico": 700.0})
    assert (fico["fico_range_low"], fico["fico_range_high"]) == ("698.0", "702.0")
    with pytest.raises(ContractError) as refused:
        rescore(champions.current, {**item, "term": " 72 months"})
    assert [e["column"] for e in refused.value.errors] == ["term"]


# T69.7
def test_the_models_of_the_time_are_kept_in_a_bounded_cache(
    models: tuple[PDModel, LGDModel],
) -> None:
    a = Api(models, settings())
    loads: list[tuple[str, str]] = []
    load = a.registry.load

    def counted(kind: str, version: str) -> Any:
        loads.append((kind, version))
        return load(kind, version)

    a.registry.load = counted  # type: ignore[method-assign]
    for v in range(2, 30):
        a.registry.put("pd", str(v), models[0], champion=False)
    cache = Versions(a.registry, size=5)
    for v in range(2, 30):
        cache.get("pd", str(v))
        assert len(cache) <= 5
    assert len(cache) == 5
    cache.get("pd", "29")  # kept: no new load
    assert loads.count(("pd", "29")) == 1
    cache.get("pd", "2")  # the oldest went first: loaded again
    assert loads.count(("pd", "2")) == 2
    # Something that is not a model of its kind is refused, as by the holder.
    a.registry.put("pd", "x", rule(), champion=False)
    with pytest.raises(LoadError, match="not a PDModel"):
        cache.get("pd", "x")


# T69.7
def test_a_version_that_cannot_be_loaded_answers_503_and_changes_nothing(
    models: tuple[PDModel, LGDModel],
) -> None:
    a = Api(models, settings())
    with TestClient(a.app) as client:
        assert client.post("/predict", json=loan(LOAN), headers=PREDICT).status_code == 200
        a.registry.broken.add(("pd", "1"))
        before = a.holder.current
        answer = client.post("/demo/what-if", json={"loan_id": LOAN})
        assert answer.status_code == 503
        assert "could not load the pd model version 1" in answer.text
        assert a.holder.current is before
        assert a.alerts == []  # a model of the time is not a champion: no alert
        # The system goes on answering with its champions.
        assert client.post("/predict", json=loan(LOAN + 1), headers=PREDICT).status_code == 200
        assert client.get("/health").status_code == 200
        assert client.get(f"/demo/loans/{LOAN}").status_code == 200  # stored, no loading
        assert client.get("/demo/loans/1").status_code == 404


# T69.8
def test_the_demo_opens_nothing_else(api: tuple[Api, TestClient]) -> None:
    _, client = api
    for path, body in (
        ("/predict", loan(LOAN)),
        ("/predict/batch", {"loans": [loan(LOAN)]}),
        ("/purchases", {"purchases": [{"order_id": "o", "prediction_id": 1, "amount": 25}]}),
        ("/admin/reload", None),
    ):
        assert client.post(path, json=body).status_code == 401, path
    # The live site (D-260): its pages and files, read only, are open; the password in front
    # of them is CloudFront's.
    # Guard: every route of the application needs a key, except a closed list that only
    # reads; a new open route must be added here on purpose.
    app = client.app
    open_routes = set()
    for route in app.routes:  # type: ignore[attr-defined]
        if not isinstance(route, APIRoute):
            continue
        keyed = any(d.call.__name__ == "check" for d in route.dependant.dependencies if d.call)
        if not keyed:
            open_routes.add((route.path, tuple(sorted(route.methods or ()))))
    assert open_routes == {
        ("/health", ("GET",)),
        ("/health/live", ("GET",)),
        ("/demo/loans/{loan_id}", ("GET",)),
        ("/demo/what-if", ("POST",)),
        ("/", ("GET", "HEAD")),
        ("/{page}.html", ("GET", "HEAD")),
        ("/data/site.json", ("GET", "HEAD")),
    }
    mounts = {
        route.path: route.app
        for route in app.routes  # type: ignore[attr-defined]
        if isinstance(route, Mount)
    }
    assert set(mounts) == {"/assets", "/data"}
    assert all(isinstance(files, StaticFiles) for files in mounts.values())
    assert {"/demo/loans", "/demo/what-if"} <= RECORDED


# T71.5
def test_without_the_site_the_api_starts_warns_and_answers_the_same(
    models: tuple[PDModel, LGDModel], tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    def answers(folder: Path) -> tuple[dict[str, Any], TestClient]:
        with TestClient(Api(models, settings(site_dir=folder)).app) as client:
            asked = {
                "alive": client.get("/health/live"),
                "no key": client.post("/predict", json=loan(LOAN)),
                "scored": client.post("/predict", json=loan(LOAN), headers=PREDICT),
                "what if": _what_if(client, {"fico": 700}),
                "unknown": client.get("/none"),
            }
        # The id of a request is the only thing that changes from one call to the next.
        own = {"request_id"}
        return {
            name: (a.status_code, {k: v for k, v in a.json().items() if k not in own})
            for name, a in asked.items()
        }, client

    site = tmp_path / "web"
    shutil.copytree("web", site)
    with caplog.at_level(logging.WARNING):
        with_site, client = answers(site)
        assert "no demo site" not in caplog.text
        without, bare = answers(tmp_path / "nothing")
        assert f"no demo site in {tmp_path / 'nothing'}" in caplog.text
    assert [status for status, _ in without.values()] == [200, 401, 200, 200, 404]
    for name in ("alive", "no key", "what if", "unknown"):
        assert without[name] == with_site[name], name
    assert without["scored"][1]["pd"] == with_site["scored"][1]["pd"]
    for page in ("/", "/index.html", "/data/site.json", "/assets/site.css"):
        assert bare.get(page).status_code == 404, page

    # With it, the pages are those there at start: one written later is not served.
    pages = sorted(path.name for path in site.glob("*.html"))
    assert len(pages) == 5
    (site / "later.html").write_text("later")
    for name in pages:
        assert client.get(f"/{name}").content == (site / name).read_bytes(), name
    assert client.get("/").content == (site / "index.html").read_bytes()
    assert client.get("/later.html").status_code == 404
    assert client.get("/data/site.json").json() == json.loads(
        (site / "data" / "site.json").read_text()
    ) | {"live": True}
