"""T38.1, T38.2: the simulated world from the environment and the made-up world (D-177),
approved by Juan on 2026-11-29."""

import hashlib
from datetime import date
from pathlib import Path

import pytest
from pydantic import ValidationError

from credit_risk.simulator import synthetic
from credit_risk.simulator.clock import T0, World, WorldSettings, publish_task
from credit_risk.simulator.core import SourceError
from credit_risk.simulator.io import SOURCE_SHA256

VARIABLES = ("SIM_SOURCE", "SIM_SOURCE_SHA256", "SIM_T0")
#: Small enough to write in a unit test, long enough to hold a month after T0.
UNTIL = date(2012, 2, 1)


@pytest.fixture(autouse=True)
def _no_world_variables(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in VARIABLES:
        monkeypatch.delenv(name, raising=False)


# T38.1
def test_without_variables_the_world_is_the_real_one(monkeypatch: pytest.MonkeyPatch) -> None:
    settings = WorldSettings()
    assert settings.world() == World()
    assert settings.world().source == "data/raw/accepted_2007_to_2018Q4.csv.gz"
    assert settings.world().source_sha256 == SOURCE_SHA256
    assert settings.sim_t0 == T0 == "2014-01"
    # Empty variables, as compose passes them when .env leaves them empty, are unset too.
    for name in VARIABLES:
        monkeypatch.setenv(name, "")
    assert WorldSettings().world() == World()
    assert WorldSettings().sim_t0 == "2014-01"


def test_with_variables_the_world_is_the_one_given(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SIM_SOURCE", "data/raw/synthetic.csv.gz")
    monkeypatch.setenv("SIM_SOURCE_SHA256", "a" * 64)
    monkeypatch.setenv("SIM_T0", "2012-01")
    settings = WorldSettings()
    world = settings.world()
    assert world.source == "data/raw/synthetic.csv.gz"
    assert world.source_sha256 == "a" * 64
    assert settings.sim_t0 == "2012-01"
    # Another source never shares the cache of the real one.
    assert world.cache != World().cache


@pytest.mark.parametrize("t0", ["2012-1", "2012-13", "12-2012", "2012-01-01", "Jan-2012"])
def test_a_first_month_that_is_not_a_month_is_refused(
    monkeypatch: pytest.MonkeyPatch, t0: str
) -> None:
    monkeypatch.setenv("SIM_T0", t0)
    with pytest.raises(ValidationError, match="sim_t0"):
        WorldSettings()


def test_a_hash_that_does_not_match_publishes_nothing(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("SIM_SOURCE_SHA256", "not a hash")
    with pytest.raises(ValidationError, match="sim_source_sha256"):
        WorldSettings()
    source = tmp_path / "made_up.csv.gz"
    synthetic.write_source(source, until=UNTIL)
    monkeypatch.setenv("SIM_SOURCE", str(source))
    monkeypatch.setenv("SIM_SOURCE_SHA256", "0" * 64)
    world = WorldSettings().world().model_copy(update={"cache": str(tmp_path / "cache")})
    landing = tmp_path / "landing"
    with pytest.raises(SourceError, match="does not match"):
        publish_task.fn("2012-01", world, str(landing), history=True)
    assert not landing.exists() or not any(landing.rglob("*"))


# T38.2
def test_the_made_up_world_is_the_same_byte_for_byte_with_the_same_seed(tmp_path: Path) -> None:
    first, again, other = tmp_path / "a.csv.gz", tmp_path / "b.csv.gz", tmp_path / "c.csv.gz"
    sha = synthetic.write_source(first, 0, until=UNTIL)
    assert synthetic.write_source(again, 0, until=UNTIL) == sha
    assert first.read_bytes() == again.read_bytes()
    assert sha == hashlib.sha256(first.read_bytes()).hexdigest()
    assert synthetic.write_source(other, 1, until=UNTIL) != sha


def test_make_synthetic_writes_the_file_and_points_env_at_it(tmp_path: Path) -> None:
    env = tmp_path / ".env"
    env.write_text("POSTGRES_DB=credit_risk\nSIM_SOURCE=\nSIM_SOURCE_SHA256=\nSIM_T0=\n")
    path = tmp_path / "raw" / "synthetic.csv.gz"
    values = synthetic.main(["--path", str(path), "--env", str(env)])
    assert path.exists()
    assert values == {
        "SIM_SOURCE": str(path),
        "SIM_SOURCE_SHA256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "SIM_T0": "2012-01",
    }
    lines = env.read_text().splitlines()
    assert lines[0] == "POSTGRES_DB=credit_risk"
    assert sorted(lines[1:]) == sorted(f"{k}={v}" for k, v in values.items())
    # Twice gives the same file and the same .env: nothing is added a second time.
    synthetic.main(["--path", str(path), "--env", str(env)])
    assert env.read_text().splitlines() == lines
    # The tests that use the made-up source take it from the package.
    tests = Path(__file__).parents[1]
    assert not (tests / "synthetic_source.py").exists()
    assert not (tests / "valid_rows.py").exists()
