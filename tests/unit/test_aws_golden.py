"""T46.6, T46.7 and T46.9: turning the system on from the photo, and building the photo in
five chunks of a year (D-199 to D-206), approved by Juan on 2026-12-01.

How the workflows are wired is read from their YAML: an edit cannot lose a time limit,
a chunk, or the refusal to build twice, each of which costs hours of AWS.
"""

import re
from pathlib import Path
from typing import Any

import pytest
import yaml
from ci import aws

WORKFLOWS = Path(__file__).parents[2] / ".github" / "workflows"
SESSION = "./.github/workflows/aws-session.yml"
#: Each chunk of a build: the month it replays up to, the photo it starts from and the
#: one it saves (D-202, D-206).
RUN = "${{ github.run_id }}"
CHUNKS = {
    "year-2014": ("2014-12", "", f"v{RUN}-1"),
    "year-2015": ("2015-12", f"v{RUN}-1", f"v{RUN}-2"),
    "year-2016": ("2016-12", f"v{RUN}-2", f"v{RUN}-3"),
    "year-2017": ("2017-12", f"v{RUN}-3", f"v{RUN}-4"),
    "year-2018": ("2018-10", f"v{RUN}-4", f"v{RUN}"),
}
#: The most GitHub lets a job run, and what a job needs besides its steps (setting up,
#: and saving the cache of uv at the end).
GITHUB_LIMIT, OVERHEAD = 360, 10
CHOICE = re.compile(r"^\$\{\{ inputs\.save_version != '' && (\d+) \|\| (\d+) \}\}$")


def _load(name: str) -> dict[str, Any]:
    loaded: dict[Any, Any] = yaml.safe_load((WORKFLOWS / name).read_text())
    loaded["on"] = loaded.pop(True, loaded.get("on"))
    return loaded


def _session() -> dict[str, Any]:
    job: dict[str, Any] = _load("aws-session.yml")["jobs"]["session"]
    return job


def _minutes(value: Any, build: bool) -> int:
    """A limit of the session, for a chunk of a build or for a demo."""
    if isinstance(value, int):
        return value
    found = CHOICE.match(str(value))
    assert found, f"not a limit: {value!r}"
    return int(found[1] if build else found[2])


def _runs(steps: list[dict[str, Any]], build: bool) -> list[dict[str, Any]]:
    """The steps that may run in a chunk of a build, or in a demo."""
    kept = []
    for step in steps:
        condition = step.get("if", "")
        if condition == "inputs.save_version != ''" and not build:
            continue
        if condition == "inputs.save_version == ''" and build:
            continue
        kept.append(step)
    return kept


def _index(steps: list[dict[str, Any]], text: str) -> int:
    found = [i for i, s in enumerate(steps) if text in f"{s.get('name', '')}\n{s.get('run', '')}"]
    assert len(found) == 1, (text, found)
    return found[0]


# T46.6
def test_aws_up_starts_from_the_current_photo_by_default_or_from_t0() -> None:
    workflow = _load("aws-up.yml")
    start = workflow["on"]["workflow_dispatch"]["inputs"]["start"]
    assert (start["type"], start["options"], start["default"]) == ("choice", ["golden", "t0"],
                                                                   "golden")  # fmt: skip
    (job,) = workflow["jobs"].values()
    assert job["uses"] == SESSION
    given = job["with"]
    assert given["photo"] == "${{ inputs.start == 'golden' && 'current' || '' }}"
    assert given["replay_to"] == "${{ inputs.start == 't0' && '2014-01' || '' }}"
    assert "save_version" not in given  # a demo saves nothing and stays on
    # A run again of the same run starts in an empty folder of its own.
    assert given["session"] == "gh-${{ github.run_id }}-${{ github.run_attempt }}"

    steps = _session()["steps"]
    check = _index(steps, "golden check")
    assert steps[check]["if"] == "inputs.photo != ''"
    assert '--version "$PHOTO"' in steps[check]["run"]
    # A missing or incomplete photo is refused before the end is written: nothing is made.
    marker = _index(steps, "python -m ci.aws marker")
    first_apply = _index(steps, "TF_VAR_services_running=false")
    restore = _index(steps, "--task restore")
    migrate = _index(steps, "--task migrate")
    start_services = _index(steps, "TF_VAR_services_running=true")
    assert check < marker < first_apply < restore < migrate < start_services
    assert steps[restore]["if"] == "inputs.photo != ''"
    # The demo tells from which photo it started, made when, with which commit.
    summary = steps[_index(steps, "GITHUB_STEP_SUMMARY")]["run"]
    for field in (".version", ".month", ".created_at", ".commit"):
        assert f"jq -r {field} photo.json" in summary, field


