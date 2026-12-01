"""T43: turning the system on and off in AWS, and its hourly turn-off (D-184, D-197),
approved by Juan on 2026-12-01.

What the workflows decide is in ``ci/aws.py`` and is tested here without AWS (moto's for
the check after a destroy); how they are wired is read from their YAML, so an edit cannot
lose a rule that keeps the bill small.
"""

import json
import re
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import boto3
import pytest
import yaml
from ci import aws
from moto import mock_aws

ROOT = Path(__file__).parents[2]
WORKFLOWS = ROOT / ".github" / "workflows"
SYSTEM = ("aws-up.yml", "aws-down.yml", "aws-ttl.yml", "aws-data.yml")
NOW = datetime(2026, 12, 3, 14, 0, 0, tzinfo=UTC)


def _load(name: str) -> dict[str, Any]:
    loaded: dict[Any, Any] = yaml.safe_load((WORKFLOWS / name).read_text())
    loaded["on"] = loaded.pop(True, loaded.get("on"))
    return loaded


def _job(name: str) -> dict[str, Any]:
    (job,) = _load(name)["jobs"].values()
    found: dict[str, Any] = job
    return found


def _runs(name: str) -> list[str]:
    return [f"{s.get('name', '')}\n{s.get('run', '')}" for s in _job(name)["steps"]]


def _first(steps: list[str], text: str) -> int:
    found = [i for i, step in enumerate(steps) if text in step]
    assert found, text
    return found[0]


# T43.1
def test_aws_up_is_started_by_hand_from_main_for_one_to_twelve_hours() -> None:
    workflow = _load("aws-up.yml")
    assert set(workflow["on"]) == {"workflow_dispatch"}
    hours = workflow["on"]["workflow_dispatch"]["inputs"]["hours"]
    assert hours["default"] == "4"
    assert "github.ref == 'refs/heads/main'" in _job("aws-up.yml")["if"]
    for good in ("1", "4", "12"):
        assert aws.hours(good) == int(good)
    for bad in ("0", "13", "4h", "1.5", "-1", "", " ", "04x", "100"):
        with pytest.raises(aws.SessionError):
            aws.hours(bad)
    steps = _runs("aws-up.yml")
    # Both checks come before anything is asked of AWS.
    first_aws = _first(steps, "aws-token.sh")
    assert _first(steps, "python -m ci.aws hours") < first_aws
    assert _first(steps, "actions/workflows/aws-ttl.yml") < first_aws


def test_aws_up_refuses_to_start_when_the_hourly_turn_off_is_disabled() -> None:
    steps = _runs("aws-up.yml")
    check = steps[_first(steps, "actions/workflows/aws-ttl.yml")]
    assert "--jq .state" in check
    assert re.search(r'if \[ "\$state" != active \]; then.*exit 1', check, re.S)


# T43.2
@pytest.mark.parametrize(
    ("marker", "now", "ended"),
    [
        ({"started_at": "2026-12-03T12:00:00Z", "expires_at": "2026-12-03T16:00:00Z"}, NOW, False),
        ({"started_at": "2026-12-03T12:00:00Z", "expires_at": "2026-12-03T14:00:00Z"}, NOW, True),
        ({"started_at": "2026-12-03T12:00:00Z", "expires_at": "2026-12-03T13:59:59Z"}, NOW, True),
        # More than 12 hours after the start: nobody asked for that.
        ({"started_at": "2026-12-03T12:00:00Z", "expires_at": "2026-12-04T00:00:01Z"}, NOW, True),
        # An end before the start.
        ({"started_at": "2026-12-03T12:00:00Z", "expires_at": "2026-12-03T11:00:00Z"}, NOW, True),
        # Not UTC, or missing.
        (
            {"started_at": "2026-12-03T12:00:00+01:00", "expires_at": "2026-12-03T16:00:00Z"},
            NOW,
            True,
        ),
        ({"started_at": "2026-12-03T12:00:00Z"}, NOW, True),
        # The same moment seen from another time zone is the same answer.
        (
            {"started_at": "2026-12-03T12:00:00Z", "expires_at": "2026-12-03T16:00:00Z"},
            datetime(2026, 12, 3, 16, 30, tzinfo=UTC).astimezone(),
            True,
        ),
    ],
)
def test_a_session_has_ended_at_its_time_or_when_its_end_cannot_be_trusted(
    marker: dict[str, str], now: datetime, ended: bool
) -> None:
    assert aws.expired(json.dumps(marker), now) is ended


def test_a_session_without_a_readable_end_has_ended() -> None:
    assert aws.expired(None, NOW)
    assert aws.expired("", NOW)
    assert aws.expired("not json", NOW)
    assert aws.expired("[]", NOW)


def test_the_marker_says_when_the_session_ends_in_utc() -> None:
    written = aws.marker("gh-1", 4, NOW.astimezone())
    assert written == {
        "session": "gh-1", "started_at": "2026-12-03T14:00:00Z",
        "expires_at": "2026-12-03T18:00:00Z",
    }  # fmt: skip
    assert not aws.expired(json.dumps(written), NOW + timedelta(hours=3, minutes=59))
    assert aws.expired(json.dumps(written), NOW + timedelta(hours=4))
    with pytest.raises(aws.SessionError):
        aws.marker("gh-1", 13, NOW)


