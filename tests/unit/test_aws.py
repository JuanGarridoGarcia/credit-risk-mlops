"""T43: turning the system on and off in AWS, and its hourly turn-off (D-184, D-197),
approved by Juan on 2026-12-01.

What the workflows decide is in ``ci/aws.py`` and is tested here without AWS (moto's for
the check after a destroy); how they are wired is read from their YAML, so an edit cannot
lose a rule that keeps the bill small.
"""

import json
import os
import re
import subprocess
import sys
import tomllib
from collections.abc import Callable, Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import boto3
import pytest
import yaml
from botocore.exceptions import WaiterError
from ci import aws
from moto import mock_aws

ROOT = Path(__file__).parents[2]
WORKFLOWS = ROOT / ".github" / "workflows"
#: The workflows of the system a person starts, or GitHub on its schedule.
SYSTEM = ("aws-up.yml", "aws-down.yml", "aws-ttl.yml", "aws-data.yml", "aws-golden.yml")
#: The jobs that run Terraform: aws-up and aws-golden do it through aws-session.
APPLY = ("aws-session.yml", "aws-down.yml", "aws-ttl.yml", "aws-data.yml")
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
    assert _job("aws-up.yml")["uses"] == "./.github/workflows/aws-session.yml"
    for good in ("1", "4", "12"):
        assert aws.hours(good) == int(good)
    for bad in ("0", "13", "20", "4h", "1.5", "-1", "", " ", "04x", "100"):
        with pytest.raises(aws.SessionError):
            aws.hours(bad)
    # Only a build lasts up to 20 hours (D-218), and aws-golden asks for them itself: a
    # person dispatching it types no hours, and aws-up offers no other kind.
    for good in ("1", "12", "20"):
        assert aws.hours(good, "build") == int(good)
    for bad in ("0", "21", "24", "20h"):
        with pytest.raises(aws.SessionError):
            aws.hours(bad, "build")
    golden = _load("aws-golden.yml")
    assert "hours" not in golden["on"]["workflow_dispatch"]["inputs"]
    assert golden["jobs"]["start"]["with"]["hours"] == "20"
    assert golden["jobs"]["start"]["with"]["save_version"]
    assert "save_version" not in _job("aws-up.yml")["with"]
    session = _job("aws-session.yml")
    assert session["env"]["KIND"] == "${{ inputs.save_version != '' && 'build' || 'demo' }}"
    steps = _runs("aws-session.yml")
    assert '--hours "$HOURS" --kind "$KIND"' in steps[_first(steps, "ci.aws marker")]
    assert 'hours "$HOURS" --kind "$KIND"' in steps[_first(steps, "python -m ci.aws hours")]
    # Both checks come before anything is asked of AWS.
    first_aws = _first(steps, "aws-token.sh")
    assert _first(steps, "python -m ci.aws hours") < first_aws
    assert _first(steps, "actions/workflows/aws-ttl.yml") < first_aws


def test_aws_up_refuses_to_start_when_the_hourly_turn_off_is_disabled() -> None:
    steps = _runs("aws-session.yml")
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
        (
            {
                "kind": "demo",
                "started_at": "2026-12-03T12:00:00Z",
                "expires_at": "2026-12-04T00:00:01Z",
            },
            NOW,
            True,
        ),
        # A build lasts up to 20 hours (D-218), and not a second more.
        (
            {
                "kind": "build",
                "started_at": "2026-12-03T12:00:00Z",
                "expires_at": "2026-12-04T08:00:00Z",
            },
            NOW,
            False,
        ),
        (
            {
                "kind": "build",
                "started_at": "2026-12-03T12:00:00Z",
                "expires_at": "2026-12-04T08:00:01Z",
            },
            NOW,
            True,
        ),
        # A kind nobody knows: nobody asked for that either.
        (
            {
                "kind": "forever",
                "started_at": "2026-12-03T12:00:00Z",
                "expires_at": "2026-12-03T16:00:00Z",
            },
            NOW,
            True,
        ),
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
        "session": "gh-1", "kind": "demo", "started_at": "2026-12-03T14:00:00Z",
        "expires_at": "2026-12-03T18:00:00Z",
    }  # fmt: skip
    assert not aws.expired(json.dumps(written), NOW + timedelta(hours=3, minutes=59))
    assert aws.expired(json.dumps(written), NOW + timedelta(hours=4))
    with pytest.raises(aws.SessionError):
        aws.marker("gh-1", 13, NOW)
    built = aws.marker("gh-2", 20, NOW, "build")
    assert (built["kind"], built["expires_at"]) == ("build", "2026-12-04T10:00:00Z")
    assert not aws.expired(json.dumps(built), NOW + timedelta(hours=19, minutes=59))
    assert aws.expired(json.dumps(built), NOW + timedelta(hours=20))


def test_the_command_line_answers_ended_or_still_on(tmp_path: Path) -> None:
    marker = tmp_path / "session.json"
    assert aws.main(["expired", str(marker)]) == 0  # no marker: ended
    future = datetime.now(UTC) + timedelta(hours=1)
    marker.write_text(json.dumps(aws.marker("gh-1", 2, future - timedelta(hours=1))))
    assert aws.main(["expired", str(marker)]) == aws.STILL_ON
    assert aws.main(["hours", "13"]) == 1
    assert aws.main(["hours", "3"]) == 0
    assert aws.main(["hours", "20", "--kind", "build"]) == 0
    assert aws.main(["marker", "--session", "gh-1", "--hours", "2"]) == 0
    assert aws.main(["marker", "--session", "gh-1", "--hours", "20"]) == 1
    assert aws.main(["marker", "--session", "gh-1", "--hours", "20", "--kind", "build"]) == 0


# T43.3
def test_aws_up_writes_the_end_first_waits_with_a_limit_and_destroys_everything_on_failure() -> (
    None
):
    steps = _runs("aws-session.yml")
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
    job = _job("aws-session.yml")
    destroy = [s for s in job["steps"] if "make aws-system-destroy" in s.get("run", "")]
    assert len(destroy) == 1
    # Also when the run is cancelled or cut by a limit (E-078). A build that started well
    # is destroyed by the last job of aws-golden, whatever happens (T46.7).
    assert destroy[0]["if"] == "(failure() || cancelled()) && steps.marker.outcome != 'skipped'"
    assert "python -m ci.aws sweep" in destroy[0]["run"]
    alert = [s for s in job["steps"] if "aws-alert.sh" in s.get("run", "")]
    assert [s["if"] for s in alert] == ["failure() || cancelled()"]


