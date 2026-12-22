"""T39.2 (its part outside Terraform): no access key exists anywhere in the infrastructure
(D-181), approved by Juan on 2026-12-01.

The rest of T39.2 is ``infra/bootstrap/tests/bootstrap.tftest.hcl``, run by ``make
infra-check`` (job ``infra``).
"""

import re
from pathlib import Path
from typing import Final

import yaml
from ci import aws

INFRA: Final = Path(__file__).parents[2] / "infra"
#: What would create or hold a long-lived credential of AWS.
KEYS: Final = re.compile(
    r'resource\s+"aws_iam_(access_key|user|user_login_profile)"|access_key\s*=|secret_key\s*='
)


# T39.2
def test_no_access_key_or_user_exists_in_the_infrastructure() -> None:
    files = sorted(INFRA.rglob("*.tf"))
    assert files, "the Terraform of infra/ is missing"
    for path in files:
        assert not KEYS.search(path.read_text()), path.relative_to(INFRA)


# ---------------------------------------------------------------- step 7.2, PR 2a (D-186 to D-197)

SYSTEM: Final = INFRA / "system"
#: Every type of resource the system may create (T42.8). A new type, or a second copy of
#: one that costs by the hour, changes what a session costs: it breaks this test and
#: has to be reviewed.
ALLOWED: Final = frozenset({
    # Network (D-187): free but the NAT gateway and its address.
    "aws_vpc", "aws_internet_gateway", "aws_subnet", "aws_eip", "aws_nat_gateway",
    "aws_route_table", "aws_route_table_association", "aws_vpc_endpoint",
    "aws_default_security_group", "aws_security_group",
    "aws_vpc_security_group_ingress_rule", "aws_vpc_security_group_egress_rule",
    # Database (D-186, D-190).
    "aws_db_subnet_group", "aws_db_instance",
    # Secrets (D-190): Parameter Store standard is free.
    "random_password", "aws_ssm_parameter",
    # Services (D-192, D-196).
    "aws_ecs_cluster", "aws_ecs_task_definition", "aws_ecs_service", "aws_cloudwatch_log_group",
    "aws_service_discovery_private_dns_namespace", "aws_service_discovery_service",
    # Access (D-188).
    "aws_lb", "aws_lb_target_group", "aws_lb_listener", "aws_lb_listener_rule",
    "aws_cloudfront_vpc_origin", "aws_cloudfront_function", "aws_cloudfront_distribution",
    # Roles (D-181) and the kill switch (D-197).
    "aws_iam_role", "aws_iam_role_policy", "aws_lambda_function", "aws_lambda_permission",
    "aws_scheduler_schedule", "aws_cloudwatch_metric_alarm",
})  # fmt: skip
#: What costs by the hour or by the month whatever it does: exactly one of each.
ONE_ONLY: Final = frozenset({
    "aws_nat_gateway", "aws_eip", "aws_lb", "aws_db_instance", "aws_vpc_endpoint",
    "aws_cloudwatch_metric_alarm", "aws_lambda_function", "aws_scheduler_schedule",
})  # fmt: skip
RESOURCE: Final = re.compile(r'^resource "(\w+)" "(\w+)" \{\n(.*?)^\}', re.M | re.S)


def _resources(stack: Path) -> list[tuple[str, str, str]]:
    """(type, name, body) of every resource of a stack, from its .tf files."""
    return [
        (match[1], match[2], match[3])
        for path in sorted(stack.glob("*.tf"))
        for match in RESOURCE.finditer(path.read_text())
    ]


# T42.7
def test_the_system_never_manages_a_bucket_and_the_data_bucket_cannot_be_destroyed() -> None:
    system = _resources(SYSTEM)
    assert system, "the Terraform of infra/system is missing"
    assert not [name for kind, name, _ in system if kind.startswith("aws_s3_bucket")]
    assert 'data "aws_s3_bucket" "data"' in (SYSTEM / "main.tf").read_text()
    (bucket,) = [body for kind, name, body in _resources(INFRA / "data") if kind == "aws_s3_bucket"]
    assert re.search(r"lifecycle \{\s*prevent_destroy = true\s*\}", bucket)
    assert re.search(r"force_destroy\s*=\s*false", bucket)


# T46.17: an expired checkpoint frees its storage. A bucket with versioning would keep
# each expired file as an old version, paid for until another rule removed it.
def test_the_data_bucket_keeps_no_old_versions_so_what_expires_is_gone() -> None:
    # The stacks that hold or reach the data bucket; the state bucket of the base keeps
    # its versions on purpose, to undo a bad apply.
    stacks = [INFRA / "data", SYSTEM]
    kinds = {kind for stack in stacks for kind, _, _ in _resources(stack)}
    assert "aws_s3_bucket_lifecycle_configuration" in kinds, "the stacks are read"
    assert "aws_s3_bucket_versioning" not in kinds
    text = "\n".join(p.read_text() for stack in stacks for p in stack.glob("*.tf"))
    assert not re.search(r"\bversioning\w*\s*\{", text)
    assert "noncurrent_version" not in text


