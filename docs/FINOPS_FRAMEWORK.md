# FinOps Framework

A repeatable cost-management loop, not a one-off cleanup.

## 1. Inform — make spend visible
- Cost allocation tags enforced via SCP/tag policy: `Environment`, `Team`,
  `Project`, `Schedule`.
- Monthly Cost Explorer review by tag; anomalies flagged.
- AWS Budgets alert at 80% actual and 100% forecasted (see `terraform/`).

## 2. Optimize — remove and right-size
| Lever | Tool here | Typical saving |
|-------|-----------|----------------|
| Idle resources (unattached EBS, unused EIPs) | `find_idle_resources.py` | quick wins |
| Over-provisioned EC2 | `rightsize_ec2.py` | 10–20% |
| Non-prod running 24/7 | `instance_scheduler` Lambda | ~65% of non-prod |
| On-demand for stateless | Spot migration | up to 70% |
| Steady baseline | Savings Plans / RIs | 20–40% |

## 3. Operate — keep it from regressing
- Right-sizing + idle reports run on a schedule and post to Slack.
- New accounts inherit budgets and tag policy from the landing zone.
- Cost is a standing agenda item in the platform review.

## Outcome
This program delivered **$8,000/month (32%)** in savings across 4 AWS accounts
while keeping delivery velocity unchanged.