def test_the_wait_gives_up_at_its_limit_and_passes_only_on_a_healthy_system() -> None:
    outputs = {
        "cluster": {"value": "credit-risk"},
        "services": {"value": ["api", "mlflow"]},
        "urls": {"value": {name: f"https://{name}.example" for name in aws.EXPECTED}},
    }

    class Ecs:
        def __init__(self, running: int, health: list[str] | None = None) -> None:
            self.running = running
            # The health of the task of MLflow at each check, by its own health check.
            self.health = iter(health or [])

        def describe_services(self, cluster: str, services: list[str]) -> dict[str, Any]:
            return {
                "services": [
                    {"serviceName": n, "runningCount": self.running, "desiredCount": 1,
                     "deployments": [{}]}
                    for n in services
                ]
            }  # fmt: skip

        def list_tasks(self, cluster: str, serviceName: str, desiredStatus: str) -> Any:  # noqa: N803
            assert desiredStatus == "RUNNING"
            return {"taskArns": [f"arn:task/{serviceName}"]}

        def describe_tasks(self, cluster: str, tasks: list[str]) -> dict[str, Any]:
            (arn,) = tasks
            health = next(self.health, "HEALTHY") if arn.endswith("mlflow") else "HEALTHY"
            return {"tasks": [{"taskArn": arn, "healthStatus": health}]}

    def run(ecs: Ecs, status: dict[str, int]) -> list[float]:
        """The pauses between checks of a wait that passed."""
        ticks = iter(range(0, 10_000, 20))
        pauses: list[float] = []
        aws.wait(ecs, outputs, 600, status=status.__getitem__, sleep=pauses.append,
                 clock=lambda: next(ticks))  # fmt: skip
        return pauses

    healthy = {f"https://{n}.example{p}": c for n, (p, c) in aws.EXPECTED.items()}
    # Healthy three checks in a row, 20 s apart: it passes on the third.
    assert run(Ecs(1), healthy) == [20, 20]

    # A task restarting in a loop never reaches running: the wait stops at its limit.
    with pytest.raises(aws.SessionError, match="not healthy after 600 s: api, mlflow"):
        run(Ecs(0), healthy)
    # Every address asks for its password, the live demo site too (D-261); one that is
    # open, as it answers 200, is not healthy either.
    assert set(aws.EXPECTED) == {"api", "mlflow", "prefect", "grafana"}
    assert set(aws.EXPECTED.values()) == {("/", 401)}
    for name in aws.EXPECTED:
        with pytest.raises(aws.SessionError, match=name):
            run(Ecs(1), {**healthy, f"https://{name}.example/": 200})
    # Behind its password MLflow cannot be seen from outside: its own health check is what
    # counts, and a task healthy for a moment between restarts does not pass (E-103).
    with pytest.raises(aws.SessionError, match="not healthy after 600 s: mlflow"):
        run(Ecs(1, ["UNHEALTHY"] * 1000), healthy)
    flapping = ["HEALTHY", "HEALTHY", "UNKNOWN", "HEALTHY", "HEALTHY", "HEALTHY"]
    assert len(run(Ecs(1, flapping), healthy)) == 5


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
    assert [s["if"] for s in steps if "aws-alert.sh" in s.get("run", "")] == [
        "failure() || cancelled()"
    ]
    # Never the data: no workflow but aws-data touches its stack.
    for name in ("aws-up.yml", "aws-down.yml", "aws-ttl.yml"):
        text = (WORKFLOWS / name).read_text()
        assert "aws-data" not in text.replace("aws-data.yml", ""), name
        assert "credit-risk-data" not in text, name
    # The photos live in the data bucket, but nothing of its stack is touched.
    for name in ("aws-session.yml", "aws-golden.yml"):
        text = (WORKFLOWS / name).read_text()
        assert "aws-data" not in text.replace("aws-data.yml", ""), name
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
        yield boto3.session.Session(region_name="eu-north-1")


def _write_the_bot(account: Any, kind: str = "SecureString") -> None:
    for name in aws.TELEGRAM:
        account.client("ssm").put_parameter(Name=name, Value="made-up", Type=kind, Overwrite=True)


def test_after_a_clean_destroy_the_check_finds_nothing(account: Any) -> None:
    # Things that are not the system's are not its business.
    account.client("rds").create_db_instance(
        DBInstanceIdentifier="someone-else", DBInstanceClass="db.t4g.micro", Engine="postgres",
        MasterUsername="u", MasterUserPassword="password123", AllocatedStorage=20,
    )  # fmt: skip
    account.client("logs").create_log_group(logGroupName="/other/app")
    # The bot of Telegram, written by hand by the owner, outlives every session (D-262).
    _write_the_bot(account)
    assert aws.sweep(account) == []
    assert aws.telegram_missing(account.client("ssm")) == []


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


