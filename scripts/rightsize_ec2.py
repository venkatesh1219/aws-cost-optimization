#!/usr/bin/env python3
"""Flag over-provisioned EC2 instances using 14 days of CloudWatch CPU data.

Instances whose p95 CPU stays below a threshold are candidates to drop one
size. Read-only: prints a report, changes nothing.
"""
from __future__ import annotations
import argparse
import datetime as dt
import boto3
from tabulate import tabulate

# One step down the common general-purpose ladder.
DOWNSIZE = {
    "m6i.2xlarge": "m6i.xlarge", "m6i.xlarge": "m6i.large", "m6i.large": "t3.large",
    "m5.2xlarge": "m5.xlarge", "m5.xlarge": "m5.large", "m5.large": "t3.large",
}


def p95_cpu(cw, instance_id: str, days: int) -> float | None:
    end = dt.datetime.utcnow()
    res = cw.get_metric_statistics(
        Namespace="AWS/EC2", MetricName="CPUUtilization",
        Dimensions=[{"Name": "InstanceId", "Value": instance_id}],
        StartTime=end - dt.timedelta(days=days), EndTime=end,
        Period=3600, ExtendedStatistics=["p95"],
    )
    points = [d["ExtendedStatistics"]["p95"] for d in res["Datapoints"]]
    return max(points) if points else None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--region", default="ap-south-1")
    ap.add_argument("--threshold", type=float, default=40.0, help="p95 CPU%% below this = downsize")
    ap.add_argument("--days", type=int, default=14)
    args = ap.parse_args()

    ec2 = boto3.client("ec2", region_name=args.region)
    cw = boto3.client("cloudwatch", region_name=args.region)

    rows = []
    reservations = ec2.describe_instances(
        Filters=[{"Name": "instance-state-name", "Values": ["running"]}]
    )["Reservations"]
    for r in reservations:
        for inst in r["Instances"]:
            iid, itype = inst["InstanceId"], inst["InstanceType"]
            cpu = p95_cpu(cw, iid, args.days)
            if cpu is not None and cpu < args.threshold and itype in DOWNSIZE:
                rows.append([iid, itype, f"{cpu:.1f}%", DOWNSIZE[itype]])

    if not rows:
        print("No right-sizing candidates found.")
        return
    print(tabulate(rows, headers=["Instance", "Current", "p95 CPU", "Suggested"]))
    print(f"\n{len(rows)} candidate(s). Review before resizing.")


if __name__ == "__main__":
    main()
