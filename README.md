# AWS Cost Optimization & FinOps

A FinOps toolkit and framework: scripts to surface waste and right-sizing
candidates, a tag-driven scheduler that powers down non-prod out of hours, and
Terraform for budget guardrails — the program that cut **$8K/month (32%)**
across 4 AWS accounts.

> Part of my cloud/DevOps portfolio.

## What's here
```
scripts/rightsize_ec2.py          flag over-provisioned EC2 (14d p95 CPU)
scripts/find_idle_resources.py    unattached EBS volumes + unused Elastic IPs
lambda/instance_scheduler/        stop/start office-hours instances by tag
terraform/                        AWS Budgets alerts + EventBridge schedules
docs/FINOPS_FRAMEWORK.md          the inform → optimize → operate loop
```

## Run the reports (read-only)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/find_idle_resources.py --region ap-south-1
python scripts/rightsize_ec2.py --region ap-south-1 --threshold 40
```
Both only read CloudWatch/EC2 APIs and print a report — they never modify or
delete resources.

## Schedule non-prod shutdowns
Tag instances `Schedule=office-hours`, deploy the Lambda, then apply
`terraform/` to create the start/stop EventBridge rules and budget alerts.

See [`docs/FINOPS_FRAMEWORK.md`](docs/FINOPS_FRAMEWORK.md) for the methodology.

## License
MIT © Venkatesh Sethumurugan