def test_what_the_search_by_tags_still_lists_after_a_delete_is_asked_to_its_service(
    account: Any,
) -> None:
    # The search by tags lags behind deletes (E-098): it still lists what is gone. Each ARN
    # is asked to its own service; only what that service says is gone is dropped.
    ec2 = account.client("ec2")
    vpc = ec2.create_vpc(CidrBlock="10.41.0.0/16")["Vpc"]["VpcId"]
    kept = ec2.create_security_group(GroupName="kept", Description="d", VpcId=vpc)["GroupId"]
    gone = ec2.create_security_group(GroupName="gone", Description="d", VpcId=vpc)["GroupId"]
    ec2.delete_security_group(GroupId=gone)
    ecs = account.client("ecs")
    cluster = ecs.create_cluster(clusterName="credit-risk")["cluster"]["clusterArn"]
    ecs.delete_cluster(cluster=cluster)
    definition = ecs.register_task_definition(
        family="credit-risk-api",
        containerDefinitions=[{"name": "api", "image": "x", "memory": 512}],
    )["taskDefinition"]["taskDefinitionArn"]
    ecs.deregister_task_definition(taskDefinition=definition)
    elbv2 = account.client("elbv2")
    group = elbv2.create_target_group(Name="credit-risk-api", Protocol="HTTP", Port=80,
                                      VpcId=vpc)["TargetGroups"][0]["TargetGroupArn"]  # fmt: skip
    elbv2.delete_target_group(TargetGroupArn=group)
    balancing = "arn:aws:elasticloadbalancing:eu-north-1:123456789012:"
    prefix = "arn:aws:ec2:eu-north-1:123456789012:"
    task = "arn:aws:ecs:eu-north-1:123456789012:task/credit-risk"
    stale = [
        f"{prefix}security-group/{kept}",
        f"{prefix}security-group/{gone}",
        f"{prefix}vpc/vpc-0000000000000000a",
        f"{prefix}natgateway/nat-0000000000000000a",
        cluster,
        "arn:aws:ecs:eu-north-1:123456789012:service/credit-risk/api",
        definition,
        group,
        f"{balancing}loadbalancer/app/credit-risk/0000000000000000",
        f"{balancing}listener/app/credit-risk/0000000000000000/0000000000000000",
        "arn:aws:lambda:eu-north-1:123456789012:function:credit-risk-killswitch",
        "arn:aws:ssm:eu-north-1:123456789012:parameter/credit-risk/web-password",
        # A task of a service that stopped keeps its tags for a while (E-102); one that
        # ECS no longer knows is gone too, and one still running stays.
        f"{task}/stopped",
        f"{task}/forgotten",
        f"{task}/running",
        # A kind it does not know how to ask stays: nothing is dropped without an answer.
        "arn:aws:scheduler:eu-north-1:123456789012:schedule/default/credit-risk-killswitch",
        "not-an-arn",
    ]

    class Lagging:
        def get_paginator(self, _: str) -> Any:
            class Pages:
                def paginate(self, **_: Any) -> list[dict[str, Any]]:
                    return [{"ResourceTagMappingList": [{"ResourceARN": a} for a in stale]}]

            return Pages()

    class Tasks:
        """moto cannot run a task on Fargate: ECS answers for its tasks here."""

        def __init__(self, ecs: Any) -> None:
            self.ecs = ecs

        def __getattr__(self, name: str) -> Any:
            return getattr(self.ecs, name)

        def describe_tasks(self, cluster: str, tasks: list[str]) -> dict[str, Any]:
            assert cluster == "credit-risk"
            status = {f"{task}/stopped": "STOPPED", f"{task}/running": "RUNNING"}
            return {"tasks": [{"taskArn": a, "lastStatus": status[a]} for a in tasks
                              if a in status]}  # fmt: skip

    class Session:
        def client(self, name: str, **kwargs: Any) -> Any:
            if name == "resourcegroupstaggingapi":
                return Lagging()
            if name == "ecs":
                return Tasks(account.client(name, **kwargs))
            return account.client(name, **kwargs)

    left = [item for item in aws.sweep(Session()) if item.startswith("tagged: ")]

    kept = [stale[0], f"{task}/running", stale[-2], stale[-1]]
    assert left == sorted(f"tagged: {arn}" for arn in kept)


def test_the_check_asks_us_east_1_only_for_cloudfront(account: Any) -> None:
    # Outside the region of the system, the apply role and the rules of the account allow
    # only a few global services; the search by tags is not one of them (E-088).
    asked: list[tuple[str, str]] = []

    class Recording:
        def client(self, service: str, region_name: str | None = None) -> Any:
            asked.append((service, region_name or account.region_name))
            return account.client(service, region_name=region_name)

    assert aws.sweep(Recording()) == []
    assert {service for service, region in asked if region == "us-east-1"} == {"cloudfront"}
    assert {region for _, region in asked} == {"eu-north-1", "us-east-1"}


class _Ecs:
    """The ECS of a session: tasks by ARN, with their group and status. Stopping a task
    stops it; a service starts a new copy of a task of its own that is stopped."""

    class exceptions:  # noqa: N801 - as boto3 names it
        class ClusterNotFoundException(Exception):  # noqa: N818 - as boto3 names it
            pass

    def __init__(self, tasks: dict[str, str], cluster: bool = True, stops: bool = True) -> None:
        self.groups = dict(tasks)
        self.running = set(tasks)
        self.cluster, self.stops = cluster, stops
        self.stopped: list[str] = []
        self.started = 0

    def get_paginator(self, name: str) -> Any:
        assert name == "list_tasks"
        ecs = self

        class Pages:
            def paginate(self, cluster: str, desiredStatus: str) -> Iterator[dict[str, Any]]:  # noqa: N803
                if not ecs.cluster:
                    raise ecs.exceptions.ClusterNotFoundException(cluster)
                if desiredStatus == "RUNNING":
                    yield {"taskArns": sorted(ecs.running)}
                else:
                    yield {"taskArns": []}

        return Pages()

    def describe_tasks(self, cluster: str, tasks: list[str]) -> dict[str, Any]:
        assert len(tasks) <= 100
        return {"tasks": [{"taskArn": arn, "group": self.groups[arn],
                           "containers": [{"exitCode": 0}]} for arn in tasks]}  # fmt: skip

    def stop_task(self, cluster: str, task: str, reason: str) -> None:
        self.stopped.append(task)
        if self.stops:
            self.running.discard(task)
        if self.groups[task].startswith("service:"):
            self.started += 1  # its service starts it again, pulling the image

    def run_task(self, **_: Any) -> dict[str, Any]:
        self.groups["arn:replay"] = "family:credit-risk-replay"
        self.running.add("arn:replay")
        return {"tasks": [{"taskArn": "arn:replay"}], "failures": []}

    def get_waiter(self, name: str) -> Any:
        assert name == "tasks_stopped"
        ecs = self

        class Waiter:
            def wait(self, cluster: str, tasks: list[str], WaiterConfig: dict[str, int]) -> None:  # noqa: N803
                if set(tasks) & ecs.running:
                    raise WaiterError("TasksStopped", "Max attempts exceeded", {})

        return Waiter()


