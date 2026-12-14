"""T46.6, T46.7, T46.9, T46.11 and T46.18: turning the system on from the photo, and building the
photo in one long session that a task inside AWS drives and GitHub only watches (D-199,
D-204, D-214 to D-220), approved by Juan on 2026-12-01 and 2026-12-12.

How the workflows are wired is read from their YAML: an edit cannot lose a time limit, a
watch, the destroy at the end, or the refusal to build twice, each of which costs hours of
AWS. The limits are compared with the constants of the code that obeys them, not with
numbers copied here.
"""

import re
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import boto3
import pytest
import yaml
from botocore.exceptions import ClientError
from ci import aws
from moto import mock_aws

from credit_risk.simulator import build as driver

WORKFLOWS = Path(__file__).parents[2] / ".github" / "workflows"
SESSION = "./.github/workflows/aws-session.yml"
RUN = "${{ github.run_id }}"
MAIN = "github.ref == 'refs/heads/main'"
#: The jobs that watch the build, one after the other (D-214).
WATCHES = ["watch-1", "watch-2", "watch-3", "watch-4"]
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


def _minutes(value: Any, build: bool = True) -> int:
    """A limit of the session, for a build or for a demo."""
    if isinstance(value, int):
        return value
    found = CHOICE.match(str(value))
    assert found, f"not a limit: {value!r}"
    return int(found[1] if build else found[2])


def _runs(steps: list[dict[str, Any]], build: bool) -> list[dict[str, Any]]:
    """The steps that may run in the session of a build, or in a demo."""
    kept = []
    for step in steps:
        condition = step.get("if", "")
        if "inputs.save_version != ''" in condition and not build:
            continue
        if "inputs.save_version == ''" in condition and build:
            continue
        kept.append(step)
    return kept


def _index(steps: list[dict[str, Any]], text: str) -> int:
    found = [i for i, s in enumerate(steps) if text in f"{s.get('name', '')}\n{s.get('run', '')}"]
    assert len(found) == 1, (text, found)
    return found[0]