# T46.7
def test_the_photo_is_built_in_five_chained_years_and_promoted_only_after_the_last() -> None:
    workflow = _load("aws-golden.yml")
    assert workflow["concurrency"] == {"group": "aws-system", "cancel-in-progress": False}
    jobs = workflow["jobs"]
    assert list(jobs) == ["check", *CHUNKS, "promote"]
    before = "check"
    for name, (month, photo, version) in CHUNKS.items():
        job = jobs[name]
        assert job["needs"] == before, name
        assert job["uses"] == SESSION, name
        assert "github.ref == 'refs/heads/main'" in job["if"], name
        given = job["with"]
        assert (given["replay_to"], given["photo"], given["save_version"]) == (
            month, photo, version
        ), name  # fmt: skip
        number = list(CHUNKS).index(name) + 1
        assert given["session"] == f"gh-{RUN}-${{{{ github.run_attempt }}}}-{number}", name
        before = name
    promote = jobs["promote"]
    assert promote["needs"] == "year-2018"
    assert "if" not in promote or "always()" not in promote["if"]
    assert promote["env"]["VERSION"] == f"v{RUN}"
    runs = [s.get("run", "") for s in promote["steps"]]
    assert _index(promote["steps"], "golden promote") < _index(promote["steps"], "golden prune")
    assert any("aws-alert.sh" in run for run in runs)


def test_every_chunk_fits_in_its_job_with_its_destroy_and_outlives_it_in_aws() -> None:
    session = _session()
    # The reusable workflow holds no group: its callers hold aws-system, and a group of
    # its own would make each chunk wait for the build that called it.
    assert "concurrency" not in _load("aws-session.yml")
    assert "concurrency" not in session
    steps = session["steps"]
    assert all("timeout-minutes" in step for step in steps), "every step has a limit"
    for build in (True, False):
        job = _minutes(session["timeout-minutes"], build)
        assert job <= GITHUB_LIMIT
        total = sum(_minutes(s["timeout-minutes"], build) for s in _runs(steps, build))
        # Every step at its limit, the destroy and the alert included, ends before GitHub
        # cuts the job: a step past its limit fails, and the destroy still runs.
        assert total + OVERHEAD <= job, (build, total, job)
    destroy = steps[_index(steps, "make aws-system-destroy")]
    assert _minutes(destroy["timeout-minutes"], True) >= 40
    # A chunk asks for as many hours as its job may last, and at most one more: AWS stops
    # it (D-197) only after GitHub has, and soon after.
    hours = {int(job["with"]["hours"]) for job in _load("aws-golden.yml")["jobs"].values()
             if "with" in job}  # fmt: skip
    build_job = _minutes(session["timeout-minutes"], True)
    assert hours == {6}
    assert build_job <= 6 * 60 <= build_job + 60
    # Each command gives up before its step is cut, so it stops its task itself.
    for text in ("--task restore", "--task migrate", "ci.aws wait", "--task save"):
        step = steps[_index(steps, text)]
        seconds = int(re.findall(r"--timeout (\d+)", step["run"])[0])
        for build in (True, False):
            assert seconds + 60 <= _minutes(step["timeout-minutes"], build) * 60, text
    replay = steps[_index(steps, "--task replay")]
    assert '--timeout "$(( (REPLAY_MINUTES + 2) * 60 ))"' in replay["run"]
    for build in (True, False):
        minutes = _minutes(session["env"]["REPLAY_MINUTES"], build)
        # Prefect gives up first (its task fails), then the command, then the step.
        assert (minutes + 2) * 60 + 60 <= _minutes(replay["timeout-minutes"], build) * 60
    marker = steps[_index(steps, "python -m ci.aws marker")]["run"]
    assert "TF_VAR_replay_minutes=$REPLAY_MINUTES" in marker
    assert "TF_VAR_save_version=$SAVE_VERSION" in marker