# T43.8
def test_before_every_destroy_the_one_off_tasks_are_stopped_and_never_the_services() -> None:
    tasks = {
        "arn:api": "service:api",
        "arn:clock": "service:clock",
        "arn:save": "family:credit-risk-save",
        "arn:replay": "family:credit-risk-replay",
    }
    ecs = _Ecs(tasks)
    assert aws.stop_tasks(ecs) == ["arn:replay", "arn:save"]
    # The services' tasks are not touched: stopped, they would start again and pull
    # their image through the NAT, for nothing.
    assert ecs.stopped == ["arn:replay", "arn:save"]
    assert ecs.started == 0
    assert ecs.running == {"arn:api", "arn:clock"}
    # More than a page of the API (100) is stopped too.
    many = {f"arn:{n:03}": "family:credit-risk-restore" for n in range(250)}
    assert len(aws.stop_tasks(_Ecs(many))) == 250
    # Nothing to stop, or no cluster at all (already destroyed): nothing happens.
    assert aws.stop_tasks(_Ecs({"arn:api": "service:api"})) == []
    assert aws.stop_tasks(_Ecs(tasks, cluster=False)) == []
    # A task that does not stop is an error, which the destroy does not wait for.
    with pytest.raises(WaiterError):
        aws.stop_tasks(_Ecs(tasks, stops=False))
    recipe = (ROOT / "Makefile").read_text().split("\naws-system-destroy:")[1].split("\n\n")[0]
    stop = recipe.index("python -m ci.aws stop-tasks")
    assert stop < recipe.index("destroy -input=false")
    line = recipe[stop:].split("\n")[0]
    assert re.search(r"stop-tasks \|\| echo", line), "stopping the tasks never blocks the destroy"
    # Every workflow that destroys does it through that recipe.
    for name in ("aws-down.yml", "aws-ttl.yml", "aws-session.yml"):
        text = (WORKFLOWS / name).read_text()
        assert "make aws-system-destroy" in text, name
        assert "terraform destroy" not in text, name


def test_a_one_off_task_past_its_limit_is_stopped_and_fails_the_step() -> None:
    outputs = {
        "cluster": {"value": "credit-risk"},
        "one_off_tasks": {"value": {"replay": "arn:task-definition/credit-risk-replay:1"}},
        "network": {"value": {"subnets": ["subnet-1"], "security_groups": ["sg-1"]}},
    }
    ecs = _Ecs({}, stops=True)
    with pytest.raises(aws.SessionError, match="replay did not end within 60 s: stopped"):
        aws.run_task(ecs, outputs, "replay", 60)
    assert ecs.stopped == ["arn:replay"]
    assert ecs.running == set()

    # A task that ends well within its limit passes, and nothing is stopped.
    class Quick(_Ecs):
        def run_task(self, **kwargs: Any) -> dict[str, Any]:
            started = super().run_task(**kwargs)
            self.running.discard("arn:replay")  # it ended by itself, with code 0
            return started

    quick = Quick({})
    aws.run_task(quick, outputs, "replay", 60)
    assert quick.stopped == []


# T43.5
def test_aws_down_is_by_hand_from_main_destroys_only_the_system_and_checks() -> None:
    workflow = _load("aws-down.yml")
    assert set(workflow["on"]) == {"workflow_dispatch"}
    assert "github.ref == 'refs/heads/main'" in _job("aws-down.yml")["if"]
    runs = _runs("aws-down.yml")
    assert _first(runs, "make aws-system-destroy") < _first(runs, "python -m ci.aws sweep")
    assert [
        s["if"] for s in _job("aws-down.yml")["steps"] if "aws-alert.sh" in s.get("run", "")
    ] == ["failure() || cancelled()"]


# T43.6
def test_the_workflows_of_the_system_take_turns_have_limits_and_clear_a_stale_lock() -> None:
    for name in SYSTEM:
        workflow = _load(name)
        assert workflow["concurrency"] == {"group": "aws-system", "cancel-in-progress": False}, name
    for name in APPLY:
        if name != "aws-session.yml":  # its limits are T46.7's
            assert 0 < _job(name)["timeout-minutes"] <= 120, name
    # Every job that changes the system clears a stale lock first: in each workflow of
    # the system, whichever job it is (the end of aws-golden too).
    changing = re.compile(r"make aws-(system-apply|system-destroy|data)\b")
    found = set()
    for name in (*SYSTEM, "aws-session.yml"):
        for job_name, job in _load(name)["jobs"].items():
            runs = [f"{s.get('name', '')}\n{s.get('run', '')}" for s in job.get("steps", [])]
            text = "\n".join(runs)
            if not changing.search(text):
                continue
            found.add(name)
            clear = re.search(r'aws s3 rm "\S+/terraform\.tfstate\.tflock"', text)
            change = changing.search(text)
            assert clear, (name, job_name)
            assert change, (name, job_name)
            assert clear.start() < change.start(), (name, job_name)
    assert found >= {*APPLY, "aws-golden.yml"}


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


# T43.9
def test_every_workflow_that_runs_make_data_installs_the_command_line_of_kaggle() -> None:
    """`make data` downloads with ``kaggle``, which lives only in some dependency groups;
    the default ones do not have it (E-094)."""
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text())
    with_kaggle = {
        group
        for group, requirements in pyproject["dependency-groups"].items()
        if any(re.match(r"kaggle\b", r) for r in requirements if isinstance(r, str))
    }
    assert with_kaggle, "no dependency group holds kaggle"
    installs = re.compile(
        r"uv sync\b[^\n]*(--all-groups|" + "|".join(rf"--group {g}\b" for g in with_kaggle) + r")"
        r"|^\s*make install\b",
        re.MULTILINE,
    )
    found = []
    for path in sorted(WORKFLOWS.glob("*.yml")):
        for job_name, job in _load(path.name)["jobs"].items():
            commands = [str(step.get("run", "")) for step in job.get("steps", [])]
            for i, command in enumerate(commands):
                if re.search(r"^\s*make data\b", command, re.MULTILINE):
                    found.append(path.name)
                    assert any(installs.search(c) for c in commands[:i]), (path.name, job_name)
    assert "aws-data.yml" in found