def _fits(job: dict[str, Any], build: bool = True) -> None:
    """Every step of ``job`` has a limit, and all of them at their limit end before GitHub
    cuts the job: a step past its limit fails, and the steps after it still have their
    time (the destroy above all)."""
    steps = job["steps"]
    assert all("timeout-minutes" in step for step in steps), "every step has a limit"
    limit = _minutes(job["timeout-minutes"], build)
    assert limit <= GITHUB_LIMIT
    total = sum(_minutes(s["timeout-minutes"], build) for s in _runs(steps, build))
    assert total + OVERHEAD <= limit, (build, total, limit)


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
def test_the_photo_is_built_in_one_watched_session_destroyed_always_promoted_if_whole() -> None:
    workflow = _load("aws-golden.yml")
    assert workflow["concurrency"] == {"group": "aws-system", "cancel-in-progress": False}
    jobs = workflow["jobs"]
    assert list(jobs) == ["check", "start", *WATCHES, "end", "promote"]
    for name, job in jobs.items():
        assert MAIN in job["if"], name

    # One session, started the same way as a demo, that the task build drives up to
    # 2018-10, from T0 or from the checkpoint the check found (D-214, D-220).
    start = jobs["start"]
    assert (start["needs"], start["uses"]) == ("check", SESSION)
    given = start["with"]
    assert given["session"] == f"gh-{RUN}"  # a second attempt is refused (T46.9)
    assert given["hours"] == str(aws.BUILD_HOURS)
    assert (given["replay_to"], given["save_version"]) == ("2018-10", f"v{RUN}")
    assert given["photo"] == "${{ needs.check.outputs.photo }}"
    assert jobs["check"]["outputs"]["photo"] == "${{ steps.resume.outputs.photo }}"

    # Each watch takes over from the one before; once the build ended, the rest pass at
    # once without asking AWS anything.
    before = "start"
    for name in WATCHES:
        job = jobs[name]
        needs = [job["needs"]] if isinstance(job["needs"], str) else job["needs"]
        assert needs == (["start"] if name == "watch-1" else ["start", before]), name
        assert job["env"]["TASK"] == "${{ needs.start.outputs.build }}", name
        watching = job["steps"][_index(job["steps"], "ci.aws watch")]
        if name != "watch-1":
            for step in job["steps"]:
                assert step["if"] == f"needs.{before}.outputs.state != 'done'", (name, step)
        if name != WATCHES[-1]:
            assert watching["id"] == "watch"
            handed = "${{ steps.watch.outputs.state }}"
            if name != "watch-1":
                handed = f"${{{{ steps.watch.outputs.state || needs.{before}.outputs.state }}}}"
            assert job["outputs"]["state"] == handed, name
        before = name
    # The last watch fails when the build still runs: the session is at its end.
    last = jobs[WATCHES[-1]]["steps"][-1]["run"]
    assert 'if [ "$state" != done ]' in last
    assert "exit 1" in last
    # The task the watches follow is the one the session started.
    assert _session()["outputs"]["build"] == "${{ steps.build.outputs.arn }}"
    assert _load("aws-session.yml")["on"]["workflow_call"]["outputs"]["build"]["value"] == (
        "${{ jobs.session.outputs.build }}"
    )

    # Whatever happened once the check passed, the cancel of the run included: what
    # failed is written down, then everything is destroyed (E-078, E-101).
    end = jobs["end"]
    assert set(end["needs"]) == {"check", "start", *WATCHES}
    assert end["if"].startswith("always() && needs.check.result == 'success'")
    steps = end["steps"]
    destroy = steps[_index(steps, "make aws-system-destroy")]
    assert "if" not in destroy
    assert "continue-on-error" not in destroy
    for text in ("aws s3 rm \"$STATE/terraform.tfstate.tflock\"", "ci.aws sweep",
                 "aws s3 rm \"$STATE/session.json\""):  # fmt: skip
        assert text in destroy["run"], text
    for text in ("ci.aws diagnose", "ci.aws timings --service build"):
        assert steps[_index(steps, text)]["continue-on-error"] is True, text
        assert _index(steps, text) < _index(steps, "make aws-system-destroy"), text
    assert "make aws-system-outputs" in steps[_index(steps, "ci.aws diagnose")]["run"]
    assert end["env"]["FAILED"] == (
        "${{ contains(needs.*.result, 'failure') || contains(needs.*.result, 'cancelled') }}"
    )
    assert any("aws-alert.sh" in s.get("run", "") for s in steps)

    # The pointer moves only after the destroy and after every watch ended well: a status
    # function in its condition would let it run after a failure.
    promote = jobs["promote"]
    assert set(promote["needs"]) == {"end", *WATCHES}
    assert not re.search(r"always\(\)|failure\(\)|cancelled\(\)", promote["if"])
    assert promote["env"]["VERSION"] == f"v{RUN}"
    assert _index(promote["steps"], "golden promote") < _index(promote["steps"], "golden prune")


