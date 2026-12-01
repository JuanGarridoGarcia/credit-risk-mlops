# The first net of D-184 (the second, the expiry of the system, comes with the system).
# Credits pay the bills of a new account, so a budget counting them would stay at zero and
# never warn: it counts the cost before credits, which is what spends them.
resource "aws_budgets_budget" "monthly" {
  name         = "${local.project}-monthly"
  budget_type  = "COST"
  limit_amount = format("%.2f", var.monthly_budget_usd)
  limit_unit   = "USD"
  time_unit    = "MONTHLY"

  cost_types {
    include_credit = false
    include_refund = false
  }

  dynamic "notification" {
    for_each = {
      actual_25    = { threshold = 25, type = "ACTUAL" }
      actual_50    = { threshold = 50, type = "ACTUAL" }
      actual_100   = { threshold = 100, type = "ACTUAL" }
      forecast_100 = { threshold = 100, type = "FORECASTED" }
    }

    content {
      comparison_operator        = "GREATER_THAN"
      threshold                  = notification.value.threshold
      threshold_type             = "PERCENTAGE"
      notification_type          = notification.value.type
      subscriber_email_addresses = [var.alert_email]
    }
  }
}