# T43.10 (E-096): a system never applied has no state file, and `terraform state list`
# fails on it. Only that message means "nothing to destroy": any other failure to read the
# state stops the recipe, so a system that is on is never taken for off. Runs the text of
# the recipe itself with Terraform replaced (the image has no make).
@pytest.mark.parametrize(
    ("answer", "code", "ends", "destroys"),
    [
        ("Error: No state file was found!", 1, 0, False),
        ("", 0, 0, False),
        ("aws_ecs_cluster.main", 0, 0, True),
        ("Error: AccessDenied: not authorized to perform s3:GetObject", 1, 1, False),
    ],
    ids=["no-state", "empty-state", "resources", "denied"],
)
def test_the_destroy_finds_nothing_to_do_only_without_a_state_file(
    tmp_path: Path, answer: str, code: int, ends: int, destroys: bool
) -> None:
    recipe = (ROOT / "Makefile").read_text().split("\naws-system-destroy:")[1].split("\n\n")[0]
    start = recipe.index("$(TF_DESTROY_VARS)")
    script = recipe[start : recipe.index("\tfi", start) + 3].replace("\\\n", " ")
    terraform = tmp_path / "terraform"
    terraform.write_text(
        "#!/bin/sh\n"
        'case "$1" in\n'
        f'  state) printf "%s\\n" "{answer}" >&2; exit {code};;\n'
        '  destroy) echo "DESTROYED";;\n'
        "esac\n"
    )
    terraform.chmod(0o755)
    script = script.replace("$(TF_DESTROY_VARS)", "true").replace("$(TF_AWS)", str(terraform))
    result = subprocess.run(
        ["/bin/bash", "-c", script.replace("$$", "$")], capture_output=True, text=True
    )
    assert result.returncode == ends, result.stdout + result.stderr
    assert ("DESTROYED" in result.stdout) is destroys
    if not destroys and not ends:
        assert "nothing to destroy" in result.stdout
    if ends:
        assert "AccessDenied" in result.stdout, "the failure to read the state is shown"


def _running(pid: int) -> bool:
    """Whether a process runs; one that ended but was not reaped (a zombie) does not."""
    try:
        return Path(f"/proc/{pid}/stat").read_text().rsplit(") ", 1)[1].split()[0] != "Z"
    except (FileNotFoundError, IndexError):
        return False


# T43.11 (E-100): the token of GitHub expires in minutes, and a step can last hours.
def test_the_token_of_github_is_renewed_in_place_while_the_step_runs(tmp_path: Path) -> None:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    counter = tmp_path / "count"
    counter.write_text("0")
    # A GitHub that signs a new token at each call; it can be told to refuse.
    curl = bin_dir / "curl"
    curl.write_text(
        "#!/bin/sh\n"
        f'[ -f "{tmp_path}/refuse" ] && exit 22\n'
        f'n=$(( $(cat "{counter}") + 1 )); echo $n > "{counter}"\n'
        'printf \'{"value": "token-%s"}\\n\' "$n"\n'
    )
    curl.chmod(0o755)
    env = {
        "PATH": f"{bin_dir}:/usr/local/bin:/usr/bin:/bin",
        "RUNNER_TEMP": str(tmp_path),
        "AWS_ACCOUNT_ID": "123456789012",
        "GITHUB_RUN_ID": "1",
        "ACTIONS_ID_TOKEN_REQUEST_TOKEN": "t",
        "ACTIONS_ID_TOKEN_REQUEST_URL": "https://example.invalid/?a=1",
        "AWS_TOKEN_EVERY": "0.2",
    }
    script = ROOT / "ci" / "aws-token.sh"
    folder = tmp_path / "aws-token"

    def source(then: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["/bin/bash", "-c", f'. "{script}" && {then}'],
            env=env, capture_output=True, text=True, timeout=30,
        )  # fmt: skip

    def until(condition: Callable[[], bool], what: str) -> None:
        deadline = datetime.now(UTC) + timedelta(seconds=10)
        while not condition():
            assert datetime.now(UTC) < deadline, what

    try:
        first = source('echo "$AWS_WEB_IDENTITY_TOKEN_FILE"; cat "$AWS_WEB_IDENTITY_TOKEN_FILE"')
        assert first.returncode == 0, first.stderr
        assert first.stdout.split() == [str(folder / "token"), "token-1"]
        # The renewal goes on after the command that sourced it, and replaces the token whole.
        until(lambda: (folder / "token").read_text().strip() != "token-1", "never renewed")
        assert (folder / "token").read_text().startswith("token-")
        # A new step replaces the renewal of the last: one at a time.
        old = int((folder / "renewal.pid").read_text())
        assert _running(old)
        assert source("true").returncode == 0
        assert int((folder / "renewal.pid").read_text()) != old
        until(lambda: not _running(old), "the renewal of the last step still runs")
        # A token GitHub refuses at the start fails the step.
        (tmp_path / "refuse").touch()
        assert source("true").returncode != 0
    finally:
        pid = folder / "renewal.pid"
        if pid.exists() and _running(int(pid.read_text())):
            subprocess.run(["kill", pid.read_text().strip()], check=False)
    # Terraform sees the folder, not the file: a file mounted in Docker keeps its first copy.
    tf_aws = (ROOT / "Makefile").read_text().split("\nTF_AWS = ")[1].split("$(TERRAFORM_IMAGE)")[0]
    assert '"$$(dirname "$$AWS_WEB_IDENTITY_TOKEN_FILE"):/aws-token:ro"' in tf_aws
    assert '"$$AWS_WEB_IDENTITY_TOKEN_FILE:' not in tf_aws


