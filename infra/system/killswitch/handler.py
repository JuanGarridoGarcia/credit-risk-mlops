"""The kill switch of the system in AWS (D-197).

Runs in Lambda when GitHub did not turn the system off: an hour after the session should
have ended (EventBridge Scheduler), or when traffic through the NAT says a task is
restarting in a loop (a CloudWatch alarm). It stops what costs money by the hour and
nothing else: the services go to zero, and the database, the load balancer, the NAT
gateway and its address are deleted. What is left costs nothing at rest and is removed by
the next ``terraform destroy``.

It acts only on resources tagged ``Project=credit-risk-mlops`` and ``Stack=system``; the
role it runs with cannot touch anything else either (the boundary of the base, D-181).
Every step tolerates what is already gone, so a second run finds nothing to do, and one
failed step does not stop the others.
"""

import logging
from collections.abc import Callable, Iterator
from typing import Any

import boto3
from botocore.exceptions import ClientError

log = logging.getLogger()
log.setLevel(logging.INFO)

#: The tags that make a resource part of the system (infra/system, default_tags).
TAGS = {"Project": "credit-risk-mlops", "Stack": "system"}
#: Errors that mean the resource is already gone or on its way out.
GONE = {
    "DBInstanceNotFound", "DBInstanceNotFoundFault", "InvalidDBInstanceState",
    "InvalidDBInstanceStateFault", "NatGatewayNotFound", "InvalidAllocationID.NotFound",
    "LoadBalancerNotFound", "ServiceNotFoundException", "ServiceNotActiveException",
    "ClusterNotFoundException",
}  # fmt: skip


def _tagged(tags: list[dict[str, str]] | None) -> bool:
    """Whether a list of tags (``Key``/``Value`` or ECS's ``key``/``value``) names the system."""
    found = {t.get("Key", t.get("key")): t.get("Value", t.get("value")) for t in tags or []}
    return all(found.get(key) == value for key, value in TAGS.items())


def _filters() -> list[dict[str, Any]]:
    return [{"Name": f"tag:{key}", "Values": [value]} for key, value in TAGS.items()]


def _gone(error: ClientError) -> bool:
    return error.response.get("Error", {}).get("Code") in GONE


def _chunks(items: list[str], size: int) -> Iterator[list[str]]:
    for start in range(0, len(items), size):
        yield items[start : start + size]


def stop_services(ecs: Any) -> list[str]:
    """Set every running service of the system to zero tasks."""
    stopped = []
    for page in ecs.get_paginator("list_clusters").paginate():
        for cluster in page["clusterArns"]:
            arns = [
                arn
                for services in ecs.get_paginator("list_services").paginate(cluster=cluster)
                for arn in services["serviceArns"]
            ]
            for batch in _chunks(arns, 10):
                described = ecs.describe_services(cluster=cluster, services=batch, include=["TAGS"])
                for service in described["services"]:
                    if not _tagged(service.get("tags")) or service.get("desiredCount", 0) == 0:
                        continue
                    try:
                        ecs.update_service(
                            cluster=cluster, service=service["serviceArn"], desiredCount=0
                        )
                        stopped.append(service["serviceName"])
                    except ClientError as error:
                        if not _gone(error):
                            raise
    return stopped


def delete_databases(rds: Any) -> list[str]:
    """Delete every database of the system, keeping no snapshot and no backup (T42.9)."""
    deleted = []
    for page in rds.get_paginator("describe_db_instances").paginate():
        for db in page["DBInstances"]:
            if not _tagged(db.get("TagList")) or db.get("DBInstanceStatus") == "deleting":
                continue
            try:
                rds.delete_db_instance(
                    DBInstanceIdentifier=db["DBInstanceIdentifier"],
                    SkipFinalSnapshot=True,
                    DeleteAutomatedBackups=True,
                )
                deleted.append(db["DBInstanceIdentifier"])
            except ClientError as error:
                if not _gone(error):
                    raise
    return deleted


