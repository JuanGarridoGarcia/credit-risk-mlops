"""T67.1 to T67.4 and T68.4: the workflow of the single measurement of the business value
(D-305, D-315, D-316), approved by Juan on 2026-12-10 and 2026-12-12.

How the workflow is wired is read from its YAML: an edit cannot lose the word that asks
for it, the refusal to measure twice, the read-only role, or the rule that only the
result leaves the runner. The download of the photo is T67.3 in ``test_golden.py``.
"""

import contextlib
import os
import re
import signal
import subprocess
from pathlib import Path
from typing import Any

import pytest
import yaml
from ci import aws

from credit_risk.simulator import business_value
from credit_risk.simulator import fingerprint as fingerprint_module
from credit_risk.simulator.business_value import RULE_COMMIT, NotBuiltWithRuleError

ROOT = Path(__file__).parents[2]
WORKFLOWS = ROOT / ".github" / "workflows"
NAME = "business-value.yml"
#: What a job needs besides its steps (setting up, and saving the cache of uv at the end).
OVERHEAD = 10


def _load(name: str = NAME) -> dict[str, Any]:
    loaded: dict[Any, Any] = yaml.safe_load((WORKFLOWS / name).read_text())
    loaded["on"] = loaded.pop(True, loaded.get("on"))
    return loaded


def _job() -> dict[str, Any]:
    job: dict[str, Any] = _load()["jobs"]["measure"]
    return job


def _steps() -> list[dict[str, Any]]:
    steps: list[dict[str, Any]] = _job()["steps"]
    return steps


def _index(steps: list[dict[str, Any]], text: str) -> int:
    found = [i for i, s in enumerate(steps) if text in f"{s.get('name', '')}\n{s.get('run', '')}"]
    assert len(found) == 1, (text, found)
    return found[0]


