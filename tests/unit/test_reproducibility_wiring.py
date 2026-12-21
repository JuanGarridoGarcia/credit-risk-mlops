"""T38.6: the real path up to T0 runs on every pull request, from a cache of the real file
that cannot hold another file (D-254, E-143), approved by Juan on 2026-12-21.
"""

import re
from pathlib import Path
from typing import Any

import yaml

from credit_risk.simulator.io import SOURCE_SHA256

ROOT = Path(__file__).parents[2]
WORKFLOWS = ROOT / ".github" / "workflows"


def _load(name: str) -> dict[str, Any]:
    loaded: dict[Any, Any] = yaml.safe_load((WORKFLOWS / name).read_text())
    # YAML 1.1 reads the key "on" as True.
    loaded["on"] = loaded.pop(True, loaded.get("on"))
    workflow: dict[str, Any] = loaded
    return workflow


def _source() -> str:
    found = re.search(r"^SOURCE := (\S+)$", (ROOT / "Makefile").read_text(), flags=re.MULTILINE)
    assert found, "the Makefile names the real file"
    return found.group(1)


def _test_steps(job: dict[str, Any]) -> list[dict[str, Any]]:
    return [s for s in job["steps"] if "pytest -m reproducibility" in s.get("run", "")]


# T38.6
def test_every_pull_request_follows_the_real_path_from_a_cache_of_the_checked_file() -> None:
    ci = _load("ci.yml")
    assert "pull_request" in ci["on"]
    job = ci["jobs"]["reproducibility"]
    # Forks have no secret: the job runs for every pull request of the repository and on main.
    assert job["if"] == (
        "github.event_name != 'pull_request' || "
        "github.event.pull_request.head.repo.full_name == github.repository"
    )
    (test,) = _test_steps(job)
    assert test["env"]["KAGGLE_API_TOKEN"] == "${{ secrets.KAGGLE_API_TOKEN }}"
    caches = [s for s in job["steps"] if str(s.get("uses", "")).startswith("actions/cache@")]
    assert len(caches) == 1
    (cache,) = caches
    # The file the Makefile downloads, keyed by the hash the code checks it with when read.
    assert cache["with"]["path"] == _source()
    assert cache["with"]["key"] == f"lending-club-{SOURCE_SHA256}"
    assert job["steps"].index(cache) < job["steps"].index(test)
    assert "reproducibility" in ci["jobs"]["publish"]["needs"]


def test_the_weekly_run_downloads_the_real_file_without_a_cache() -> None:
    weekly = _load("reproducibility.yml")
    assert set(weekly["on"]) == {"schedule", "workflow_dispatch"}
    (job,) = weekly["jobs"].values()
    assert len(_test_steps(job)) == 1
    for step in job["steps"]:
        assert not str(step.get("uses", "")).startswith("actions/cache@"), step
