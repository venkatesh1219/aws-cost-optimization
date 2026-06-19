"""Tag-driven instance scheduler.

EventBridge invokes this twice a day. Instances tagged Schedule=office-hours
are stopped in the evening and started in the morning, based on the `action`
passed in the event. Typically saves ~65% on non-prod compute.
"""
import boto3

ec2 = boto3.client("ec2")
FILTER = [{"Name": "tag:Schedule", "Values": ["office-hours"]}]


def _ids(state: str) -> list[str]:
    res = ec2.describe_instances(
        Filters=FILTER + [{"Name": "instance-state-name", "Values": [state]}]
    )
    return [i["InstanceId"] for r in res["Reservations"] for i in r["Instances"]]


def handler(event, _context):
    action = event.get("action", "stop")
    if action == "stop":
        ids = _ids("running")
        if ids:
            ec2.stop_instances(InstanceIds=ids)
        return {"stopped": ids}
    ids = _ids("stopped")
    if ids:
        ec2.start_instances(InstanceIds=ids)
    return {"started": ids}
