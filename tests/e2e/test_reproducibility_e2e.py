"""T38.5: the real file, up to T0, gives the published results again (D-176), approved by
Juan on 2026-11-29.

The test runs, in the repository and in order, the commands of the block of the README
marked ``repro``: the real file of Kaggle, the system from nothing, and the simulation up to
T0, where the first models are trained. Then it compares what the system left
(``tests/e2e/reproducibility.py``) with the reference committed in
``reports/reproducibility/t0.json``. It needs an empty system and the Kaggle token:
``make test-reproducibility`` starts from ``docker compose down -v``, and the workflow
``reproducibility.yml`` runs it every Monday on a fresh runner.
"""

import json
import os
from typing import Any, Final

import pytest

from tests.e2e.reproducibility import REFERENCE, observed
from tests.readme_support import run

pytestmark = pytest.mark.reproducibility

#: Each command of the README, at most (the download of 1.6 GB is the slowest).
COMMAND_SECONDS: Final = 1800


@pytest.fixture(scope="module")
def found() -> dict[str, Any]:
    """Run the README's block, then read what the system left at T0."""
    env = run("repro", COMMAND_SECONDS)
    # What the Makefile loads from .env, for Settings and MLflow in this process.
    for name, value in env.items():
        os.environ.setdefault(name, value)
    os.environ.setdefault("MLFLOW_TRACKING_URI", "http://localhost:5000")
    return observed()


@pytest.fixture(scope="module")
def reference() -> dict[str, Any]:
    reference: dict[str, Any] = json.loads(REFERENCE.read_text())
    return reference


# T38.5
def test_the_training_set_of_t0_is_the_published_one(
    found: dict[str, Any], reference: dict[str, Any]
) -> None:
    assert found["training_sets"] == reference["training_sets"]


def test_the_champions_are_the_published_ones(
    found: dict[str, Any], reference: dict[str, Any]
) -> None:
    assert found["champions"] == reference["champions"]


def test_every_metric_of_every_run_is_the_published_one(
    found: dict[str, Any], reference: dict[str, Any]
) -> None:
    assert sorted(found["runs"]) == sorted(reference["runs"])
    for name, metrics in reference["runs"].items():
        assert found["runs"][name] == metrics, name