def test_the_command_line_answers_ended_or_still_on(tmp_path: Path) -> None:
    marker = tmp_path / "session.json"
    assert aws.main(["expired", str(marker)]) == 0  # no marker: ended
    future = datetime.now(UTC) + timedelta(hours=1)
    marker.write_text(json.dumps(aws.marker("gh-1", 2, future - timedelta(hours=1))))
    assert aws.main(["expired", str(marker)]) == aws.STILL_ON
    assert aws.main(["hours", "13"]) == 1
    assert aws.main(["hours", "3"]) == 0
    assert aws.main(["marker", "--session", "gh-1", "--hours", "2"]) == 0


# T43.3
def test_aws_up_writes_the_end_first_waits_with_a_limit_and_destroys_everything_on_failure() -> (
    None
):
    steps = _runs("aws-up.yml")
    marker = _first(steps, "python -m ci.aws marker")
    assert '"$STATE/session.json"' in steps[marker]
    first_apply = _first(steps, "make aws-system-apply")
    assert marker < first_apply
    assert "TF_VAR_services_running=false make aws-system-apply" in steps[first_apply]
    migrate = _first(steps, "--task migrate")
    start = _first(steps, "TF_VAR_services_running=true make aws-system-apply")
    wait = _first(steps, "python -m ci.aws wait")
    assert first_apply < migrate < start < wait
    assert re.search(r"--timeout \d+", steps[wait])
    assert re.search(r"--timeout \d+", steps[migrate])
    job = _job("aws-up.yml")
    destroy = [s for s in job["steps"] if "make aws-system-destroy" in s.get("run", "")]
    assert len(destroy) == 1
    assert destroy[0]["if"].startswith("failure()")
    assert "python -m ci.aws sweep" in destroy[0]["run"]
    alert = [s for s in job["steps"] if "aws-alert.sh" in s.get("run", "")]
    assert [s["if"] for s in alert] == ["failure()"]


def test_the_wait_gives_up_at_its_limit_and_passes_only_on_a_healthy_system() -> None:
    outputs = {
        "cluster": {"value": "credit-risk"},
        "services": {"value": ["api", "worker"]},
        "urls": {"value": {name: f"https://{name}.example" for name in aws.EXPECTED}},
    }

    class Ecs:
        def __init__(self, running: int) -> None:
            self.running = running

        def describe_services(self, cluster: str, services: list[str]) -> dict[str, Any]:
            return {
                "services": [
                    {"serviceName": n, "runningCount": self.running, "desiredCount": 1,
                     "deployments": [{}]}
                    for n in services
                ]
            }  # fmt: skip

    ticks = iter(range(0, 10_000, 20))
    healthy = {f"https://{n}.example{p}": c for n, (p, c) in aws.EXPECTED.items()}
    aws.wait(Ecs(1), outputs, 600, status=healthy.__getitem__, sleep=lambda _: None,
             clock=lambda: next(ticks))  # fmt: skip

    # A task restarting in a loop never reaches running: the wait stops at its limit.
    ticks = iter(range(0, 10_000, 20))
    with pytest.raises(aws.SessionError, match="not healthy after 600 s: api, worker"):
        aws.wait(Ecs(0), outputs, 600, status=healthy.__getitem__, sleep=lambda _: None,
                 clock=lambda: next(ticks))  # fmt: skip
    # Running, but MLflow open without a password: not healthy either.
    ticks = iter(range(0, 10_000, 20))
    open_mlflow = {**healthy, "https://mlflow.example/": 200}
    with pytest.raises(aws.SessionError, match="mlflow"):
        aws.wait(Ecs(1), outputs, 600, status=open_mlflow.__getitem__, sleep=lambda _: None,
                 clock=lambda: next(ticks))  # fmt: skip


# T43.4
def test_the_hourly_turn_off_destroys_only_the_system_once_ended_checks_and_tells() -> None:
    workflow = _load("aws-ttl.yml")
    assert workflow["on"]["schedule"] == [{"cron": "23 * * * *"}]
    job = _job("aws-ttl.yml")
    steps = job["steps"]
    runs = [s.get("run", "") for s in steps]
    destroy = _first(runs, "make aws-system-destroy")
    assert steps[destroy]["if"] == "steps.session.outputs.ended == 'true'"
    assert (
        _first(runs, "python -m ci.aws expired") < destroy < _first(runs, "python -m ci.aws sweep")
    )
    assert [s["if"] for s in steps if "aws-alert.sh" in s.get("run", "")] == ["failure()"]
    # Never the data: no workflow but aws-data touches its stack.
    for name in ("aws-up.yml", "aws-down.yml", "aws-ttl.yml"):
        text = (WORKFLOWS / name).read_text()
        assert "aws-data" not in text.replace("aws-data.yml", ""), name
        assert "credit-risk-data" not in text, name
    makefile = (ROOT / "Makefile").read_text()
    recipe = makefile.split("\naws-system-destroy:")[1].split("\n\n")[0]
    assert "STACK=system" in recipe
    assert "STACK=data" not in recipe
    alert = (ROOT / "ci" / "aws-alert.sh").read_text()
    assert "assignees[]=$GITHUB_REPOSITORY_OWNER" in alert