def delete_load_balancers(elbv2: Any) -> list[str]:
    """Delete every load balancer of the system."""
    arns = [
        lb["LoadBalancerArn"]
        for page in elbv2.get_paginator("describe_load_balancers").paginate()
        for lb in page["LoadBalancers"]
    ]
    deleted = []
    for batch in _chunks(arns, 20):
        for description in elbv2.describe_tags(ResourceArns=batch)["TagDescriptions"]:
            if not _tagged(description.get("Tags")):
                continue
            try:
                elbv2.delete_load_balancer(LoadBalancerArn=description["ResourceArn"])
                deleted.append(description["ResourceArn"])
            except ClientError as error:
                if not _gone(error):
                    raise
    return deleted


def delete_nat_gateways(ec2: Any, wait: Callable[[list[str]], None]) -> list[str]:
    """Delete every NAT gateway of the system and wait until they are gone, so that their
    addresses can be released."""
    found = ec2.describe_nat_gateways(
        Filter=[*_filters(), {"Name": "state", "Values": ["pending", "available"]}]
    )["NatGateways"]
    deleted = []
    for nat in found:
        if not _tagged(nat.get("Tags")):  # the filter, checked again here
            continue
        try:
            ec2.delete_nat_gateway(NatGatewayId=nat["NatGatewayId"])
            deleted.append(nat["NatGatewayId"])
        except ClientError as error:
            if not _gone(error):
                raise
    if deleted:
        wait(deleted)
    return deleted


def release_addresses(ec2: Any) -> list[str]:
    """Release every elastic address of the system that nothing uses any more."""
    released = []
    for address in ec2.describe_addresses(Filters=_filters())["Addresses"]:
        if not _tagged(address.get("Tags")):  # the filter, checked again here
            continue
        if address.get("AssociationId"):
            log.warning("address %s is still in use; left for terraform destroy",
                        address.get("PublicIp"))  # fmt: skip
            continue
        try:
            ec2.release_address(AllocationId=address["AllocationId"])
            released.append(address["AllocationId"])
        except ClientError as error:
            if not _gone(error):
                raise
    return released


def _wait_for_nat(ec2: Any) -> Callable[[list[str]], None]:
    def wait(ids: list[str]) -> None:
        ec2.get_waiter("nat_gateway_deleted").wait(
            NatGatewayIds=ids, WaiterConfig={"Delay": 10, "MaxAttempts": 48}
        )

    return wait


def stop_everything(session: Any, wait_for_nat: bool = True) -> dict[str, Any]:
    """Every step, in order; a failed step is reported and the others still run."""
    ec2 = session.client("ec2")
    steps: list[tuple[str, Callable[[], list[str]]]] = [
        ("services", lambda: stop_services(session.client("ecs"))),
        ("databases", lambda: delete_databases(session.client("rds"))),
        ("load_balancers", lambda: delete_load_balancers(session.client("elbv2"))),
        (
            "nat_gateways",
            lambda: delete_nat_gateways(
                ec2, _wait_for_nat(ec2) if wait_for_nat else lambda ids: None
            ),
        ),
        ("addresses", lambda: release_addresses(ec2)),
    ]
    done: dict[str, Any] = {}
    failed: dict[str, str] = {}
    for name, step in steps:
        try:
            done[name] = step()
        except Exception as error:  # one failure must not stop the rest
            log.exception("step %s failed", name)
            failed[name] = str(error)
    log.info("stopped: %s; failed: %s", done, failed)
    return {"stopped": done, "failed": failed}


def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    """Entry point of Lambda. Fails if any step failed, so Lambda runs it again."""
    log.info("kill switch called: %s", event)
    result = stop_everything(boto3.session.Session())
    if result["failed"]:
        raise RuntimeError(f"kill switch: some steps failed: {result['failed']}")
    return result