# T43.12 (E-101): the destroy deletes the logs and the tasks of a failure.
def test_a_failure_writes_what_ecs_and_the_logs_say_before_the_destroy() -> None:
    outputs = {"cluster": {"value": "credit-risk"}, "services": {"value": ["api", "worker"]}}
    stopped = [f"arn:task/{n}" for n in range(101)]

    class Ecs:
        def describe_services(self, cluster: str, services: list[str]) -> dict[str, Any]:
            assert cluster == "credit-risk"
            return {"services": [
                {"serviceName": "api", "runningCount": 0, "desiredCount": 1,
                 "deployments": [{"rolloutState": "IN_PROGRESS"}],
                 "events": [{"createdAt": datetime(2026, 12, 10, 22, 30, tzinfo=UTC),
                             "message": f"event {n}"} for n in range(20)]},
                {"serviceName": "worker", "runningCount": 1, "desiredCount": 1,
                 "deployments": [{"rolloutState": "COMPLETED"}], "events": []},
            ]}  # fmt: skip

        def get_paginator(self, name: str) -> Any:
            assert name == "list_tasks"

            class Pages:
                def paginate(self, cluster: str, desiredStatus: str) -> list[dict[str, Any]]:  # noqa: N803
                    assert desiredStatus == "STOPPED"
                    return [{"taskArns": stopped[:100]}, {"taskArns": stopped[100:]}]

            return Pages()

        def describe_tasks(self, cluster: str, tasks: list[str]) -> dict[str, Any]:
            assert len(tasks) <= 100, "at most a page of the API at once"
            return {"tasks": [
                {"taskArn": a, "group": "service:api", "stopCode": "TaskFailedToStart",
                 "stoppedReason": "Task failed ELB health checks",
                 "containers": [{"name": "api", "exitCode": 137}]}
                if a != stopped[-1] else
                {"taskArn": a, "group": "family:credit-risk-replay",
                 "stopCode": "EssentialContainerExited", "stoppedReason": "exited",
                 "containers": [{"name": "replay", "exitCode": 1}]}
                for a in tasks
            ]}  # fmt: skip

    class Logs:
        def __init__(self) -> None:
            self.asked: list[str] = []

        def describe_log_streams(self, logGroupName: str, **kwargs: Any) -> dict[str, Any]:  # noqa: N803
            self.asked.append(logGroupName)
            assert kwargs == {"orderBy": "LastEventTime", "descending": True, "limit": 2}
            return {"logStreams": [{"logStreamName": "api/api/new"},
                                   {"logStreamName": "api/api/old"}]}  # fmt: skip

        def get_log_events(self, logStreamName: str, limit: int, **_: Any) -> dict[str, Any]:  # noqa: N803
            return {"events": [{"message": f"{logStreamName} line {n}\n"} for n in range(limit)]}

    logs = Logs()
    report = aws.diagnose(Ecs(), logs, outputs)
    text = "\n".join(report)
    assert "service api: 0 of 1 running, 1 deployment(s) (IN_PROGRESS)" in text
    # The newest events of each service, a few of them.
    assert "22:30:00 event 0" in text
    assert "event 7" in text
    assert "event 8" not in text
    # Every stopped task, why it stopped and the exit code of its container.
    assert "stopped tasks: 101" in text
    assert text.count("Task failed ELB health checks [api exit 137]") == 100
    assert "family:credit-risk-replay EssentialContainerExited: exited [replay exit 1]" in text
    # The last lines of the two newest tasks of the services in trouble, of the one-off
    # task that stopped, and always of the worker and the clock, where the flows run (here
    # the worker; this session has no clock): a healthy service in no trouble is not read.
    assert logs.asked == ["/credit-risk/api", "/credit-risk/replay", "/credit-risk/worker"]
    assert "api/api/new line 39" in text
    assert "api/api/old line 0" in text

    # Nothing here stops the destroy: a call that fails is written down, the rest goes on.
    class Broken(Ecs):
        def describe_services(self, cluster: str, services: list[str]) -> dict[str, Any]:
            raise RuntimeError("expired token")

    class Silent(Logs):
        def describe_log_streams(self, logGroupName: str, **kwargs: Any) -> dict[str, Any]:  # noqa: N803
            raise RuntimeError("no such group")

    # While the photo is built, the task build is read too, even still running: a build
    # that hangs says why only there (T46.18).
    logs = Logs()
    building = outputs | {"one_off_tasks": {"value": {"build": "arn:def/build", "save": "x"}}}
    aws.diagnose(Ecs(), logs, building)
    assert logs.asked == [
        "/credit-risk/api", "/credit-risk/build", "/credit-risk/replay", "/credit-risk/worker",
    ]  # fmt: skip

    report = aws.diagnose(Broken(), Silent(), outputs)
    assert "could not read the services: expired token" in report
    assert "stopped tasks: 101" in report
    assert "could not read the logs of api: no such group" in report
    assert "could not read the logs of worker: no such group" in report

    # The workflow writes it on a failure or a cancel, before the destroy, and it never
    # stops the destroy.
    job = _job("aws-session.yml")
    runs = [s.get("run", "") for s in job["steps"]]
    step = job["steps"][_first(runs, "python -m ci.aws diagnose")]
    assert _first(runs, "python -m ci.aws diagnose") < _first(runs, "make aws-system-destroy")
    assert step["if"] == "(failure() || cancelled()) && steps.marker.outcome != 'skipped'"
    assert step["continue-on-error"] is True
    assert step["timeout-minutes"] <= 5


# T43.13 (E-105): the limits of the replay are checked against the times of AWS.
def test_after_the_replay_the_times_of_its_tasks_are_written_from_the_logs() -> None:
    def at(text: str) -> int:
        return int(datetime.fromisoformat(f"2026-12-11T{text}+00:00").timestamp() * 1000)

    def event(moment: str, task: str, end: str = "") -> dict[str, Any]:
        return {"timestamp": at(moment), "message": f"Task run '{task}' - {aws.FINISHED} {end}"}

    pages = [
        {"events": [event("09:59:24", "train-pd", "Completed()\n")]},
        {"events": [event("09:59:35", "train-lgd", "Completed()"), event("09:46:10", "load")]},
    ]
    asked: list[dict[str, Any]] = []

    class Paginator:
        def paginate(self, **kwargs: Any) -> list[dict[str, Any]]:
            asked.append(kwargs)
            return pages

    class Logs:
        def get_paginator(self, name: str) -> Paginator:
            assert name == "filter_log_events"
            return Paginator()

    # Oldest first, each with the time since the one before, read from the clock and
    # only the lines of what finished.
    assert aws.timings(Logs()) == [
        "09:46:10 Task run 'load' - Finished in state",
        "09:59:24 (+794 s) Task run 'train-pd' - Finished in state Completed()",
        "09:59:35 (+11 s) Task run 'train-lgd' - Finished in state Completed()",
    ]
    assert asked == [{"logGroupName": "/credit-risk/clock", "filterPattern": '"Finished in state"'}]
    # Those of the build: each month and photo, from the lines of the task build (D-214).
    asked.clear()
    pages = [{"events": [{"timestamp": at("10:00:00"), "message": "build: month 2014-01 done"}]}]
    assert aws.timings(Logs(), "build") == ["10:00:00 build: month 2014-01 done"]
    assert asked == [{"logGroupName": "/credit-risk/build", "filterPattern": '"build: "'}]

    class Broken:
        def get_paginator(self, name: str) -> Paginator:
            raise RuntimeError("expired token")

    assert aws.timings(Broken()) == ["could not read the logs of clock: expired token"]

    # The workflow writes them after the replay, whether it ended, failed or was cut, and
    # before the destroy; it never stops the run.
    job = _job("aws-session.yml")
    runs = [s.get("run", "") for s in job["steps"]]
    found = _first(runs, "python -m ci.aws timings")
    step = job["steps"][found]
    assert _first(runs, "--task replay") < found < _first(runs, "make aws-system-destroy")
    assert step["if"].startswith("always() && inputs.replay_to != ''")
    assert step["continue-on-error"] is True
    assert step["timeout-minutes"] == 1