def test_every_job_fits_its_limit_and_the_watches_outlast_the_session() -> None:
    # The reusable workflow holds no group: its callers hold aws-system, and a group of
    # its own would make the session wait for the build that called it.
    assert "concurrency" not in _load("aws-session.yml")
    session = _session()
    assert "concurrency" not in session
    for build in (True, False):  # demos and builds share every step of the start
        _fits(session, build)
    steps = session["steps"]
    destroy = steps[_index(steps, "make aws-system-destroy")]
    assert _minutes(destroy["timeout-minutes"]) >= 40
    # A build only starts in the session: the replay is a demo's, the task build's the
    # build's; both stay on after the job when all went well.
    assert "inputs.save_version == ''" in steps[_index(steps, "--task replay")]["if"]
    assert steps[_index(steps, "--task build")]["if"] == "inputs.save_version != ''"
    assert "ci.aws launch" in steps[_index(steps, "--task build")]["run"]
    assert destroy["if"] == "(failure() || cancelled()) && steps.marker.outcome != 'skipped'"

    jobs = _load("aws-golden.yml")["jobs"]
    for name in ("check", *WATCHES, "end", "promote"):
        job = jobs[name]
        assert job["timeout-minutes"] <= GITHUB_LIMIT, name
    _fits(jobs["end"])
    assert _minutes(jobs["end"]["steps"][_index(jobs["end"]["steps"], "make aws-system-destroy")]
                    ["timeout-minutes"]) >= 40  # fmt: skip
    watched = 0
    for name in WATCHES:
        job = jobs[name]
        step = job["steps"][_index(job["steps"], "ci.aws watch")]
        minutes = int(re.findall(r"--minutes (\d+)", step["run"])[0])
        # The watch returns before its step is cut, and the step before its job is.
        assert minutes + 1 <= step["timeout-minutes"], name
        assert step["timeout-minutes"] + OVERHEAD <= job["timeout-minutes"], name
        watched += minutes
    # The watches together last longer than the session may: the build is watched until
    # the kill switch would stop it (D-218).
    assert watched >= aws.BUILD_HOURS * 60

    # Each command of the start gives up before its step is cut, so it stops its task.
    for text in ("--task restore", "--task migrate", "ci.aws wait"):
        step = steps[_index(steps, text)]
        seconds = int(re.findall(r"--timeout (\d+)", step["run"])[0])
        assert seconds + 60 <= _minutes(step["timeout-minutes"]) * 60, text
    replay = steps[_index(steps, "--task replay")]
    assert '--timeout "$(( (REPLAY_MINUTES + 2) * 60 ))"' in replay["run"]
    # Prefect gives up first (its task fails), then the command, then the step.
    minutes = int(session["env"]["REPLAY_MINUTES"])
    assert (minutes + 2) * 60 + 60 <= replay["timeout-minutes"] * 60
    marker = steps[_index(steps, "python -m ci.aws marker")]["run"]
    for name in ("replay_minutes=$REPLAY_MINUTES", "save_version=$SAVE_VERSION",
                 "replay_to=${REPLAY_TO:-2014-01}"):  # fmt: skip
        assert f"TF_VAR_{name}" in marker, name


def test_the_build_gives_up_on_a_month_before_its_watch_does() -> None:
    # The build says in its own words why it stopped (D-219); the watch, its margin later,
    # catches a build that hangs without saying anything (T46.18).
    month = driver.PROGRESS.format(month="2016-03", seconds=1500)
    saving = driver.SAVING.format(version="v42/2016-03")
    started = driver.STARTED.format(month="2014-01", version="v42", final="2018-10")
    photo = driver.PHOTO.format(version="v42/2016-03", month="2016-03", seconds=600)
    for line in (month, started, photo, ""):
        assert aws.quiet_limit(line) == driver.MONTH_LIMIT_SECONDS + aws.WATCH_MARGIN_SECONDS
    assert aws.quiet_limit(saving) == aws.PHOTO_LIMIT_SECONDS + aws.WATCH_MARGIN_SECONDS
    assert aws.quiet_limit(month) > driver.MONTH_LIMIT_SECONDS
    # Every line of the build is one the watch reads.
    for line in (month, saving, started, photo):
        assert line.startswith(aws.BUILD_LINE), line
    # A checkpoint every 90 minutes of work, so a failure costs at most that much again.
    assert driver.EVERY_SECONDS == 90 * 60
    assert driver.MONTH_LIMIT_SECONDS == 120 * 60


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

    # A second attempt of the same run would write photos under names the first one
    # used, and a photo is written once (T46.3): refused before it pays for a start.
    for attempt in (0, 2, 3):
        with pytest.raises(aws.SessionError, match=f"attempt {attempt} of a build"):
            aws.may_build("build", True, None, "abc1234", attempt)

    workflow = _load("aws-golden.yml")
    inputs = workflow["on"]["workflow_dispatch"]["inputs"]
    assert inputs["confirm"]["default"] == ""
    assert inputs["resume"]["default"] == ""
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
    check = workflow["jobs"]["check"]
    assert check["env"]["ATTEMPT"] == "${{ github.run_attempt }}"
    for at in (word, same):
        assert '--attempt "$ATTEMPT"' in steps[at]["run"]
    # A build that resumes names the run that failed; the checkpoint is chosen by the
    # code (T46.15), with the commit of the images this build runs, after both checks.
    assert check["env"]["RESUME"] == "${{ inputs.resume }}"
    resume = _index(steps, "golden resume-point")
    assert same < resume
    assert steps[resume]["id"] == "resume"
    run = steps[resume]["run"]
    assert '--run "$RESUME" --commit "${tag#sha-}"' in run
    assert 'tag="${IMAGE_TAG:-sha-${GITHUB_SHA::7}}"' in run
    assert 'if [ -z "$RESUME" ]' in run
    assert 'echo "photo=" >> "$GITHUB_OUTPUT"' in run

    # The command line the workflow runs: no pointer file, or an empty one, is no photo.
    pointer = tmp_path / "current.json"
    ask = ["may-build", "--confirm", "build", "--force", "false", "--pointer", str(pointer)]
    assert aws.main([*ask, "--commit", "abc1234"]) == 0
    pointer.write_text("\n")
    assert aws.main([*ask, "--commit", "abc1234"]) == 0
    pointer.write_text(current)
    assert aws.main([*ask, "--commit", "abc1234"]) == 1
    assert aws.main([*ask, "--commit", "def5678"]) == 0
    assert aws.main([*ask, "--commit", "def5678", "--attempt", "2"]) == 1


