# AWS Budgets alert + EventBridge schedules that drive the instance scheduler.

terraform {
  required_version = ">= 1.6.0"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.40" }
  }
}

provider "aws" {
  region = var.region
}

resource "aws_budgets_budget" "monthly" {
  name         = "monthly-cost-guardrail"
  budget_type  = "COST"
  limit_amount = var.monthly_budget_usd
  limit_unit   = "USD"
  time_unit    = "MONTHLY"

  notification {
    comparison_operator        = "GREATER_THAN"
    threshold                  = 80
    threshold_type             = "PERCENTAGE"
    notification_type          = "ACTUAL"
    subscriber_email_addresses = var.alert_emails
  }
  notification {
    comparison_operator        = "GREATER_THAN"
    threshold                  = 100
    threshold_type             = "PERCENTAGE"
    notification_type          = "FORECASTED"
    subscriber_email_addresses = var.alert_emails
  }
}

resource "aws_cloudwatch_event_rule" "stop_evening" {
  name                = "scheduler-stop"
  schedule_expression = "cron(0 14 ? * MON-FRI *)" # 19:30 IST
}

resource "aws_cloudwatch_event_rule" "start_morning" {
  name                = "scheduler-start"
  schedule_expression = "cron(30 3 ? * MON-FRI *)" # 09:00 IST
}

resource "aws_cloudwatch_event_target" "stop" {
  rule  = aws_cloudwatch_event_rule.stop_evening.name
  arn   = var.scheduler_lambda_arn
  input = jsonencode({ action = "stop" })
}

resource "aws_cloudwatch_event_target" "start" {
  rule  = aws_cloudwatch_event_rule.start_morning.name
  arn   = var.scheduler_lambda_arn
  input = jsonencode({ action = "start" })
}