def _role(env: dict[str, str], tmp_path: Path) -> str:
    """The role ``ci/aws-token.sh`` asks AWS for, with ``env`` and a fake GitHub."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    curl = bin_dir / "curl"
    curl.write_text('#!/bin/sh\nprintf \'{"value": "token"}\\n\'\n')
    curl.chmod(0o755)
    base = {
        "PATH": f"{bin_dir}:/usr/local/bin:/usr/bin:/bin",
        "RUNNER_TEMP": str(tmp_path),
        "AWS_ACCOUNT_ID": "123456789012",
        "GITHUB_RUN_ID": "1",
        "ACTIONS_ID_TOKEN_REQUEST_TOKEN": "t",
        "ACTIONS_ID_TOKEN_REQUEST_URL": "https://example.invalid/?a=1",
        "AWS_TOKEN_EVERY": "600",
    }
    done = subprocess.run(
        ["/bin/bash", "-c", f'. "{ROOT / "ci" / "aws-token.sh"}" && echo "$AWS_ROLE_ARN"'],
        env=base | env, capture_output=True, text=True, timeout=30, check=True,
    )  # fmt: skip
    pid = tmp_path / "aws-token" / "renewal.pid"
    if pid.exists():
        with contextlib.suppress(ProcessLookupError):
            os.kill(int(pid.read_text()), signal.SIGTERM)
    return done.stdout.strip()


# T67.1
def test_the_measurement_is_asked_for_with_a_word_and_runs_only_once(tmp_path: Path) -> None:
    aws.may_measure("measure", False, 0)
    for asked in ("", "yes", "Measure", "m easure", "measurex", "build"):
        with pytest.raises(aws.SessionError, match="write measure"):
            aws.may_measure(asked, False, 0)
    # A result in the repository, or a run that ended well, is a measurement made.
    with pytest.raises(aws.SessionError, match="its result is in the repo"):
        aws.may_measure("measure", True, 0)
    with pytest.raises(aws.SessionError, match="1 run"):
        aws.may_measure("measure", False, 1)

    # The command line the workflow runs.
    result = tmp_path / "result.json"
    ask = ["may-measure", "--confirm", "measure", "--result", str(result)]
    assert aws.main([*ask, "--successes", "0"]) == 0
    assert aws.main([*ask, "--successes", "2"]) == 1
    result.write_text("{}")
    assert aws.main([*ask, "--successes", "0"]) == 1

    workflow = _load()
    # By hand only, from main only, with the word.
    assert set(workflow["on"]) == {"workflow_dispatch"}
    assert workflow["on"]["workflow_dispatch"]["inputs"]["confirm"]["default"] == ""
    assert "github.ref == 'refs/heads/main'" in _job()["if"]
    steps = _steps()
    check = _index(steps, "may-measure")
    # Checked before anything is asked of AWS; the runs that ended well are counted
    # strictly, so a failure to count them stops the run instead of allowing it.
    assert all("aws-token.sh" not in s.get("run", "") for s in steps[: check + 1])
    run = steps[check]["run"]
    assert f"actions/workflows/{NAME}/runs?status=success" in run
    assert f"--result {business_value.RESULT.as_posix()}" in run
    assert "|| true" not in run
    assert _job()["permissions"]["actions"] == "read"


# T67.2
def test_the_measurement_only_reads_aws_and_fits_in_its_limit(tmp_path: Path) -> None:
    workflow, job, steps = _load(), _job(), _steps()
    # The read-only role, for every step; no step asks for another.
    assert job["env"]["AWS_ROLE_NAME"] == "credit-risk-github-plan"
    for step in steps:
        assert not {"AWS_ROLE_NAME", "AWS_ROLE_ARN"} & set(step.get("env", {})), step
    # ci/aws-token.sh takes the role named, and the apply role when none is named.
    arn = "arn:aws:iam::123456789012:role/credit-risk-bootstrap/credit-risk-github-"
    assert _role({"AWS_ROLE_NAME": "credit-risk-github-plan"}, tmp_path) == f"{arn}plan"
    assert _role({}, tmp_path) == f"{arn}apply"
    # Only this workflow and the one of the demo file name a role, and both name the
    # read-only one (D-245): the others keep the apply role.
    naming = {path.name for path in WORKFLOWS.glob("*.yml") if "AWS_ROLE_NAME" in path.read_text()}
    assert naming == {NAME, "demo-file.yml"}
    for name in naming:
        roles = set(re.findall(r"AWS_ROLE_NAME: *(\S+)", (WORKFLOWS / name).read_text()))
        assert roles == {"credit-risk-github-plan"}, name
    # Nothing that creates, writes or deletes in AWS: only these commands run.
    text = (WORKFLOWS / NAME).read_text()
    for never in ("terraform", "make ", "aws s3", "aws-session", "github-apply",
                  "golden save", "golden restore", "golden promote", "golden prune"):  # fmt: skip
        assert never not in text, never
    commands = set(re.findall(r"python -m ([\w.]+(?: [\w-]+)?)", text))
    assert commands == {
        "ci.aws may-measure",
        "credit_risk.simulator.golden download",
        "credit_risk.simulator.fingerprint",
        "credit_risk.simulator.business_value",
    }, commands
    # The group of the system, never cancelled: no build prunes the photo it reads.
    assert workflow["concurrency"] == {"group": "aws-system", "cancel-in-progress": False}
    # Every step has a limit, and all of them fit in the job.
    limits = [step.get("timeout-minutes", 0) for step in steps]
    assert all(isinstance(limit, int) and limit > 0 for limit in limits), limits
    assert sum(limits) + OVERHEAD <= job["timeout-minutes"]


# T67.3 (the workflow; the download itself is in test_golden.py)
def test_the_measurement_restores_only_a_photo_built_with_the_new_rule() -> None:
    job, steps = _job(), _steps()
    # The same Postgres as compose (itself the train image's and RDS's, T46.5), listening
    # only on the runner.
    compose = yaml.safe_load((ROOT / "docker-compose.yml").read_text())
    assert job["services"]["postgres"]["image"] == compose["services"]["postgres"]["image"]
    assert all(p.startswith("127.0.0.1:") for p in job["services"]["postgres"]["ports"])
    # The whole history, so git knows whether the photo comes after the rule.
    assert steps[0]["uses"].startswith("actions/checkout@")
    assert steps[0]["with"]["fetch-depth"] == 0
    download = _index(steps, "golden download")
    rule = _index(steps, "built_with_rule")
    restore = _index(steps, "pg_restore")
    measure = _index(steps, "python -m credit_risk.simulator.business_value")
    assert download < rule < restore < measure
    # The tools of the server itself, with the options of the photo (T46.5); the grants
    # of the system's roles are not needed to read.
    assert (
        'docker exec "$PG" pg_restore --no-owner --no-privileges --exit-on-error'
        in (steps[restore]["run"])
    )
    # The measurement refuses the photo itself too, and says which it measured.
    assert "--photo-commit" in steps[measure]["run"]
    assert "--photo-version" in steps[measure]["run"]

    # The rule: the merge of pull request 60 or a commit after it, never one before.
    assert re.fullmatch(r"[0-9a-f]{40}", RULE_COMMIT)

    def after(old: str, new: str) -> bool:
        return old == RULE_COMMIT and new == "abc1234"

    business_value.built_with_rule("abc1234", after)
    with pytest.raises(NotBuiltWithRuleError, match="before the new buy rule"):
        business_value.built_with_rule("def5678", after)
    for commit in ("", "latest", "abc12", "ABC1234"):
        with pytest.raises(NotBuiltWithRuleError, match="not a commit"):
            business_value.built_with_rule(commit, after)


# T67.4 (with the fingerprint since D-316)
def test_only_the_result_and_its_log_leave_the_runner() -> None:
    steps = _steps()
    uploads = [s for s in steps if str(s.get("uses", "")).startswith("actions/upload-artifact@")]
    assert len(uploads) == 1
    upload = uploads[0]
    assert upload["if"] == "always()"
    paths = [p.strip() for p in upload["with"]["path"].splitlines() if p.strip()]
    assert paths == [
        f"${{{{ runner.temp }}}}/result/{name}"
        for name in ("result.json", "measure.log", "fingerprint-photo.json", "comparison.json",
                     "fingerprint.log")
    ]  # fmt: skip
    # The dump lives elsewhere, and is gone once restored.
    download = steps[_index(steps, "golden download")]["run"]
    assert '--to "$RUNNER_TEMP/photo"' in download
    assert 'rm -r "$RUNNER_TEMP/photo"' in steps[_index(steps, "pg_restore")]["run"]
    # The measurement writes there, its log too, and fails the step when it fails; its
    # MLflow is thrown away with the runner (D-315).
    measure = steps[_index(steps, "python -m credit_risk.simulator.business_value")]["run"]
    assert "set -o pipefail" in measure
    assert '--out "$RUNNER_TEMP/result/result.json"' in measure
    assert 'tee "$RUNNER_TEMP/result/measure.log"' in measure
    assert 'MLFLOW_TRACKING_URI="sqlite:///$RUNNER_TEMP/mlflow.db"' in measure
    # The summary shows what it found, also when the shortfall check failed: the lines
    # the measurement logs for both endings.
    summary = steps[_index(steps, "in the summary")]
    assert summary["if"] == "always()"
    assert 'grep "business value:"' in summary["run"]
    source = Path(business_value.__file__).read_text()
    assert source.count('"business value: %s, ') == 2


# T68.4
def test_the_fingerprint_is_compared_before_measuring_and_an_alert_tells_when_it_differs() -> None:
    job, steps = _job(), _steps()
    restore = _index(steps, "pg_restore")
    taken = _index(steps, "python -m credit_risk.simulator.fingerprint")
    measure = _index(steps, "python -m credit_risk.simulator.business_value")
    alert = _index(steps, "differ, before anything is measured")
    summary = _index(steps, "in the summary")
    assert restore < taken < measure < alert < summary
    # A fingerprint that differs fails its step, so the measurement does not run: it has
    # no condition of its own that would let it run after a failure.
    fingerprint = steps[taken]
    assert fingerprint["id"] == "fingerprint"
    assert "set -o pipefail" in fingerprint["run"]
    assert 'tee "$RUNNER_TEMP/result/fingerprint.log"' in fingerprint["run"]
    assert "if" not in steps[measure]
    # The owner is told by an issue, only when the fingerprint failed.
    told = steps[alert]
    assert told["if"] == "failure() && steps.fingerprint.outcome == 'failure'"
    assert 'gh api "repos/$GITHUB_REPOSITORY/issues"' in told["run"]
    assert "assignees[]=$GITHUB_REPOSITORY_OWNER" in told["run"]
    assert job["permissions"]["issues"] == "write"
    # The summary shows it, also when it failed; the module's lines say "fingerprint:".
    assert 'grep -h "fingerprint:"' in steps[summary]["run"]
    assert steps[summary]["if"] == "always()"
    source = Path(fingerprint_module.__file__).read_text()
    assert source.count('f"fingerprint: ') == 2