# T46.9
def test_a_build_is_asked_for_with_a_word_and_never_twice_for_the_same_commit(
    tmp_path: Path,
) -> None:
    current = '{"version": "v7", "commit": "abc1234", "month": "2018-10"}'
    aws.may_build("build", False, None, "abc1234")  # the first photo
    aws.may_build("build", False, current, "def5678")  # a new commit
    aws.may_build("build", True, current, "abc1234")  # forced
    for asked in ("", "yes", "Build", "b uild", "buildx"):
        with pytest.raises(aws.SessionError, match="write build"):
            aws.may_build(asked, True, None, "abc1234")
    # The same commit, short or long, is refused.
    for commit in ("abc1234", "abc1234" + "0" * 33):
        with pytest.raises(aws.SessionError, match="already built with abc1234"):
            aws.may_build("build", False, current, commit)
    with pytest.raises(aws.SessionError, match="cannot be read"):
        aws.may_build("build", False, "{not json", "def5678")
    with pytest.raises(aws.SessionError, match="not a commit"):
        aws.may_build("build", False, None, "latest")

    workflow = _load("aws-golden.yml")
    inputs = workflow["on"]["workflow_dispatch"]["inputs"]
    assert inputs["confirm"]["default"] == ""
    assert (inputs["force"]["type"], inputs["force"]["default"]) == ("boolean", False)
    steps = workflow["jobs"]["check"]["steps"]
    word = _index(steps, 'may-build --confirm "$CONFIRM" --force true')
    same = _index(steps, 'may-build --confirm "$CONFIRM" --force "$FORCE"')
    # The word is checked before anything is asked of AWS; the pointer is read strictly,
    # so a pointer that cannot be read stops the build instead of allowing it.
    assert word < same
    assert all("aws-token.sh" not in s.get("run", "") for s in steps[: word + 1])
    assert "golden pointer" in steps[same]["run"]
    assert "|| true" not in steps[same]["run"]

    # The command line the workflow runs: no pointer file, or an empty one, is no photo.
    pointer = tmp_path / "current.json"
    ask = ["may-build", "--confirm", "build", "--force", "false", "--pointer", str(pointer)]
    assert aws.main([*ask, "--commit", "abc1234"]) == 0
    pointer.write_text("\n")
    assert aws.main([*ask, "--commit", "abc1234"]) == 0
    pointer.write_text(current)
    assert aws.main([*ask, "--commit", "abc1234"]) == 1
    assert aws.main([*ask, "--commit", "def5678"]) == 0


# T46.11
def test_a_session_the_account_could_not_run_on_fargate_is_refused_before_anything() -> None:
    aws.enough_fargate(8, "build")
    aws.enough_fargate(5, "demo")
    with pytest.raises(aws.SessionError, match="may run 6 vCPU of Fargate at once, and a build"):
        aws.enough_fargate(6, "build")
    with pytest.raises(aws.SessionError, match="a demo needs 5"):
        aws.enough_fargate(4, "demo")

    class Quotas:
        class exceptions:  # noqa: N801 - as boto3 names it
            class NoSuchResourceException(Exception):  # noqa: N818 - as boto3 names it
                pass

        def __init__(self, applied: float | None) -> None:
            self.applied = applied

        def get_service_quota(self, ServiceCode: str, QuotaCode: str) -> dict[str, Any]:  # noqa: N803
            assert (ServiceCode, QuotaCode) == aws.FARGATE_QUOTA
            if self.applied is None:
                raise self.exceptions.NoSuchResourceException()
            return {"Quota": {"Value": self.applied}}

        def get_aws_default_service_quota(self, ServiceCode: str, QuotaCode: str) -> dict[str, Any]:  # noqa: N803
            return {"Quota": {"Value": 6.0}}

    assert aws.fargate_quota(Quotas(32.0)) == 32.0
    assert aws.fargate_quota(Quotas(None)) == 6.0  # never changed: AWS's default

    steps = _session()["steps"]
    quota = _index(steps, "python -m ci.aws quota")
    assert steps[quota]["env"]["KIND"] == "${{ inputs.save_version != '' && 'build' || 'demo' }}"
    assert '--kind "$KIND"' in steps[quota]["run"]
    assert "if" not in steps[quota]  # every session
    # After the checks that ask nothing of AWS, before the end is written.
    assert _index(steps, "The hourly turn-off is enabled") < quota
    assert quota < _index(steps, "python -m ci.aws marker")
