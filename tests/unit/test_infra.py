"""T39.2 (its part outside Terraform): no access key exists anywhere in the infrastructure
(D-181), approved by Juan on 2026-12-01.

The rest of T39.2 is ``infra/bootstrap/tests/bootstrap.tftest.hcl``, run by ``make
infra-check`` (job ``infra``).
"""

import re
from pathlib import Path
from typing import Final

import yaml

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
