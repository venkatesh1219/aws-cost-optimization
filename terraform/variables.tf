variable "region" {
  type    = string
  default = "ap-south-1"
}

variable "monthly_budget_usd" {
  type    = string
  default = "20000"
}

variable "alert_emails" {
  type = list(string)
}

variable "scheduler_lambda_arn" {
  type = string
}