# T42.8
def test_the_system_creates_only_the_allowed_kinds_of_resource_and_one_of_each_costly_one() -> None:
    resources = _resources(SYSTEM)
    kinds = {kind for kind, _, _ in resources}
    assert kinds <= ALLOWED, f"not in the list of what may cost: {sorted(kinds - ALLOWED)}"
    for kind in ONE_ONLY:
        found = [(name, body) for k, name, body in resources if k == kind]
        assert len(found) == 1, kind
        # count or for_each of the resource itself (a dynamic block inside is indented more).
        assert not re.search(r"^  (count|for_each)\s*=", found[0][1], re.M), kind
    # No autoscaling, no interface endpoint (0.011 USD an hour each), no Spot.
    text = "\n".join(path.read_text() for path in SYSTEM.glob("*.tf"))
    assert "appautoscaling" not in text
    assert '"Interface"' not in text
    assert "FARGATE_SPOT" not in text


# T42.9
def test_every_resource_of_the_system_carries_the_tags_of_its_session() -> None:
    main = (SYSTEM / "main.tf").read_text()
    tags = re.search(r"default_tags \{\s*tags = \{(.*?)\}", main, re.S)
    assert tags, "the provider of the system sets no default tags"
    found = dict(re.findall(r"(\w+)\s*=\s*(\S+)", tags.group(1)))
    assert found == {
        "Project": '"credit-risk-mlops"', "Stack": '"system"', "ManagedBy": '"terraform"',
        "Session": "var.session",
    }  # fmt: skip
    # A provider of its own (a second region, say) would not carry them.
    assert len(re.findall(r'^provider "aws"', main, re.M)) == 1


ACTIONS: Final = re.compile(r'Action\s*=\s*(\[[^\]]*\]|"[^"]*")')


def _actions(text: str) -> set[str]:
    """The actions named by the policies written in ``text`` (jsonencode in HCL)."""
    return {
        action for match in ACTIONS.finditer(text) for action in re.findall(r'"([^"]+)"', match[1])
    } - {"sts:AssumeRole"}  # trust policies: who may take the role, not what it may do


# T45.1 (with T42.5): a permission the boundary lacks fails only in AWS, silently.
def test_the_boundary_of_the_base_allows_every_action_the_roles_of_the_system_use() -> None:
    github = (INFRA / "bootstrap" / "github.tf").read_text()
    boundary = github.split('resource "aws_iam_policy" "workload_boundary"')[1].split("\n}\n")[0]
    allowed = _actions(boundary)
    for name in ("iam.tf", "killswitch.tf"):
        used = _actions((SYSTEM / name).read_text())
        assert used, name
        assert used <= allowed, f"{name}: not in the boundary: {sorted(used - allowed)}"


# T45.4 (E-095): by its name the provider lists every policy (iam:ListPolicies), which the
# apply role may not do; by its ARN it only gets it (iam:GetPolicy). Fails only in AWS.
def test_the_system_reads_the_boundary_of_the_base_by_its_arn_never_by_name() -> None:
    github = (INFRA / "bootstrap" / "github.tf").read_text()
    boundary = github.split('resource "aws_iam_policy" "workload_boundary"')[1].split("\n}\n")[0]
    name = re.search(r'^\s*name\s*=\s*"(.+)"', boundary, re.M)
    path = re.search(r'^\s*path\s*=\s*"(.+)"', boundary, re.M)
    assert name
    assert path
    found = 0
    for stack in ("system", "data"):
        for tf in sorted((INFRA / stack).glob("*.tf")):
            for block in tf.read_text().split('data "aws_iam_policy" ')[1:]:
                body = block.split("\n}\n")[0]
                found += 1
                assert not re.search(r"^\s*(name|path_prefix)\s*=", body, re.M), tf.name
                arn = re.search(r'^\s*arn\s*=\s*"(.+)"', body, re.M)
                assert arn, tf.name
                # The ARN is the one the base gives the boundary: its path, then its name.
                assert arn.group(1).endswith(f":policy{path.group(1)}{name.group(1)}"), arn.group(1)
    assert found, "the system reads the boundary of the base"