# T46.11
def test_a_session_the_account_could_not_run_on_fargate_is_refused_before_anything() -> None:
    aws.enough_fargate(8, "build")
    aws.enough_fargate(8, "demo")
    with pytest.raises(aws.SessionError, match="may run 6 vCPU of Fargate at once, and a build"):
        aws.enough_fargate(6, "build")
    # Every session has the clock of 4 vCPU (D-229): a demo needs as much as a build.
    with pytest.raises(
        aws.SessionError, match="may run 7 vCPU of Fargate at once, and a demo needs 8"
    ):
        aws.enough_fargate(7, "demo")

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
    # One kind for the whole session: the hours, the end and the quota agree (T43.2).
    kind = _session()["env"]["KIND"]
    assert kind == "${{ inputs.save_version != '' && 'build' || 'demo' }}"
    assert "env" not in steps[quota] or "KIND" not in steps[quota]["env"]
    for text in ("python -m ci.aws hours", "python -m ci.aws marker"):
        assert '--kind "$KIND"' in steps[_index(steps, text)]["run"], text
    assert '--kind "$KIND"' in steps[quota]["run"]
    assert "if" not in steps[quota]  # every session
    # After the checks that ask nothing of AWS, before the end is written.
    assert _index(steps, "The hourly turn-off is enabled") < quota
    assert quota < _index(steps, "python -m ci.aws marker")


# T46.18: the watch of the build, against the logs of moto (their filter, pages and
# refusals are AWS's) and an ECS that answers for the task, which moto cannot run. Time is
# fake: the build writes each line when the clock of the watch reaches it.
GROUP = "/credit-risk/build"
ARN = "arn:aws:ecs:eu-north-1:123456789012:task/credit-risk/build1"
MONTH = driver.PROGRESS.format(month="2018-03", seconds=2100)
SAVING = driver.SAVING.format(version="v42/2018-03")
PHOTO = driver.PHOTO.format(version="v42/2018-03", month="2018-03", seconds=1500)


