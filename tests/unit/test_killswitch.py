"""T45.2: the logic of the kill switch (D-197), approved by Juan on 2026-12-01.

The function (``infra/system/killswitch/handler.py``) runs against moto's AWS, in the
test process: the system's resources and others like them that are not the system's.
"""

import importlib.util
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import Any

import boto3
import pytest
from moto import mock_aws

HANDLER = Path(__file__).parents[2] / "infra" / "system" / "killswitch" / "handler.py"
REGION = "eu-north-1"
SYSTEM = [{"Key": "Project", "Value": "credit-risk-mlops"}, {"Key": "Stack", "Value": "system"}]
DATA = [{"Key": "Project", "Value": "credit-risk-mlops"}, {"Key": "Stack", "Value": "data"}]


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("killswitch_handler", HANDLER)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


killswitch = _load()


@dataclass(frozen=True)
class World:
    """Two of each costly resource: one of the system, one that is not."""

    session: Any
    clusters: dict[str, str]
    databases: dict[str, str]
    nats: dict[str, str]
    addresses: dict[str, str]
    balancers: dict[str, str]


def _lower(tags: list[dict[str, str]]) -> list[dict[str, str]]:
    return [{"key": t["Key"], "value": t["Value"]} for t in tags]


@pytest.fixture
def world(monkeypatch: pytest.MonkeyPatch) -> Iterator[World]:
    for name in ("AWS_ENDPOINT_URL_S3", "AWS_ENDPOINT_URL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    monkeypatch.setenv("AWS_DEFAULT_REGION", REGION)
    with mock_aws():
        session = boto3.session.Session(region_name=REGION)
        ec2, rds = session.client("ec2"), session.client("rds")
        ecs, elbv2 = session.client("ecs"), session.client("elbv2")
        vpc = ec2.create_vpc(CidrBlock="10.40.0.0/16")["Vpc"]["VpcId"]
        subnets = [
            ec2.create_subnet(
                VpcId=vpc, CidrBlock=f"10.40.{i}.0/24", AvailabilityZone=f"{REGION}{z}"
            )["Subnet"]["SubnetId"]
            for i, z in enumerate("ab")
        ]
        clusters, databases, nats, addresses, balancers = {}, {}, {}, {}, {}
        for owner, tags in (("system", SYSTEM), ("other", DATA)):
            cluster = ecs.create_cluster(clusterName=f"c-{owner}", tags=_lower(tags))
            clusters[owner] = cluster["cluster"]["clusterArn"]
            ecs.register_task_definition(
                family=f"t-{owner}",
                containerDefinitions=[{"name": "x", "image": "x", "memory": 512}],
            )
            ecs.create_service(
                cluster=clusters[owner], serviceName=f"s-{owner}", taskDefinition=f"t-{owner}",
                desiredCount=1, tags=_lower(tags),
            )  # fmt: skip
            rds.create_db_instance(
                DBInstanceIdentifier=f"db-{owner}", DBInstanceClass="db.t4g.micro",
                Engine="postgres", MasterUsername="u", MasterUserPassword="password123",
                AllocatedStorage=20, Tags=tags,
            )  # fmt: skip
            databases[owner] = f"db-{owner}"
            spec = [{"ResourceType": "elastic-ip", "Tags": tags}]
            addresses[owner] = ec2.allocate_address(Domain="vpc", TagSpecifications=spec)[
                "AllocationId"
            ]
            nats[owner] = ec2.create_nat_gateway(
                SubnetId=subnets[0], AllocationId=addresses[owner],
                TagSpecifications=[{"ResourceType": "natgateway", "Tags": tags}],
            )["NatGateway"]["NatGatewayId"]  # fmt: skip
            balancers[owner] = elbv2.create_load_balancer(
                Name=f"lb-{owner}", Subnets=subnets, Scheme="internal", Tags=tags
            )["LoadBalancers"][0]["LoadBalancerArn"]
        yield World(session, clusters, databases, nats, addresses, balancers)


def _desired(world: World, owner: str) -> int:
    ecs = world.session.client("ecs")
    found = ecs.describe_services(cluster=world.clusters[owner], services=[f"s-{owner}"])
    return int(found["services"][0]["desiredCount"])


def _databases(world: World) -> set[str]:
    return {
        db["DBInstanceIdentifier"]
        for db in world.session.client("rds").describe_db_instances()["DBInstances"]
    }


def _nat_state(world: World, owner: str) -> str:
    found = world.session.client("ec2").describe_nat_gateways(NatGatewayIds=[world.nats[owner]])
    return str(found["NatGateways"][0]["State"])


def _addresses(world: World) -> set[str]:
    return {
        a["AllocationId"] for a in world.session.client("ec2").describe_addresses()["Addresses"]
    }


def _balancers(world: World) -> set[str]:
    found = world.session.client("elbv2").describe_load_balancers()["LoadBalancers"]
    return {lb["LoadBalancerArn"] for lb in found}


# T45.2
def test_the_kill_switch_stops_what_costs_in_the_system_and_nothing_else(world: World) -> None:
    result = killswitch.stop_everything(world.session, wait_for_nat=False)

    assert result["failed"] == {}
    assert (_desired(world, "system"), _desired(world, "other")) == (0, 1)
    assert _databases(world) == {"db-other"}
    assert (_nat_state(world, "system"), _nat_state(world, "other")) == ("deleted", "available")
    assert _balancers(world) == {world.balancers["other"]}
    assert world.addresses["other"] in _addresses(world)
    assert result["stopped"]["services"] == ["s-system"]
    assert result["stopped"]["databases"] == ["db-system"]
    assert result["stopped"]["nat_gateways"] == [world.nats["system"]]
    assert result["stopped"]["load_balancers"] == [world.balancers["system"]]


def test_the_kill_switch_releases_the_address_once_its_nat_is_gone(world: World) -> None:
    killswitch.stop_everything(world.session, wait_for_nat=False)
    ec2 = world.session.client("ec2")
    # Still held by its NAT (moto keeps it so): left alone, for terraform destroy.
    assert world.addresses["system"] in _addresses(world)
    # AWS frees the address once the NAT is deleted; moto does not, so the test does.
    (held,) = ec2.describe_addresses(AllocationIds=[world.addresses["system"]])["Addresses"]
    ec2.disassociate_address(AssociationId=held["AssociationId"])

    assert killswitch.release_addresses(ec2) == [world.addresses["system"]]

    assert world.addresses["system"] not in _addresses(world)
    assert world.addresses["other"] in _addresses(world)


def test_a_second_run_finds_nothing_to_do_and_does_not_fail(world: World) -> None:
    killswitch.stop_everything(world.session, wait_for_nat=False)
    again = killswitch.stop_everything(world.session, wait_for_nat=False)

    assert again["failed"] == {}
    assert again["stopped"] == {
        "services": [], "databases": [], "load_balancers": [], "nat_gateways": [],
        "addresses": [],
    }  # fmt: skip
    assert (_desired(world, "other"), "db-other" in _databases(world)) == (1, True)


def test_a_resource_already_gone_does_not_stop_the_rest(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    from botocore.exceptions import ClientError

    def gone(**_: Any) -> None:
        raise ClientError({"Error": {"Code": "DBInstanceNotFound"}}, "DeleteDBInstance")

    rds = world.session.client("rds")
    monkeypatch.setattr(rds, "delete_db_instance", gone)
    assert killswitch.delete_databases(rds) == []  # gone in the meantime: nothing to do

    # A step that fails for another reason is reported, and the others still run.
    def broken(_: Any) -> list[str]:
        raise RuntimeError("ECS is down")

    monkeypatch.setattr(killswitch, "stop_services", broken)
    result = killswitch.stop_everything(world.session, wait_for_nat=False)
    assert result["failed"] == {"services": "ECS is down"}
    assert _databases(world) == {"db-other"}
    assert _balancers(world) == {world.balancers["other"]}
    # Lambda then fails, so it is run again.
    monkeypatch.setattr(boto3.session, "Session", lambda: world.session)
    monkeypatch.setattr(killswitch, "_wait_for_nat", lambda ec2: lambda ids: None)
    with pytest.raises(RuntimeError, match="some steps failed"):
        killswitch.handler({"source": "test"}, None)