# T42.11 (E-103): compose runs every service in the memory of its task in AWS.
def test_compose_runs_every_service_in_the_memory_of_its_task_in_aws() -> None:
    text = (SYSTEM / "services.tf").read_text()
    block = text[text.index("  services = {\n") : text.index("\n  golden = ")]
    # The memory of each service in a demo; the clock has more only while a photo is built.
    aws = {
        name: int(memory)
        for name, memory in re.findall(
            r"^    (\w+) = \{\n.*?^      memory\s+= (?:local\.building \? \d+ : )?(\d+)$",
            block,
            re.M | re.S,
        )
    }
    assert set(aws) == {"api", "mlflow", "prefect", "worker", "clock", "grafana"}
    compose = yaml.safe_load((INFRA.parent / "docker-compose.yml").read_text())["services"]
    units = {"m": 1, "g": 1024}
    local = {
        name: int(service["mem_limit"][:-1]) * units[service["mem_limit"][-1]]
        for name, service in compose.items()
        if name in aws
    }
    assert local == aws


#: What a health check may reach: its own container, by localhost, a socket or a file.
OWN = re.compile(r"https?://(localhost|127\.0\.0\.1)[:/]")


def _health_checks() -> dict[str, str]:
    """Every health check of every service, in docker compose and in ECS, as text."""
    root = Path(__file__).parents[2]
    compose = yaml.safe_load((root / "docker-compose.yml").read_text())
    found = {
        f"compose:{name}": " ".join(service["healthcheck"]["test"])
        for name, service in compose["services"].items()
        if "healthcheck" in service
    }
    services = (root / "infra" / "system" / "services.tf").read_text()
    for number, line in enumerate(services.splitlines(), 1):
        if re.match(r"\s*health\s*=\s*\[", line):
            found[f"services.tf:{number}"] = line
    return found


def _reaches_another_service(check: str) -> bool:
    if "environ" in check or "PREFECT_API_URL" in check or ".local" in check:
        return True
    urls = re.findall(r"https?://[^\s'\"]+", check)
    return any(not OWN.match(url) for url in urls)


# T42.12
def test_no_health_check_asks_another_service() -> None:
    checks = _health_checks()
    # Postgres, MLflow, Prefect, worker, clock, API and Grafana in compose; six in ECS.
    assert sum(k.startswith("compose:") for k in checks) >= 7
    assert sum(k.startswith("services.tf:") for k in checks) == 6
    assert [k for k, check in checks.items() if _reaches_another_service(check)] == []
    # The rule catches the check that killed a working clock (E-119).
    assert _reaches_another_service(
        "import os, urllib.request; urllib.request.urlopen(os.environ['PREFECT_API_URL'] + '/x')"
    )
    assert _reaches_another_service("wget -q -O /dev/null http://prefect:4200/api/health")
    assert not _reaches_another_service("wget -q -O /dev/null http://localhost:3000/api/health")


# ---------------------------------------------------------------- F7c, the audit (D-224)

#: The six services that run in compose and in ECS.
SERVICES: Final = ("api", "mlflow", "prefect", "worker", "clock", "grafana")
#: Every difference allowed between the variables a service gets in compose and in ECS,
#: and why (T42.13). Anything else is a variable set on one side and forgotten on the other
#: (E-056, E-106): compose is tested end to end (T38.3), ECS only in AWS.
ONLY_IN_ECS: Final = {
    # The files of the session are in S3 in AWS; locally the default folder `data` (D-194).
    "worker": {"DATA_LOCATION"},
    # The same, and the prepared copy of the source in S3, kept between sessions (D-189).
    "clock": {"DATA_LOCATION", "SIM_CACHE"},
    # Where the artefacts of the models go in S3; locally a volume (D-194). The browser
    # comes through CloudFront, an origin MLflow must allow; locally localhost (D-238).
    "mlflow": {"MLFLOW_ARTIFACTS_DESTINATION", "MLFLOW_SERVER_CORS_ALLOWED_ORIGINS"},
    # The browser calls the API of Prefect and Grafana through CloudFront (D-188).
    "prefect": {"PREFECT_UI_API_URL"},
    "grafana": {"GF_SERVER_ROOT_URL"},
}
ONLY_IN_COMPOSE: Final = {
    # Its default in the code is the same 60 s (D-111); compose lets a test shorten it.
    "api": {"API_RELOAD_SECONDS"},
    # The webhook is the tests' receiver (T32.4).
    "grafana": {"GRAFANA_WEBHOOK_URL"},
}
#: A variable of a task's environment or secrets: `NAME = ...` in services.tf.
VARIABLE: Final = re.compile(r"^\s+([A-Z][A-Z0-9_]+)\s+=", re.M)


def _locals_of_services() -> dict[str, set[str]]:
    """The names of the variables of every map of `locals` that a task merges in."""
    text = (SYSTEM / "services.tf").read_text()
    found = {
        name: set(VARIABLE.findall(body))
        for name, body in re.findall(r"^  (\w+)\s+= \{\n(.*?)^  \}", text, re.M | re.S)
    }
    # A map written on one line, such as the password of the database.
    for name, body in re.findall(r"^  (\w+)\s+= \{ (.*) \}$", text, re.M):
        found[name] = set(re.findall(r"\b([A-Z][A-Z0-9_]+)\s+=", body))
    return found