class _World:
    """The build as the watch sees it: its task in ECS and the lines it writes."""

    def __init__(self, logs: Any) -> None:
        # Hours in the past, so that every line is one CloudWatch accepts.
        self.start = datetime.now(UTC).replace(microsecond=0) - timedelta(hours=12)
        self.seconds = 0.0
        self.logs = logs
        self.lines: list[tuple[float, str]] = []
        self.stopped: tuple[float, int, str] | None = None
        self.failing: tuple[float, float] = (-1.0, -1.0)
        self.known = True
        self.asked: list[dict[str, Any]] = []
        logs.create_log_group(logGroupName=GROUP)
        logs.create_log_stream(logGroupName=GROUP, logStreamName="build/build/1")

    def write(self, minute: float, line: str) -> None:
        self.lines.append((minute * 60, line))

    def clock(self) -> float:
        return self.seconds

    def now(self) -> datetime:
        return self.start + timedelta(seconds=self.seconds)

    def sleep(self, seconds: float) -> None:
        self.seconds += seconds
        due = [(at, line) for at, line in self.lines if at <= self.seconds]
        self.lines = [(at, line) for at, line in self.lines if at > self.seconds]
        if due:
            self.logs.put_log_events(logGroupName=GROUP, logStreamName="build/build/1", logEvents=[
                {"timestamp": int((self.start.timestamp() + at) * 1000), "message": line}
                for at, line in due
            ])  # fmt: skip

    # ECS
    def describe_tasks(self, cluster: str, tasks: list[str]) -> dict[str, Any]:
        self.asked.append({"cluster": cluster, "tasks": tasks})
        low, high = self.failing
        if low <= self.seconds < high:
            error = {"Code": "ThrottlingException", "Message": "Rate exceeded"}
            raise ClientError({"Error": error}, "DescribeTasks")
        if not self.known:
            return {"tasks": [], "failures": [{"arn": tasks[0], "reason": "MISSING"}]}
        task: dict[str, Any] = {"taskArn": tasks[0], "createdAt": self.start,
                                "startedAt": self.start, "lastStatus": "RUNNING"}  # fmt: skip
        if self.stopped and self.stopped[0] * 60 <= self.seconds:
            _, code, reason = self.stopped
            task |= {"lastStatus": "STOPPED", "stoppedReason": reason,
                     "containers": [{"name": "build", "exitCode": code}]}  # fmt: skip
        return {"tasks": [task]}

    def watch(self, minutes: float) -> str:
        return aws.watch(self, self.logs, ARN, minutes, clock=self.clock, sleep=self.sleep,
                         now=self.now)  # fmt: skip