@pytest.fixture
def account(monkeypatch: pytest.MonkeyPatch) -> Iterator[Any]:
    for name in ("AWS_ENDPOINT_URL_S3", "AWS_ENDPOINT_URL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    with mock_aws():
        yield boto3.session.Session(region_name="eu-west-1")


def test_after_a_clean_destroy_the_check_finds_nothing(account: Any) -> None:
    # Things that are not the system's are not its business.
    account.client("rds").create_db_instance(
        DBInstanceIdentifier="someone-else", DBInstanceClass="db.t4g.micro", Engine="postgres",
        MasterUsername="u", MasterUserPassword="password123", AllocatedStorage=20,
    )  # fmt: skip
    account.client("logs").create_log_group(logGroupName="/other/app")
    assert aws.sweep(account) == []


def test_the_check_finds_what_a_destroy_left_by_its_tags_and_by_its_kind(account: Any) -> None:
    tags = [{"Key": "Project", "Value": "credit-risk-mlops"}, {"Key": "Stack", "Value": "system"}]
    ec2 = account.client("ec2")
    vpc = ec2.create_vpc(CidrBlock="10.40.0.0/16")["Vpc"]["VpcId"]
    subnet = ec2.create_subnet(VpcId=vpc, CidrBlock="10.40.0.0/24")["Subnet"]["SubnetId"]
    address = ec2.allocate_address(
        Domain="vpc", TagSpecifications=[{"ResourceType": "elastic-ip", "Tags": tags}]
    )["AllocationId"]
    ec2.create_nat_gateway(
        SubnetId=subnet, AllocationId=address,
        TagSpecifications=[{"ResourceType": "natgateway", "Tags": tags}],
    )  # fmt: skip
    # Left without tags: found by their names.
    account.client("rds").create_db_instance(
        DBInstanceIdentifier="credit-risk", DBInstanceClass="db.t4g.micro", Engine="postgres",
        MasterUsername="u", MasterUserPassword="password123", AllocatedStorage=20,
    )  # fmt: skip
    account.client("logs").create_log_group(logGroupName="/credit-risk/worker")
    account.client("ecs").create_cluster(clusterName="credit-risk")
    account.client("elbv2").create_load_balancer(
        Name="credit-risk", Subnets=[subnet], Scheme="internal"
    )

    left = aws.sweep(account)

    kinds = {item.split(":")[0] for item in left}
    assert {"NAT gateway", "elastic address", "database", "log group", "ECS cluster",
            "load balancer"} <= kinds  # fmt: skip
    assert any(item.startswith("tagged: ") for item in left)


# T43.5
def test_aws_down_is_by_hand_from_main_destroys_only_the_system_and_checks() -> None:
    workflow = _load("aws-down.yml")
    assert set(workflow["on"]) == {"workflow_dispatch"}
    assert "github.ref == 'refs/heads/main'" in _job("aws-down.yml")["if"]
    runs = _runs("aws-down.yml")
    assert _first(runs, "make aws-system-destroy") < _first(runs, "python -m ci.aws sweep")
    assert [
        s["if"] for s in _job("aws-down.yml")["steps"] if "aws-alert.sh" in s.get("run", "")
    ] == ["failure()"]


# T43.6
def test_the_workflows_of_the_system_take_turns_have_limits_and_clear_a_stale_lock() -> None:
    for name in SYSTEM:
        workflow = _load(name)
        assert workflow["concurrency"] == {"group": "aws-system", "cancel-in-progress": False}, name
        job = _job(name)
        assert 0 < job["timeout-minutes"] <= 120, name
        runs = _runs(name)
        clear = _first(runs, ".tflock")
        assert clear < _first(runs, "make aws-"), name
        assert "aws s3 rm" in runs[clear], name


# T43.7
def test_aws_data_uploads_the_source_once_after_checking_its_hash() -> None:
    workflow = _load("aws-data.yml")
    assert set(workflow["on"]) == {"workflow_dispatch"}
    assert "github.ref == 'refs/heads/main'" in _job("aws-data.yml")["if"]
    runs = _runs("aws-data.yml")
    upload = runs[_first(runs, "The source file")]
    # Already there: nothing is downloaded or sent again.
    assert re.search(r'if aws s3 ls "\$BUCKET/raw/\$SOURCE"; then\s+echo', upload)
    assert upload.index("sha256sum --check") < upload.index("aws s3 cp")
    assert "SOURCE_SHA256" in upload
    prepare = runs[_first(runs, "clock prepare")]
    assert 'SIM_SOURCE="$BUCKET/raw/$SOURCE"' in prepare
    assert 'SIM_CACHE="$BUCKET/simulator"' in prepare
