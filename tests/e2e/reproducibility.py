"""What a fresh system leaves at T0 on the real file, the reference of T38.5 (D-176).

``observed`` reads, from the database of ``.env`` and its MLflow server, the training set
of T0 (its version, which is the hash of its rows, and its sizes; not the hash of its
files, which holds the version of Polars that wrote them, E-089), every metric of every run
rounded to 4 decimals, and the run behind each champion. ``python -m
tests.e2e.reproducibility --write`` writes it to ``reports/reproducibility/t0.json``, the
file T38.5 compares a new run with; it was written from a run of the README's block marked
``repro`` and checked by hand against the published results of T0 in ``docs/technical.md``.
"""

import argparse
import json
from pathlib import Path
from typing import Any, Final

import psycopg
from mlflow import MlflowClient

from credit_risk.settings import Settings

REFERENCE: Final = Path(__file__).parents[2] / "reports" / "reproducibility" / "t0.json"
DECIMALS: Final = 4
CHAMPIONS: Final = ("pd", "lgd", "buy_rule")


def observed() -> dict[str, Any]:
    """The training set, the metrics and the champions of the system as it is now."""
    with psycopg.connect(Settings().postgres_conninfo()) as conn:
        sets = conn.execute(
            "SELECT version, cutoff::text, rows_train, rows_validation "
            "FROM ops.training_sets ORDER BY cutoff"
        ).fetchall()
    client = MlflowClient()
    runs: dict[str, dict[str, float]] = {}
    for experiment in client.search_experiments():
        for run in client.search_runs([experiment.experiment_id]):
            metrics = {k: round(v, DECIMALS) for k, v in sorted(run.data.metrics.items())}
            runs[str(run.info.run_name)] = metrics
    champions = {}
    for name in CHAMPIONS:
        version = client.get_model_version_by_alias(name, "champion")
        champions[name] = str(client.get_run(str(version.run_id)).info.run_name)
    return {
        "training_sets": [
            {
                "version": v,
                "cutoff": c,
                "rows_train": t,
                "rows_validation": n,
            }
            for v, c, t, n in sets
        ],
        "runs": dict(sorted(runs.items())),
        "champions": champions,
    }


def main(argv: list[str] | None = None) -> None:  # pragma: no cover - thin command line
    parser = argparse.ArgumentParser(description="The reference of T38.5 (D-176).")
    parser.add_argument("--write", action="store_true", help=f"write {REFERENCE.name}")
    args = parser.parse_args(argv)
    found = observed()
    text = json.dumps(found, indent=2, sort_keys=True) + "\n"
    if args.write:
        REFERENCE.parent.mkdir(parents=True, exist_ok=True)
        REFERENCE.write_text(text)
    print(text)


if __name__ == "__main__":  # pragma: no cover
    main()