def _variables(stack: str) -> dict[str, bool]:
    """The variables of a stack of Terraform, and whether each has a default."""
    text = (ROOT / "infra" / stack / "variables.tf").read_text()
    blocks = re.split(r'^variable "', text, flags=re.MULTILINE)[1:]
    return {b.split('"', 1)[0]: re.search(r"^\s+default\s+=", b, re.MULTILINE) is not None
            for b in blocks}  # fmt: skip


# T43.18 (D-262)
def test_before_paying_a_demo_knows_whether_the_bot_is_there_and_goes_on_without_it(
    account: Any, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(aws, "_session", lambda: account)
    calls: list[str] = []
    account.events.register("before-call.ssm", lambda model, **_: calls.append(model.name))

    def asked(kind: str) -> tuple[str, str]:
        assert aws.main(["telegram", "--kind", kind]) == 0
        said = capsys.readouterr()
        return said.out.strip(), said.err

    # Not there: the session goes on, and says which one is missing.
    out, err = asked("demo")
    assert out == "false"
    assert all(name in err for name in aws.TELEGRAM)
    # Only one of the two: it would not start either.
    ssm = account.client("ssm")
    ssm.put_parameter(Name=aws.TELEGRAM[0], Value="made-up", Type="SecureString")
    out, err = asked("demo")
    assert out == "false"
    assert aws.TELEGRAM[1] in err
    assert aws.TELEGRAM[0] not in err
    # In clear, it does not count.
    _write_the_bot(account, "String")
    assert asked("demo")[0] == "false"
    _write_the_bot(account)
    assert asked("demo") == ("true", "")
    # A build never sends, and says nothing is missing.
    assert asked("build") == ("false", "")
    # It asks whether they exist, and never for what they hold.
    assert set(calls) == {"DescribeParameters", "PutParameter"}

    # In the session: before anything is created or its end is written, for every kind; and
    # what it answered is what the summary says.
    steps = _job("aws-session.yml")["steps"]
    runs = [s.get("run", "") for s in steps]
    look = _first(runs, "python -m ci.aws telegram")
    assert '--kind "$KIND"' in runs[look]
    assert "if" not in steps[look]
    assert 'echo "TF_VAR_telegram=$telegram" >> "$GITHUB_ENV"' in runs[look]
    assert look < _first(runs, "python -m ci.aws marker") < _first(runs, "make aws-system-apply")
    summary = runs[_first(runs, "The system is on until")]
    assert '[ "$TF_VAR_telegram" = true ]' in summary
    # The repository is public, and so are its summaries: they name where each password is,
    # and never read one.
    assert "/credit-risk/demo-password" in summary
    for run in runs:
        assert "get-parameter" not in run


# T43.14 (E-106): Terraform runs in a container and sees only what is passed into it.
def test_every_variable_the_workflows_set_reaches_the_container_of_terraform() -> None:
    makefile = (ROOT / "Makefile").read_text().replace("\\\n", " ")
    (definition,) = re.findall(r"^TF_AWS = (.*)$", makefile, re.MULTILINE)
    # The apply and the destroy of the system both run through it.
    assert "$(TF_AWS) apply" in makefile
    assert "$(TF_AWS) destroy" in makefile
    passed = set(re.findall(r"-e TF_VAR_(\w+)\b", definition))
    written: set[str] = set()
    for workflow in sorted(WORKFLOWS.glob("aws-*.yml")):
        written |= set(re.findall(r"\bTF_VAR_(\w+)=", workflow.read_text()))
    variables = _variables("system")
    # Every variable a workflow of the system sets is one of the system and reaches it.
    assert written, "the workflows set the variables of the session"
    assert written <= set(variables), written - set(variables)
    assert written <= passed, f"never reach Terraform: {sorted(written - passed)}"
    # Every variable with no default is passed: Terraform would stop and ask for it.
    assert {name for name, default in variables.items() if not default} <= passed
    # Only variables of the system are passed, and the session's own four are among them.
    assert passed <= set(variables)
    assert {"photo_version", "save_version", "replay_to", "replay_minutes"} <= passed


# T43.15 (E-106): a session built from the wrong values stops before anything runs.
def test_a_session_stops_when_terraform_did_not_build_what_it_asked_for(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    asked = {
        "session": "gh-1", "expires_at": "2026-12-12T12:00:00Z", "image_tag": "sha-abc1234",
        "photo_version": "v1/2015-12", "save_version": "v1", "replay_to": "2018-10",
        "replay_minutes": "135",
    }  # fmt: skip
    environ = {f"TF_VAR_{k}": v for k, v in asked.items()} | {"TF_VAR_services_running": "true"}
    assert aws.not_as_asked({"asked": {"value": asked}}, environ) == []
    # What the first build met: Terraform kept its defaults.
    defaults = asked | {"replay_to": "2014-01", "replay_minutes": "20", "save_version": "",
                        "photo_version": ""}  # fmt: skip
    assert aws.not_as_asked({"asked": {"value": defaults}}, environ) == [
        "photo_version: asked 'v1/2015-12', Terraform got ''",
        "replay_minutes: asked '135', Terraform got '20'",
        "replay_to: asked '2018-10', Terraform got '2014-01'",
        "save_version: asked 'v1', Terraform got ''",
    ]
    # A variable the workflow did not set is not compared (a demo from T0 has no photo).
    del environ["TF_VAR_photo_version"]
    only_photo = asked | {"photo_version": ""}
    assert aws.not_as_asked({"asked": {"value": only_photo}}, environ) == []

    # The command line answers 1 and says what differs, 0 when built as asked.
    outputs = tmp_path / "outputs.json"
    outputs.write_text(json.dumps({"asked": {"value": defaults}}))
    with pytest.MonkeyPatch.context() as patch:
        for name, value in environ.items():
            patch.setenv(name, value)
        assert aws.main(["asked", "--outputs", str(outputs)]) == 1
        assert "not as asked: replay_to: asked '2018-10'" in capsys.readouterr().err
        outputs.write_text(json.dumps({"asked": {"value": only_photo}}))
        assert aws.main(["asked", "--outputs", str(outputs)]) == 0

    # Terraform reports every variable the session sets, its services aside, which change
    # between the two applies.
    text = (ROOT / "infra" / "system" / "outputs.tf").read_text()
    block = text[text.index('output "asked"') :]
    block = block[: block.index("\n}\n")]
    reported = set(re.findall(r"^\s+(\w+)\s+=\s+(?:tostring\()?var\.(\w+)", block, re.MULTILINE))
    assert all(key == var for key, var in reported)
    session = (WORKFLOWS / "aws-session.yml").read_text()
    written = set(re.findall(r"\bTF_VAR_(\w+)=", session)) - {"services_running"}
    assert {key for key, _ in reported} == written
    # Each apply of the session is checked at once, in its own step.
    steps = _job("aws-session.yml")["steps"]
    applies = [s for s in steps if "make aws-system-apply" in s.get("run", "")]
    assert len(applies) == 2
    for step in applies:
        lines = [line.strip() for line in step["run"].strip().splitlines()]
        assert lines[0].endswith("make aws-system-apply")
        assert (
            lines[1] == "uv run --frozen python -m ci.aws asked --outputs infra/system/outputs.json"
        )


#: A command substitution on its own line, as the whole value of a variable: its failure
#: fails the step (bash -e), unlike one inside the arguments of a command (E-111).
ASSIGNED = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*="\$\([^()]*(\([^()]*\)[^()]*)*\)"$')


# T43.17 (E-111): a value handed to a later step or job never hides a failure.
def test_a_value_handed_to_a_later_step_is_never_the_output_of_a_failure_lost_in_an_echo() -> None:
    # Why: GitHub runs each step with bash -e, which stops on a failed assignment and not
    # on a failure inside the arguments of echo.
    def runs(script: str) -> bool:
        done = subprocess.run(["bash", "-e", "-c", script], capture_output=True, check=False)
        return done.returncode == 0

    assert runs('echo "state=$(false)"; true')
    assert not runs('state="$(false)"; echo "state=$state"')

    checked, wrong = 0, []
    for path in sorted(WORKFLOWS.glob("*.yml")):
        for name, job in _load(path.name)["jobs"].items():
            for step in job.get("steps", []):
                script = step.get("run", "")
                if "GITHUB_OUTPUT" not in script and "GITHUB_ENV" not in script:
                    continue
                checked += 1
                for line in script.splitlines():
                    text = line.strip()
                    if re.search(r"\$\((?!\()", text) and not ASSIGNED.match(text):
                        wrong.append(f"{path.name} {name}: {text}")
    assert checked >= 6, "the steps that hand values on are found"
    assert wrong == [], "\n".join(wrong)


#: Values each variable of the system may take in a session that builds, to read the
#: commands of its tasks as ECS runs them.
SAMPLE = {"save_version": "v42", "photo_version": "v41/2016-07", "replay_to": "2018-10",
          "replay_minutes": "30"}  # fmt: skip


def _commands() -> dict[str, list[str]]:
    """The command of each one-off task of the system, with sample values in place of its
    variables, from services.tf."""
    text = (ROOT / "infra" / "system" / "services.tf").read_text()
    found = {}
    for name, body in re.findall(r"^      (\w+) = \{\n(.*?)^      \}", text, re.M | re.S):
        command = re.search(r"command = \[(.*?)\]\n", body, re.S)
        if not command or name not in {"migrate", "replay", "restore", "build"}:
            continue
        words = []
        for word in re.findall(r'"[^"]*"|tostring\([^)]*\)|var\.\w+', command[1]):
            if word.startswith("tostring("):
                (variable, factor) = re.fullmatch(r"tostring\(var\.(\w+) \* (\d+)\)", word).groups()  # type: ignore[union-attr]
                words.append(str(int(SAMPLE[variable]) * int(factor)))
            elif word.startswith("var."):
                words.append(SAMPLE[word.removeprefix("var.")])
            else:
                words.append(re.sub(r"\$\{var\.(\w+)\}", lambda m: SAMPLE[m[1]], word[1:-1]))
        found[name] = words
    return found


# T43.16 (E-106, E-107): what Terraform asks a task to run is what its code understands,
# and every deployment of Prefect asked for by name is one the clock serves.
def test_every_one_off_task_runs_a_command_its_code_parses_and_a_deployment_that_exists() -> None:
    from credit_risk import flows, migrate
    from credit_risk.simulator import build, clock, golden

    commands = _commands()
    assert set(commands) == {"migrate", "replay", "restore", "build"}
    # Each python command is parsed by the parser of its module, as the task would.
    assert commands["migrate"] == ["python", "-m", "credit_risk.migrate"]
    assert callable(migrate.main)
    args = build.parser().parse_args(commands["build"][3:])
    assert commands["build"][:3] == ["python", "-m", "credit_risk.simulator.build"]
    assert (args.version, args.final) == ("v42", "2018-10")
    assert (args.every_minutes, args.month_limit_minutes) == (90, 120)  # the defaults
    args = golden.parser().parse_args(commands["restore"][3:])
    assert commands["restore"][:3] == ["python", "-m", "credit_risk.simulator.golden"]
    assert (args.command, args.version) == ("restore", "v41/2016-07")
    # The replay is Prefect's own command line: every option it is given exists.
    replay = commands["replay"]
    assert replay[:3] == ["prefect", "deployment", "run"]
    assert replay[4:] == ["--param", "until=2018-10", "--watch", "--watch-timeout", "1800"]
    prefect = Path(sys.executable).parent / "prefect"
    # Without colours: CI sets FORCE_COLOR, and its escape codes stick to each option.
    plain = {k: v for k, v in os.environ.items() if k != "FORCE_COLOR"} | {"NO_COLOR": "1"}
    usage = subprocess.run([str(prefect), "deployment", "run", "--help"], capture_output=True,
                           text=True, check=True, env=plain).stdout  # fmt: skip
    usage = re.sub(r"\x1b\[[0-9;]*m", "", usage)
    for option in ("--param", "--watch", "--watch-timeout"):
        assert re.search(rf"(^|\s){re.escape(option)}(\s|$)", usage, re.M), option

    # Every deployment named anywhere is one the clock or the worker serves.
    served = {f"{d.flow_name}/{d.name}" for d in clock.deployments()}
    assert served == {"advance/advance", "replay/replay"}
    served.add(f"{flows.monthly.name}/{flows.FLOW}")
    named = {replay[3], build.REPLAY}
    makefile = (ROOT / "Makefile").read_text()
    named |= set(re.findall(r"prefect deployment run (\S+)", makefile))
    assert named <= served, named - served
    # The health checks name no deployment: each process writes its ready file only after
    # every deployment it serves exists (D-222; T16.12, T16.10 and T17.8).