@pytest.fixture
def world(monkeypatch: pytest.MonkeyPatch) -> Iterator[_World]:
    for name in ("AWS_ENDPOINT_URL_LOGS", "AWS_ENDPOINT_URL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    with mock_aws():
        yield _World(boto3.client("logs", region_name="eu-north-1"))


def test_the_watch_hands_on_a_build_that_moves_and_says_when_it_ended_well(
    world: _World, capsys: pytest.CaptureFixture[str]
) -> None:
    started = driver.STARTED.format(month="2014-01", version="v42", final="2018-10")
    world.write(1, started)
    for minute in range(20, 400, 20):
        world.write(minute, driver.PROGRESS.format(month=f"m{minute}", seconds=60))
    world.write(1, "a line of Prefect that is not the build's")
    assert world.watch(330) == "running"
    assert 330 * 60 <= world.seconds <= 331 * 60
    assert world.asked[0] == {"cluster": "credit-risk", "tasks": [ARN]}
    # Each line of the build the watch read reaches the log of the job once, in order, on
    # stderr; stdout stays for the state the workflow keeps (E-115).
    seen = capsys.readouterr()
    assert seen.out == ""
    lived = [driver.PROGRESS.format(month=f"m{m}", seconds=60) for m in range(20, 340, 20)]
    assert seen.err.splitlines() == [started, *lived]
    # The next job watches on, from where the build is, not from its start.
    world.stopped = (360, 0, "Essential container in task exited")
    assert world.watch(330) == "done"
    assert world.seconds <= 361 * 60


@pytest.mark.parametrize(
    ("code", "reason"), [(1, "Essential container in task exited"), (137, "OutOfMemoryError")]
)
def test_a_build_that_ended_badly_fails_the_watch_with_why(
    world: _World, code: int, reason: str
) -> None:
    world.write(1, MONTH)
    world.stopped = (45, code, reason)
    with pytest.raises(aws.SessionError, match=rf"the build ended with \[{code}\]: {reason}"):
        world.watch(330)
    assert world.seconds <= 46 * 60
    world.known = False
    with pytest.raises(aws.SessionError, match="ECS does not know the task that builds"):
        world.watch(330)


@pytest.mark.parametrize(
    ("last", "limit"),
    [
        (MONTH, driver.MONTH_LIMIT_SECONDS + aws.WATCH_MARGIN_SECONDS),
        (PHOTO, driver.MONTH_LIMIT_SECONDS + aws.WATCH_MARGIN_SECONDS),
        (SAVING, aws.PHOTO_LIMIT_SECONDS + aws.WATCH_MARGIN_SECONDS),
        ("", driver.MONTH_LIMIT_SECONDS + aws.WATCH_MARGIN_SECONDS),  # nothing since it began
    ],
)
def test_a_build_quiet_for_longer_than_its_last_line_allows_fails_the_watch(
    world: _World, last: str, limit: int
) -> None:
    if last:
        world.write(10, last)
    since = 10 * 60 if last else 0
    with pytest.raises(aws.SessionError, match=r"the build wrote nothing for \d+ min") as found:
        world.watch(330)
    # Within a look of its limit, never before it.
    assert since + limit < world.seconds <= since + limit + aws.LOOK_SECONDS
    assert (last.strip() or "its last line: none") in str(found.value)


def test_the_quiet_time_counts_from_the_last_line_of_any_kind(world: _World) -> None:
    # A slow month of 2018, its checkpoint and the next month: more than 130 minutes
    # between two months that ended, and a build that is healthy all along.
    world.write(0, MONTH)
    world.write(100, SAVING)
    world.write(125, PHOTO)
    world.write(125 + 129, MONTH)
    world.write(254 + 40, SAVING)
    world.write(294 + 39, PHOTO)
    assert world.watch(340) == "running"


def test_a_moment_of_trouble_in_aws_is_waited_out_and_a_lasting_one_fails_the_watch(
    world: _World,
) -> None:
    for minute in range(10, 200, 10):
        world.write(minute, MONTH)
    world.failing = (30 * 60, 30 * 60 + aws.RETRY_SECONDS - 60)
    assert world.watch(60) == "running"
    world.failing = (world.seconds, world.seconds + aws.RETRY_SECONDS + 60)
    with pytest.raises(aws.SessionError, match=r"AWS kept failing for 300 s: .*Rate exceeded"):
        world.watch(60)
    # Logs that cannot be read (here, a group the build never had) are no reason to go
    # on blind: the watch fails within its retries.
    world.failing = (-1.0, -1.0)
    world.logs.delete_log_group(logGroupName=GROUP)
    world.lines = []
    started = world.seconds
    with pytest.raises(aws.SessionError, match=r"AWS kept failing.*ResourceNotFoundException"):
        world.watch(60)
    assert world.seconds - started <= aws.RETRY_SECONDS + 60


def test_the_watch_reads_every_page_of_the_lines_of_the_build(world: _World) -> None:
    # More lines than one page of CloudWatch: the newest is on the last one.
    many = [{"timestamp": int(world.start.timestamp() * 1000) + n, "message": MONTH}
            for n in range(10_000)]  # fmt: skip
    world.logs.put_log_events(logGroupName=GROUP, logStreamName="build/build/1", logEvents=many)
    world.write(100, SAVING)
    found = aws.progress(world.logs, int(world.start.timestamp() * 1000))
    assert found == sorted(found)
    world.sleep(100 * 60)
    pages = world.logs.get_paginator("filter_log_events").paginate(
        logGroupName=GROUP, filterPattern=f'"{aws.BUILD_LINE}"'
    )
    assert len(list(pages)) > 1, "more than one page"
    found = aws.progress(world.logs, int(world.start.timestamp() * 1000))
    assert len(found) == 10_001
    assert found[-1][1] == SAVING
    # So the photo limit applies, counted from that last line.
    with pytest.raises(aws.SessionError, match="its last line: build: saving the photo"):
        world.watch(330)
    assert world.seconds <= (100 + 41) * 60
