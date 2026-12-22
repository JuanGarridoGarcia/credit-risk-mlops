"""The sessions of the system in AWS (D-184, D-197): what the workflows decide and check.

The workflows ``aws-up``, ``aws-down``, ``aws-ttl`` and ``aws-data`` run Terraform through
the Makefile; this module holds the rest, so it can be tested without AWS:

- ``hours``: the length of a session asked for, a whole number from 1 to 12 for a demo,
  up to 20 for a build of the photo (T43.1, D-218).
- ``marker`` and ``expired``: the end of a session, written to the state bucket before
  anything is created, and the decision of the hourly workflow (T43.2, T43.3).
- ``run-task`` and ``wait``: the one-off tasks of a start (migrations, replay), and the
  wait for a healthy system, both with a time limit (T43.3).
- ``launch`` and ``watch``: the task that builds the photo, started without waiting, and
  watched for a few hours at a time by the jobs of ``aws-golden`` (T46.18, D-214).
- ``quota``: whether the account may run the tasks of a session on Fargate (T46.11).
- ``may-build``: whether a build of the photo may start (T46.9).
- ``may-measure``: whether the single measurement of the business value may run (T67.1).
- ``asked``: right after each apply, that Terraform received every variable of the session
  as the workflow set it (E-106).
- ``diagnose``: when a session fails, what ECS and the logs say about its services, printed
  before the destroy deletes them (E-101).
- ``timings``: after the replay, when each of its tasks finished, read from the logs of the
  clock (E-105); after a build, when each month and photo ended, from those of the build.
- ``stop-tasks``: before every destroy, the one-off tasks still running are stopped,
  since ECS cannot delete a cluster that runs one (E-081).
- ``sweep``: after every destroy, what of the system is left in AWS, by its tags and by
  the kinds of resource that cost, in Stockholm, and CloudFront in us-east-1 (T43.4).

Everything is in UTC. Credentials come from the role of the run (OIDC), never from here.

Usage (from the root of the repository)::

    python -m ci.aws hours 4
    python -m ci.aws marker --session gh-123 --hours 4 > session.json
    python -m ci.aws marker --session gh-123-1 --hours 20 --kind build > session.json
    python -m ci.aws expired session.json         # exit 0: expired, 3: still on
    python -m ci.aws run-task --outputs out.json --task migrate --timeout 900
    python -m ci.aws launch --outputs out.json --task build > build.arn
    python -m ci.aws watch --task "$(cat build.arn)" --minutes 340   # done, or still running
    python -m ci.aws wait --outputs out.json --timeout 1800
    python -m ci.aws quota --kind build           # before anything is created
    python -m ci.aws asked --outputs out.json     # exit 0: built as asked, 1: not
    python -m ci.aws diagnose --outputs out.json  # after a failure, before the destroy
    python -m ci.aws timings                      # after a replay, ended or cut
    python -m ci.aws timings --service build      # after a build, ended or cut
    python -m ci.aws stop-tasks                   # before a destroy
    python -m ci.aws may-build --confirm build --force false --pointer current.json \
        --commit abc1234 --attempt 1
    python -m ci.aws may-measure --confirm measure --result result.json --successes 0
    python -m ci.aws sweep                        # exit 0: nothing left, 1: something
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterable, Mapping
from datetime import UTC, datetime, timedelta
from functools import partial
from pathlib import Path
from typing import Any, Final

from botocore.exceptions import BotoCoreError, ClientError, WaiterError

#: The longest session (D-184): the hourly workflow destroys anything that claims more.
MAX_HOURS: Final = 12
#: The session that builds the photo lives at most this long, and nothing else may
#: (D-218): ``aws-golden`` asks for it itself; it is not something to type.
BUILD_HOURS: Final = 20
#: How long each kind of session may claim to last.
LONGEST: Final = {"demo": MAX_HOURS, "build": BUILD_HOURS}
#: The tags of everything the system creates (infra/system, default_tags).
TAGS: Final = {"Project": "credit-risk-mlops", "Stack": "system"}
#: Where the system lives, and where AWS keeps what CloudFront uses.
REGIONS: Final = ("eu-north-1", "us-east-1")
#: Names the system gives what it creates (infra/system).
PREFIX: Final = "credit-risk"
#: Exit code of ``expired`` when the session is still on.
STILL_ON: Final = 3


class SessionError(Exception):
    """A request the workflows must refuse."""


def hours(text: str, kind: str = "demo") -> int:
    """The hours of a session: a whole number from 1 to the longest its kind may last."""
    longest = LONGEST[kind]
    if not re.fullmatch(r"[1-9][0-9]?", text.strip()) or int(text) > longest:
        raise SessionError(f"hours must be a whole number from 1 to {longest}, not {text!r}")
    return int(text)


def _utc(text: str) -> datetime:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", text):
        raise ValueError(f"not a UTC time: {text!r}")
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)


def _text(moment: datetime) -> str:
    return moment.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def marker(session: str, length: int, now: datetime, kind: str = "demo") -> dict[str, Any]:
    """What a session writes before creating anything: who, what kind, since when, until
    when."""
    return {
        "session": session,
        "kind": kind,
        "started_at": _text(now),
        "expires_at": _text(now + timedelta(hours=hours(str(length), kind))),
    }


def expired(text: str | None, now: datetime) -> bool:
    """Whether the system must be destroyed now (T43.2).

    Without a marker, with one that cannot be read, of an unknown kind, or with one that
    claims more than its kind may last (``MAX_HOURS`` for a demo, a marker of before the
    kinds included, ``BUILD_HOURS`` for a build), the answer is yes: nothing stays on
    without an owner and an end.
    """
    if text is None:
        return True
    try:
        found = json.loads(text)
        started, ends = _utc(found["started_at"]), _utc(found["expires_at"])
        longest = LONGEST[found.get("kind", "demo")]
    except (ValueError, KeyError, TypeError):
        return True
    if ends - started > timedelta(hours=longest) or ends < started:
        return True
    return now.astimezone(UTC) >= ends


# ---------------------------------------------------------------- the quota of Fargate

#: The quota of the vCPU of Fargate on demand that a session may use at once (T46.11).
FARGATE_QUOTA: Final = ("fargate", "L-3032A538")
#: What a session runs at once at most, in vCPU: the services and its biggest one-off
#: tasks (infra/system, checked there by T46.11). Every session has the clock of 4 vCPU
#: (D-205, D-229), so a demo needs as much as a build.
NEEDED_VCPU: Final = {"build": 8.0, "demo": 8.0}


def fargate_quota(quotas: Any) -> float:
    """The vCPU of Fargate on demand the account may run at once in the region."""
    service, code = FARGATE_QUOTA
    try:
        found = quotas.get_service_quota(ServiceCode=service, QuotaCode=code)
    except quotas.exceptions.NoSuchResourceException:
        # Never changed in this account: AWS's default applies.
        found = quotas.get_aws_default_service_quota(ServiceCode=service, QuotaCode=code)
    return float(found["Quota"]["Value"])


def enough_fargate(quota: float, kind: str) -> None:
    """Refuse, before anything is created, a session the account could not run: its tasks
    would never start, and the session would be paid for nothing (T46.11)."""
    needed = NEEDED_VCPU[kind]
    if quota < needed:
        raise SessionError(
            f"the account may run {quota:g} vCPU of Fargate at once, and a {kind} needs "
            f"{needed:g}: ask AWS for more (Service Quotas, {FARGATE_QUOTA[1]}), it is free"
        )


# ---------------------------------------------------------------- building the photo


def may_build(
    confirm: str, force: bool, pointer: str | None, commit: str, attempt: int = 1
) -> None:
    """Whether ``aws-golden`` may build a photo, some 10 to 20 hours of AWS (T46.9): only
    when asked with the word ``build``, only as the first attempt of its run, and not again
    for the commit of the current photo unless forced. ``pointer`` is
    ``golden/current.json``, or None before the first.

    A second attempt of the same run would write photos under names its first attempt
    already used, and a photo is written once (T46.3): it would fail after paying for the
    start. A build that failed goes on in a new run that resumes it (D-220)."""
    if confirm.strip() != "build":
        raise SessionError(f"write build to confirm a build of the photo, not {confirm!r}")
    if attempt != 1:
        raise SessionError(
            f"attempt {attempt} of a build: start a new run, and resume from this one"
        )
    if not re.fullmatch(r"[0-9a-f]{7,40}", commit):
        raise SessionError(f"not a commit: {commit!r}")
    if pointer is None or force:
        return
    try:
        built = str(json.loads(pointer)["commit"])
    except (ValueError, KeyError, TypeError) as error:
        raise SessionError("the pointer to the current photo cannot be read") from error
    if built and (built.startswith(commit) or commit.startswith(built)):
        raise SessionError(
            f"the current photo was already built with {built}: force to build it again"
        )


# ---------------------------------------------------------------- the single measurement


def may_measure(confirm: str, result_exists: bool, successes: int) -> None:
    """Whether the workflow ``business-value`` may measure (T67.1, D-305, D-315): only when
    asked with the word ``measure``, only once. A result already in the repository, or a
    run of the workflow that already ended well, means it was measured: never again. A run
    that failed (a failed check of the shortfall, D-310) does not count."""
    if confirm.strip() != "measure":
        raise SessionError(f"write measure to confirm the single measurement, not {confirm!r}")
    if result_exists:
        raise SessionError("the business value was already measured: its result is in the repo")
    if successes != 0:
        raise SessionError(
            f"the business value was already measured: {successes} run(s) ended well"
        )


# ---------------------------------------------------------------- one-off tasks and the wait


def not_as_asked(outputs: dict[str, Any], environ: Mapping[str, str]) -> list[str]:
    """The variables of the session that Terraform did not receive as the workflow set them
    (E-106), as lines; empty when the system was built as asked.

    Terraform reports what it received in the output ``asked``; the workflow sets each as
    ``TF_VAR_<name>``. One it did not set must have reached Terraform empty or not at all.
    """
    wrong = []
    for name, got in sorted(outputs["asked"]["value"].items()):
        wanted = environ.get(f"TF_VAR_{name}")
        if wanted is not None and str(got) != wanted:
            wrong.append(f"{name}: asked {wanted!r}, Terraform got {got!r}")
    return wrong


def launch(ecs: Any, outputs: dict[str, Any], task: str) -> str:
    """Start a one-off task of the system without waiting for it; return its ARN."""
    network = outputs["network"]["value"]
    started = ecs.run_task(
        cluster=outputs["cluster"]["value"],
        taskDefinition=outputs["one_off_tasks"]["value"][task],
        launchType="FARGATE",
        count=1,
        networkConfiguration={
            "awsvpcConfiguration": {
                "subnets": network["subnets"],
                "securityGroups": network["security_groups"],
                "assignPublicIp": "DISABLED",
            }
        },
    )
    if started.get("failures") or not started.get("tasks"):
        raise SessionError(f"{task} did not start: {started.get('failures')}")
    return str(started["tasks"][0]["taskArn"])


def run_task(ecs: Any, outputs: dict[str, Any], task: str, timeout: float) -> None:
    """Run a one-off task of the system and wait for it to end well, within ``timeout``."""
    arn = launch(ecs, outputs, task)
    cluster = outputs["cluster"]["value"]
    try:
        ecs.get_waiter("tasks_stopped").wait(
            cluster=cluster,
            tasks=[arn],
            WaiterConfig={"Delay": 15, "MaxAttempts": max(1, int(timeout // 15))},
        )
    except WaiterError as error:
        # A task past its limit is stopped, not left running (and costing) on its own.
        ecs.stop_task(cluster=cluster, task=arn, reason=f"over its limit of {timeout:.0f} s")
        raise SessionError(f"{task} did not end within {timeout:.0f} s: stopped") from error
    stopped = ecs.describe_tasks(cluster=cluster, tasks=[arn])["tasks"][0]
    codes = [c.get("exitCode") for c in stopped.get("containers", [])]
    if codes != [0]:
        raise SessionError(f"{task} ended with {codes}: {stopped.get('stoppedReason')}")


def stop_tasks(ecs: Any, cluster: str = PREFIX, timeout: float = 300) -> list[str]:
    """Stop the one-off tasks still running in the cluster of the system, and wait for
    them; return the ones stopped.

    Run before every destroy (E-081): a one-off task belongs to no service, so Terraform
    does not know it, and ECS refuses to delete a cluster that still runs one. A job cut
    while a task restored, replayed or saved would leave its destroy failing.

    The tasks of the services are left alone: their service would start them again at
    once, pulling the image through the NAT, and deleting the service ends them anyway.
    """
    try:
        arns: list[str] = []
        for status in ("RUNNING", "PENDING"):
            for page in ecs.get_paginator("list_tasks").paginate(
                cluster=cluster, desiredStatus=status
            ):
                arns += page["taskArns"]
    except ecs.exceptions.ClusterNotFoundException:
        return []
    arns = sorted(set(arns))
    one_off: list[str] = []
    for start in range(0, len(arns), 100):
        found = ecs.describe_tasks(cluster=cluster, tasks=arns[start : start + 100])["tasks"]
        one_off += [t["taskArn"] for t in found if not t.get("group", "").startswith("service:")]
    for arn in one_off:
        ecs.stop_task(cluster=cluster, task=arn, reason="the session is being destroyed")
    for start in range(0, len(one_off), 100):
        ecs.get_waiter("tasks_stopped").wait(
            cluster=cluster,
            tasks=one_off[start : start + 100],
            WaiterConfig={"Delay": 10, "MaxAttempts": max(1, int(timeout // 10))},
        )
    return one_off


# ---------------------------------------------------------------- the bot of Telegram

#: Written once by hand by the owner (D-262), with no tag, so no destroy and no sweep takes
#: them; infra/system names the same two.
TELEGRAM: Final = ("/credit-risk-telegram/bot-token", "/credit-risk-telegram/chat-id")


def telegram_missing(ssm: Any) -> list[str]:
    """The parameters of the bot that are not there as SecureString. It asks for their
    descriptions, never for their values (T43.18)."""
    answer = ssm.describe_parameters(
        ParameterFilters=[{"Key": "Name", "Option": "Equals", "Values": list(TELEGRAM)}]
    )
    found = {p["Name"] for p in answer["Parameters"] if p["Type"] == "SecureString"}
    return [name for name in TELEGRAM if name not in found]


def _status(url: str, timeout: float = 10) -> int:
    request = urllib.request.Request(url, method="GET")  # noqa: S310 - our own https address
    try:
        with urllib.request.urlopen(request, timeout=timeout) as answer:  # noqa: S310
            return int(answer.status)
    except urllib.error.HTTPError as error:
        return int(error.code)
    except (urllib.error.URLError, TimeoutError):
        return 0


#: What a healthy system answers through CloudFront without a password: it asks for one.
EXPECTED: Final = {"api": ("/", 401), "mlflow": ("/", 401), "prefect": ("/", 401),
                   "grafana": ("/", 401)}  # fmt: skip


def _unhealthy(ecs: Any, cluster: str, names: list[str]) -> list[str]:
    """The services whose running tasks are not all healthy by their own health check.

    Through CloudFront, all of them answer 401 before any request reaches them, so only ECS
    knows whether they run well (E-103)."""
    found: list[str] = []
    for name in names:
        arns = ecs.list_tasks(cluster=cluster, serviceName=name, desiredStatus="RUNNING")
        tasks = ecs.describe_tasks(cluster=cluster, tasks=arns["taskArns"])["tasks"] if (
            arns["taskArns"]) else []  # fmt: skip
        if not tasks or any(t.get("healthStatus") != "HEALTHY" for t in tasks):
            found.append(name)
    return found


def wait(
    ecs: Any,
    outputs: dict[str, Any],
    timeout: float,
    status: Callable[[str], int] = _status,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
    steady: int = 3,
) -> None:
    """Wait until every service runs its one task, healthy by its own health check, and
    answers through CloudFront as ``EXPECTED`` says, ``steady`` checks in a row, 20 s
    apart; or fail at ``timeout`` (T43.3): a task restarting in a loop is never left to
    restart for ever, and one that is healthy for a moment between two restarts does not
    pass (E-103)."""
    deadline = clock() + timeout
    cluster, names = outputs["cluster"]["value"], outputs["services"]["value"]
    urls = outputs["urls"]["value"]
    missing: list[str] = []
    passed = 0
    while True:
        services = ecs.describe_services(cluster=cluster, services=names)["services"]
        missing = [
            s["serviceName"]
            for s in services
            if s["runningCount"] != s["desiredCount"] or len(s.get("deployments", [])) != 1
        ]
        if not missing:
            missing = _unhealthy(ecs, cluster, names)
        missing += [
            name
            for name, (path, code) in EXPECTED.items()
            if not missing and status(urls[name] + path) != code
        ]
        passed = 0 if missing else passed + 1
        if passed >= steady:
            return
        if clock() >= deadline:
            what = ", ".join(missing) or "not steady"
            raise SessionError(f"not healthy after {timeout:.0f} s: {what}")
        sleep(20)


# ---------------------------------------------------------------- watching the build of the photo

#: The watch gives up this long after the build itself would have (D-219): the build
#: says why first, in its own words.
WATCH_MARGIN_SECONDS: Final = 10 * 60
#: How long a photo may take, from the line that starts it to the next line.
PHOTO_LIMIT_SECONDS: Final = 30 * 60
#: How long a call to AWS that keeps failing is tried again before the watch fails: a
#: moment of trouble must not destroy a build that runs well, and a watch must never go
#: on blind (T46.18).
RETRY_SECONDS: Final = 5 * 60
#: How often the watch looks.
LOOK_SECONDS: Final = 60
#: What the lines of the build start with (credit_risk.simulator.build).
BUILD_LINE: Final = "build: "


def _retry(
    call: Callable[[], Any], clock: Callable[[], float], sleep: Callable[[float], None]
) -> Any:
    deadline = clock() + RETRY_SECONDS
    while True:
        try:
            return call()
        except (ClientError, BotoCoreError) as error:
            if clock() >= deadline:
                raise SessionError(f"AWS kept failing for {RETRY_SECONDS} s: {error}") from error
            sleep(15)


def _ms(moment: Any) -> int:
    return int(moment.timestamp() * 1000) if isinstance(moment, datetime) else int(moment)


def progress(logs: Any, since_ms: int, group: str = f"/{PREFIX}/build") -> list[tuple[int, str]]:
    """The lines the build wrote from ``since_ms`` on, oldest first, across pages."""
    found: list[tuple[int, str]] = []
    for page in logs.get_paginator("filter_log_events").paginate(
        logGroupName=group, filterPattern=f'"{BUILD_LINE}"', startTime=since_ms
    ):
        found += [(int(e["timestamp"]), str(e.get("message", ""))) for e in page["events"]]
    return sorted(found)


def quiet_limit(line: str) -> float:
    """How long the build may write nothing after ``line``: a photo while one is being
    saved, else a month (D-219), and the margin of the watch on top."""
    from credit_risk.simulator.build import MONTH_LIMIT_SECONDS, SAVING

    saving = SAVING.split("{", 1)[0]
    return (PHOTO_LIMIT_SECONDS if saving in line else MONTH_LIMIT_SECONDS) + WATCH_MARGIN_SECONDS


def watch(
    ecs: Any,
    logs: Any,
    arn: str,
    minutes: float,
    cluster: str = PREFIX,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
    now: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> str:
    """Watch the task that builds the photo for at most ``minutes`` (T46.18): ``done`` once
    it ended well, ``running`` when the time is up and it still moves, so the next job of
    the workflow watches on. ``SessionError`` when it ended badly, ECS does not know it,
    it wrote nothing for longer than ``quiet_limit`` allows, or AWS kept failing: then
    the workflow destroys everything. Every new line of the build is copied to stderr, so
    the log of the job shows which month the build lives (E-115)."""
    end = clock() + minutes * 60
    last_ms: int | None = None
    last_line = ""
    while True:
        found = _retry(partial(ecs.describe_tasks, cluster=cluster, tasks=[arn]), clock, sleep)
        if not found.get("tasks"):
            raise SessionError(f"ECS does not know the task that builds: {arn}")
        task = found["tasks"][0]
        if task.get("lastStatus") == "STOPPED":
            codes = [c.get("exitCode") for c in task.get("containers", [])]
            if codes == [0]:
                return "done"
            raise SessionError(f"the build ended with {codes}: {task.get('stoppedReason')}")
        since = last_ms if last_ms is not None else _ms(task.get("startedAt") or task["createdAt"])
        for moment, line in _retry(partial(progress, logs, since), clock, sleep):
            if moment >= since:
                if last_ms is None or moment > last_ms:
                    # Each new line reaches the log of the job (E-115); stdout holds the state.
                    print(line.rstrip(), file=sys.stderr, flush=True)
                last_ms, last_line = moment, line
        quiet = (_ms(now()) - (last_ms if last_ms is not None else since)) / 1000
        if quiet > quiet_limit(last_line):
            raise SessionError(
                f"the build wrote nothing for {quiet / 60:.0f} min; its last line: "
                f"{last_line.strip() or 'none'}"
            )
        if clock() >= end:
            return "running"
        sleep(LOOK_SECONDS)


# ---------------------------------------------------------------- what a failure leaves to read


def _when(moment: Any) -> str:
    return moment.strftime("%H:%M:%S") if isinstance(moment, datetime) else str(moment)


def diagnose(
    ecs: Any, logs: Any, outputs: dict[str, Any], events: int = 8, lines: int = 40
) -> list[str]:
    """What ECS and the logs say about the services of a session that failed, as lines to
    print before the destroy deletes them all (E-101).

    For each service: how many of its tasks run, its deployments and its last ``events``;
    for each task that stopped: why, and the exit code of its container; and the last
    ``lines`` of the logs of the two newest tasks of each service that is not healthy or
    had a task stop, of each one-off task that stopped, and always of the clock and the
    worker, where the flows run: a replay that fails says why only there (E-103). Nothing
    here may stop the destroy: a call that fails is written down and the rest goes on.
    """
    cluster, names = outputs["cluster"]["value"], outputs["services"]["value"]
    report: list[str] = []
    troubled: set[str] = {"clock", "worker"} & set(names)
    if "build" in outputs.get("one_off_tasks", {}).get("value", {}):
        troubled.add("build")  # it may be the one in trouble while it still runs (T46.18)
    try:
        for service in ecs.describe_services(cluster=cluster, services=names)["services"]:
            name = service["serviceName"]
            deployments = service.get("deployments", [])
            states = ", ".join(str(d.get("rolloutState", "?")) for d in deployments)
            report.append(
                f"service {name}: {service['runningCount']} of {service['desiredCount']} "
                f"running, {len(deployments)} deployment(s) ({states})"
            )
            if service["runningCount"] != service["desiredCount"] or len(deployments) != 1:
                troubled.add(name)
            report += [
                f"  {_when(e.get('createdAt'))} {e.get('message', '')}"
                for e in service.get("events", [])[:events]
            ]
    except Exception as error:  # noqa: BLE001 - a diagnosis never stops the destroy
        report.append(f"could not read the services: {error}")
    try:
        arns: list[str] = []
        for page in ecs.get_paginator("list_tasks").paginate(
            cluster=cluster, desiredStatus="STOPPED"
        ):
            arns += page["taskArns"]
        report.append(f"stopped tasks: {len(arns)}")
        for start in range(0, len(arns), 100):
            found = ecs.describe_tasks(cluster=cluster, tasks=arns[start : start + 100])
            for task in sorted(found["tasks"], key=lambda t: str(t.get("stoppedAt", ""))):
                group = task.get("group", "")
                if group.startswith("service:"):
                    troubled.add(group.removeprefix("service:"))
                elif group.startswith(f"family:{PREFIX}-"):
                    troubled.add(group.removeprefix(f"family:{PREFIX}-"))
                containers = "; ".join(
                    f"{c.get('name')} exit {c.get('exitCode')} {c.get('reason', '')}".rstrip()
                    for c in task.get("containers", [])
                )
                report.append(
                    f"  {_when(task.get('stoppedAt'))} {group} {task.get('stopCode', '')}: "
                    f"{task.get('stoppedReason', '')} [{containers}]"
                )
    except Exception as error:  # noqa: BLE001 - a diagnosis never stops the destroy
        report.append(f"could not read the stopped tasks: {error}")
    for name in sorted(troubled):
        group = f"/{PREFIX}/{name}"
        try:
            streams = logs.describe_log_streams(
                logGroupName=group, orderBy="LastEventTime", descending=True, limit=2
            )["logStreams"]
            for stream in streams:
                report.append(f"last lines of {group} {stream['logStreamName']}:")
                found = logs.get_log_events(
                    logGroupName=group,
                    logStreamName=stream["logStreamName"],
                    limit=lines,
                    startFromHead=False,
                )
                report += [f"  {e.get('message', '').rstrip()}" for e in found["events"]]
        except Exception as error:  # noqa: BLE001 - a diagnosis never stops the destroy
            report.append(f"could not read the logs of {name}: {error}")
    return report


FINISHED: Final = "Finished in state"


def timings(logs: Any, service: str = "clock") -> list[str]:
    """When each task and flow of ``service`` finished, oldest first, with the time since
    the line before, read from its logs while they still exist (E-105); for the task that
    builds the photo, when each of its months and photos ended (D-214).

    A laptop says little about how long a month takes on Fargate; these lines are what
    the limits of the replay are checked against. Nothing here may stop the run: a call
    that fails is written down instead.
    """
    report: list[str] = []
    before: datetime | None = None
    try:
        events: list[dict[str, Any]] = []
        wanted = BUILD_LINE if service == "build" else FINISHED
        for page in logs.get_paginator("filter_log_events").paginate(
            logGroupName=f"/{PREFIX}/{service}", filterPattern=f'"{wanted}"'
        ):
            events += page["events"]
        for event in sorted(events, key=lambda e: int(e["timestamp"])):
            moment = datetime.fromtimestamp(int(event["timestamp"]) / 1000, UTC)
            gap = "" if before is None else f" (+{int((moment - before).total_seconds())} s)"
            report.append(f"{_when(moment)}{gap} {event.get('message', '').strip()}")
            before = moment
    except Exception as error:  # noqa: BLE001 - a report never stops the run
        report.append(f"could not read the logs of {service}: {error}")
    return report


# ---------------------------------------------------------------- what is left after a destroy


def _tagged(tags: Iterable[dict[str, str]] | None) -> bool:
    found = {t.get("Key", t.get("key")): t.get("Value", t.get("value")) for t in tags or []}
    return all(found.get(key) == value for key, value in TAGS.items())


def _named(name: str) -> bool:
    return name.startswith(PREFIX) or name.startswith(f"/{PREFIX}")


#: How each service of the system is asked whether a resource still exists, by the kind in its
#: ARN: the call, its argument, and what to read from the answer. The search by tags lags
#: behind deletes (E-098), so what it finds is asked again here.
_EC2: Final = {
    "security-group": ("describe_security_groups", "GroupIds", "SecurityGroups"),
    "security-group-rule": (
        "describe_security_group_rules",
        "SecurityGroupRuleIds",
        "SecurityGroupRules",
    ),
    "vpc": ("describe_vpcs", "VpcIds", "Vpcs"),
    "subnet": ("describe_subnets", "SubnetIds", "Subnets"),
    "internet-gateway": ("describe_internet_gateways", "InternetGatewayIds", "InternetGateways"),
    "route-table": ("describe_route_tables", "RouteTableIds", "RouteTables"),
    "vpc-endpoint": ("describe_vpc_endpoints", "VpcEndpointIds", "VpcEndpoints"),
    "natgateway": ("describe_nat_gateways", "NatGatewayIds", "NatGateways"),
    "elastic-ip": ("describe_addresses", "AllocationIds", "Addresses"),
}
#: States in which a resource is gone, or costs nothing and is being removed by AWS itself.
_GONE_STATES: Final = {"deleted", "deleting", "INACTIVE", "DELETE_IN_PROGRESS"}
#: States of an ECS task that has ended or is ending: no longer billed (E-102).
_STOPPED: Final = {"DEACTIVATING", "STOPPING", "DEPROVISIONING", "STOPPED", "DELETED"}


def _exists(session: Any, arn: str) -> bool:
    """Whether the resource of an ARN found by the search by tags still exists, asked to its
    own service (E-098). Anything it cannot tell, a kind it does not know or an answer that
    is not "not found", counts as still there: a resource is dropped only when its service
    says it is gone."""
    parts = arn.split(":", 5)
    if len(parts) < 6:
        return True
    service, resource = parts[2], parts[5]
    kind, _, name = resource.partition("/")
    try:
        if service == "ec2" and kind in _EC2:
            call, argument, key = _EC2[kind]
            client = session.client("ec2", region_name=REGIONS[0])
            found = getattr(client, call)(**{argument: [name]})[key]
            return any(r.get("State", r.get("state")) not in _GONE_STATES for r in found)
        if service == "ecs" and kind == "cluster":
            ecs = session.client("ecs", region_name=REGIONS[0])
            found = ecs.describe_clusters(clusters=[arn])["clusters"]
            return any(c.get("status") not in _GONE_STATES for c in found)
        if service == "ecs" and kind == "service":
            ecs = session.client("ecs", region_name=REGIONS[0])
            cluster = name.split("/")[0]
            found = ecs.describe_services(cluster=cluster, services=[arn])["services"]
            return any(s.get("status") not in _GONE_STATES for s in found)
        if service == "ecs" and kind == "task":
            # A stopped task keeps its tags for a while, and costs nothing (E-102).
            ecs = session.client("ecs", region_name=REGIONS[0])
            found = ecs.describe_tasks(cluster=name.split("/")[0], tasks=[arn])["tasks"]
            return any(t.get("lastStatus") not in _STOPPED for t in found)
        if service == "ecs" and kind == "task-definition":
            ecs = session.client("ecs", region_name=REGIONS[0])
            definition = ecs.describe_task_definition(taskDefinition=arn)["taskDefinition"]
            return definition.get("status") not in _GONE_STATES
        if service == "elasticloadbalancing":
            elbv2 = session.client("elbv2", region_name=REGIONS[0])
            if kind == "loadbalancer":
                return bool(elbv2.describe_load_balancers(LoadBalancerArns=[arn])["LoadBalancers"])
            if kind == "targetgroup":
                return bool(elbv2.describe_target_groups(TargetGroupArns=[arn])["TargetGroups"])
            if kind == "listener":
                return bool(elbv2.describe_listeners(ListenerArns=[arn])["Listeners"])
        if service == "lambda" and resource.startswith("function:"):
            session.client("lambda", region_name=REGIONS[0]).get_function(FunctionName=arn)
            return True
        if service == "ssm" and kind == "parameter":
            ssm = session.client("ssm", region_name=REGIONS[0])
            ssm.get_parameter(Name=f"/{name}")
            return True
    except ClientError as error:
        return "NotFound" not in error.response.get("Error", {}).get("Code", "")
    return True


def sweep(session: Any) -> list[str]:
    """Everything of the system still in AWS: by its tags, and by the kinds of resource that
    cost, whatever their tags say (T43.4). Empty when the destroy left nothing.

    The search by tags still lists for a while what was just deleted (E-098), so each thing
    it finds is asked again to its own service and dropped only if that service says it is
    gone.

    The tags are searched in the region of the system only. In us-east-1 the system has
    only its CloudFront distribution, asked to CloudFront itself: the search by tags is not
    allowed there, by the apply role nor by the rules of the account (E-088)."""
    left: list[str] = []
    tagging = session.client("resourcegroupstaggingapi", region_name=REGIONS[0])
    for page in tagging.get_paginator("get_resources").paginate(
        TagFilters=[{"Key": k, "Values": [v]} for k, v in TAGS.items()]
    ):
        left += [
            f"tagged: {r['ResourceARN']}"
            for r in page["ResourceTagMappingList"]
            if _exists(session, r["ResourceARN"])
        ]

    ec2 = session.client("ec2", region_name=REGIONS[0])
    nats = ec2.describe_nat_gateways(Filter=[{"Name": "state", "Values": ["pending", "available"]}])
    left += [
        f"NAT gateway: {n['NatGatewayId']}" for n in nats["NatGateways"] if _tagged(n.get("Tags"))
    ]
    left += [
        f"elastic address: {a['AllocationId']}"
        for a in ec2.describe_addresses()["Addresses"]
        if _tagged(a.get("Tags"))
    ]
    rds = session.client("rds", region_name=REGIONS[0])
    left += [
        f"database: {db['DBInstanceIdentifier']}"
        for db in rds.describe_db_instances()["DBInstances"]
        if _named(db["DBInstanceIdentifier"])
    ]
    left += [
        f"kept backup: {b['DBInstanceIdentifier']}"
        for b in rds.describe_db_instance_automated_backups()["DBInstanceAutomatedBackups"]
        if _named(b["DBInstanceIdentifier"])
    ]
    elbv2 = session.client("elbv2", region_name=REGIONS[0])
    left += [
        f"load balancer: {lb['LoadBalancerName']}"
        for lb in elbv2.describe_load_balancers()["LoadBalancers"]
        if _named(lb["LoadBalancerName"])
    ]
    ecs = session.client("ecs", region_name=REGIONS[0])
    for cluster in ecs.describe_clusters(clusters=ecs.list_clusters()["clusterArns"])["clusters"]:
        if _named(cluster["clusterName"]) and cluster.get("status") != "INACTIVE":
            left.append(f"ECS cluster: {cluster['clusterName']}")
    logs = session.client("logs", region_name=REGIONS[0])
    for prefix in (f"/{PREFIX}/", f"/aws/lambda/{PREFIX}", f"/aws/ecs/{PREFIX}"):
        found = logs.describe_log_groups(logGroupNamePrefix=prefix)["logGroups"]
        left += [f"log group: {g['logGroupName']}" for g in found]
    secrets = session.client("secretsmanager", region_name=REGIONS[0])
    left += [
        f"secret: {s['Name']}"
        for s in secrets.list_secrets()["SecretList"]
        if _tagged(s.get("Tags")) or _named(s["Name"])
    ]
    discovery = session.client("servicediscovery", region_name=REGIONS[0])
    left += [
        f"private names: {n['Name']}"
        for n in discovery.list_namespaces()["Namespaces"]
        if n["Name"].startswith(PREFIX)
    ]
    cloudfront = session.client("cloudfront", region_name=REGIONS[1])
    distributions = cloudfront.list_distributions()["DistributionList"].get("Items", [])
    left += [
        f"CloudFront: {d['Id']}" for d in distributions if d.get("Comment", "").startswith(PREFIX)
    ]
    return sorted(set(left))


# ---------------------------------------------------------------- command line


def _session() -> Any:  # pragma: no cover - credentials of the run
    import boto3

    return boto3.session.Session(region_name=REGIONS[0])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    length = commands.add_parser("hours")
    length.add_argument("text")
    length.add_argument("--kind", choices=sorted(LONGEST), default="demo")
    mark = commands.add_parser("marker")
    mark.add_argument("--session", required=True)
    mark.add_argument("--hours", required=True)
    mark.add_argument("--kind", choices=sorted(LONGEST), default="demo")
    commands.add_parser("expired").add_argument("marker", type=Path)
    task = commands.add_parser("run-task")
    task.add_argument("--outputs", type=Path, required=True)
    task.add_argument("--task", required=True)
    task.add_argument("--timeout", type=float, default=900)
    start = commands.add_parser("launch")
    start.add_argument("--outputs", type=Path, required=True)
    start.add_argument("--task", required=True)
    looking = commands.add_parser("watch")
    looking.add_argument("--task", required=True, help="the ARN of the task that builds")
    looking.add_argument("--minutes", type=float, required=True)
    waiting = commands.add_parser("wait")
    waiting.add_argument("--outputs", type=Path, required=True)
    waiting.add_argument("--timeout", type=float, default=1800)
    commands.add_parser("diagnose").add_argument("--outputs", type=Path, required=True)
    commands.add_parser("asked").add_argument("--outputs", type=Path, required=True)
    commands.add_parser("timings").add_argument("--service", default="clock")
    commands.add_parser("sweep")
    commands.add_parser("stop-tasks")
    commands.add_parser("quota").add_argument("--kind", choices=sorted(NEEDED_VCPU),
                                              required=True)  # fmt: skip
    commands.add_parser("telegram").add_argument("--kind", choices=sorted(LONGEST), required=True)
    build = commands.add_parser("may-build")
    build.add_argument("--confirm", required=True)
    build.add_argument("--force", choices=["true", "false"], required=True)
    build.add_argument("--pointer", type=Path, required=True, help="empty: no photo yet")
    build.add_argument("--commit", required=True)
    build.add_argument("--attempt", type=int, default=1)
    measure = commands.add_parser("may-measure")
    measure.add_argument("--confirm", required=True)
    measure.add_argument("--result", type=Path, required=True)
    measure.add_argument("--successes", type=int, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "hours":
            print(hours(args.text, args.kind))
        elif args.command == "marker":
            asked = hours(args.hours, args.kind)
            print(json.dumps(marker(args.session, asked, datetime.now(UTC), args.kind)))
        elif args.command == "expired":
            text = args.marker.read_text() if args.marker.is_file() else None
            ended = expired(text, datetime.now(UTC))
            print("expired" if ended else "still on")
            return 0 if ended else STILL_ON
        elif args.command == "may-build":
            text = args.pointer.read_text().strip() if args.pointer.is_file() else ""
            may_build(args.confirm, args.force == "true", text or None, args.commit, args.attempt)
            print("a build may start")
        elif args.command == "may-measure":
            may_measure(args.confirm, args.result.exists(), args.successes)
            print("the measurement may run")
        elif args.command == "quota":  # pragma: no cover - AWS (T47)
            quota = fargate_quota(_session().client("service-quotas"))
            enough_fargate(quota, args.kind)
            print(f"{quota:g} vCPU of Fargate: enough for a {args.kind}")
        elif args.command == "telegram":
            # A build lives old months: their alerts are never sent. A demo without the bot
            # goes on without it: its task could not start with a parameter that is missing.
            missing = [] if args.kind == "build" else telegram_missing(_session().client("ssm"))
            for name in missing:
                print(f"no Telegram in this session: {name} is missing", file=sys.stderr)
            print("true" if args.kind != "build" and not missing else "false")
        elif args.command == "run-task":  # pragma: no cover - AWS (T44)
            outputs = json.loads(args.outputs.read_text())
            run_task(_session().client("ecs"), outputs, args.task, args.timeout)
        elif args.command == "launch":  # pragma: no cover - AWS (T47.1)
            outputs = json.loads(args.outputs.read_text())
            print(launch(_session().client("ecs"), outputs, args.task))
        elif args.command == "watch":  # pragma: no cover - AWS (T47.1)
            session = _session()
            print(watch(session.client("ecs"), session.client("logs"), args.task, args.minutes))
        elif args.command == "wait":  # pragma: no cover - AWS (T44)
            outputs = json.loads(args.outputs.read_text())
            wait(_session().client("ecs"), outputs, args.timeout)
        elif args.command == "diagnose":  # pragma: no cover - AWS (T44)
            outputs = json.loads(args.outputs.read_text())
            session = _session()
            for line in diagnose(session.client("ecs"), session.client("logs"), outputs):
                print(line)
        elif args.command == "asked":
            wrong = not_as_asked(json.loads(args.outputs.read_text()), os.environ)
            for line in wrong:
                print(f"not as asked: {line}", file=sys.stderr)
            return 1 if wrong else 0
        elif args.command == "timings":  # pragma: no cover - AWS (T44)
            for line in timings(_session().client("logs"), args.service):
                print(line)
        elif args.command == "stop-tasks":  # pragma: no cover - AWS (T44)
            for arn in stop_tasks(_session().client("ecs")):
                print(f"stopped: {arn}")
        else:  # pragma: no cover - AWS (T44)
            left = sweep(_session())
            for item in left:
                print(f"left: {item}")
            return 1 if left else 0
    except SessionError as error:
        print(f"aws: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
