#!/usr/bin/env python3
"""Find waste: unattached EBS volumes and unassociated Elastic IPs.

These are billed even though nothing uses them. Read-only report.
"""
from __future__ import annotations
import argparse
import boto3
from tabulate import tabulate

# Rough on-demand monthly rates for the report's estimate column.
EBS_GB_MONTH = {"gp3": 0.08, "gp2": 0.10, "io1": 0.125, "st1": 0.045}
EIP_IDLE_MONTH = 3.6


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--region", default="ap-south-1")
    args = ap.parse_args()
    ec2 = boto3.client("ec2", region_name=args.region)

    rows, total = [], 0.0
    for v in ec2.describe_volumes(
        Filters=[{"Name": "status", "Values": ["available"]}]
    )["Volumes"]:
        cost = v["Size"] * EBS_GB_MONTH.get(v["VolumeType"], 0.10)
        total += cost
        rows.append(["EBS", v["VolumeId"], f"{v['Size']} GiB {v['VolumeType']}", f"${cost:.2f}/mo"])

    for a in ec2.describe_addresses()["Addresses"]:
        if "AssociationId" not in a:
            total += EIP_IDLE_MONTH
            rows.append(["EIP", a.get("AllocationId", "-"), a.get("PublicIp", "-"), f"${EIP_IDLE_MONTH:.2f}/mo"])

    if not rows:
        print("No idle EBS volumes or Elastic IPs found.")
        return
    print(tabulate(rows, headers=["Type", "Id", "Detail", "Est. waste"]))
    print(f"\nEstimated recoverable: ${total:.2f}/month")


if __name__ == "__main__":
    main()