def ecs_variables() -> dict[str, set[str]]:
    """The names of the variables and secrets of each service in ECS."""
    text = (SYSTEM / "services.tf").read_text()
    block = text[text.index("  services = {\n") : text.index("\n  golden = ")]
    shared = _locals_of_services()
    found = {}
    for name in SERVICES:
        body = re.search(rf"^    {name} = \{{\n(.*?)^    \}}", block, re.M | re.S)
        assert body, f"no task {name} in services.tf"
        names = set(VARIABLE.findall(body.group(1)))
        for local in re.findall(r"local\.(\w+)", body.group(1)):
            names |= shared.get(local, set())
        found[name] = names
    return found


def compose_variables() -> dict[str, set[str]]:
    services = yaml.safe_load((INFRA.parent / "docker-compose.yml").read_text())["services"]
    return {name: set(services[name].get("environment", {})) for name in SERVICES}


# T42.13
def test_compose_and_ecs_give_each_service_the_same_variables() -> None:
    ecs, compose = ecs_variables(), compose_variables()
    # The parser sees the variables, or the comparison would pass on nothing.
    assert {"POSTGRES_PASSWORD", "MLFLOW_TRACKING_URI", "API_KEYS_ADMIN"} <= ecs["api"]
    assert {"PREFECT_API_URL", "API_URL", "API_ADMIN_KEY", "API_PREDICT_KEY"} <= ecs["clock"]
    for name in SERVICES:
        assert ecs[name] - compose[name] == ONLY_IN_ECS.get(name, set()), name
        assert compose[name] - ecs[name] == ONLY_IN_COMPOSE.get(name, set()), name


# T42.17 (its part outside Terraform; who gets the bot is in system.tftest.hcl)
def test_terraform_names_the_bot_of_telegram_and_never_reads_it() -> None:
    texts = {path: path.read_text() for path in sorted(INFRA.rglob("*.tf"))}
    assert texts
    # A data source, or a resource, would write the value in the state.
    for path, text in texts.items():
        assert not re.search(r'^data "aws_ssm_parameter', text, re.M), path
        if path.name != "services.tf":
            assert "credit-risk-telegram" not in text, path
    services = texts[SYSTEM / "services.tf"]
    # The two the workflow looks for before a session (T43.18) are the two Grafana asks for.
    found = re.findall(r":parameter(/credit-risk-telegram/[\w-]+)", services)
    assert sorted(found) == sorted(aws.TELEGRAM)


# T42.15
def test_mlflow_in_ecs_allows_exactly_the_origin_of_its_cloudfront() -> None:
    text = (SYSTEM / "services.tf").read_text()
    allowed = re.findall(r"^\s+MLFLOW_SERVER_CORS_ALLOWED_ORIGINS\s+=\s+(.+)$", text, re.M)
    # The address the browser comes from, and nothing else: no `*`, which turns off the
    # protection of MLflow against changes asked by another site (E-133, D-238).
    assert allowed == ['"https://${aws_cloudfront_distribution.web["mlflow"].domain_name}"']
    assert "MLFLOW_SERVER_CORS_ALLOWED_ORIGINS" in ecs_variables()["mlflow"]


#: What reaches the source of the simulated world, or its prepared copy (D-043).
WORLD: Final = re.compile(r"\bSIM_(SOURCE|CACHE)\b|\./data/raw|data/raw\b")


# T42.14 (its part outside Terraform; the roles are in system.tftest.hcl)
def test_only_the_clock_reaches_the_source_of_the_world_in_compose_and_in_ecs() -> None:
    services = yaml.safe_load((INFRA.parent / "docker-compose.yml").read_text())["services"]
    mounting = {
        name for name, service in services.items()
        if any(WORLD.search(str(volume)) for volume in service.get("volumes", []))
    }  # fmt: skip
    assert mounting == {"clock"}
    told = {name for name, service in services.items()
            if any(WORLD.search(v) for v in service.get("environment", {}))}  # fmt: skip
    assert told <= {"clock"}
    ecs = ecs_variables()
    assert {name for name, names in ecs.items() if any(WORLD.search(v) for v in names)} == {"clock"}
    # Each of them has a role of its own: the system's worker reads only its session.
    text = (SYSTEM / "services.tf").read_text()
    roles = dict(
        re.findall(r"^    (worker|clock) = \{\n.*?^      role\s+= \"(\w+)\"", text, re.M | re.S)
    )
    assert roles == {"worker": "worker", "clock": "clock"}
