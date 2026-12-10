# T39.2: what the base plans, checked without AWS (D-178 to D-185), approved by Juan on
# 2026-12-01. The provider is simulated: nothing is created and no credential is needed.

mock_provider "aws" {
  mock_data "aws_caller_identity" {
    defaults = { account_id = "123456789012" }
  }
}

variables {
  alert_email = "alerts@example.com"
}

run "the_state_bucket_is_private_versioned_encrypted_and_https_only" {
  assert {
    condition     = aws_s3_bucket.state.bucket == "credit-risk-tfstate-123456789012"
    error_message = "The state bucket is named after the account."
  }
  assert {
    condition     = aws_s3_bucket.state.force_destroy == false
    error_message = "The state bucket can only be emptied by the last teardown."
  }
  assert {
    condition     = aws_s3_bucket_versioning.state.versioning_configuration[0].status == "Enabled"
    error_message = "The state bucket keeps every version."
  }
  assert {
    condition = [
      for rule in aws_s3_bucket_server_side_encryption_configuration.state.rule :
      rule.apply_server_side_encryption_by_default[0].sse_algorithm
    ] == ["AES256"]
    error_message = "The state bucket is encrypted."
  }
  assert {
    condition = alltrue([
      aws_s3_bucket_public_access_block.state.block_public_acls,
      aws_s3_bucket_public_access_block.state.block_public_policy,
      aws_s3_bucket_public_access_block.state.ignore_public_acls,
      aws_s3_bucket_public_access_block.state.restrict_public_buckets,
    ])
    error_message = "The state bucket can never be public."
  }
  assert {
    condition = anytrue([
      for statement in jsondecode(aws_s3_bucket_policy.state.policy).Statement :
      try(
        statement.Effect == "Deny" && statement.Action == "s3:*"
        && statement.Condition.Bool["aws:SecureTransport"] == "false",
        false,
      )
    ])
    error_message = "The state bucket refuses every request that is not HTTPS."
  }
}

run "the_budget_warns_four_times_before_credits" {
  assert {
    condition = (
      aws_budgets_budget.monthly.limit_amount == "10.00"
      && aws_budgets_budget.monthly.limit_unit == "USD"
      && aws_budgets_budget.monthly.time_unit == "MONTHLY"
    )
    error_message = "The budget is 10 USD a month."
  }
  assert {
    condition     = aws_budgets_budget.monthly.cost_types[0].include_credit == false
    error_message = "The budget counts the cost before credits, or it would never warn."
  }
  assert {
    condition = toset([
      for n in aws_budgets_budget.monthly.notification :
      "${n.notification_type} ${n.comparison_operator} ${n.threshold} ${n.threshold_type}"
      ]) == toset([
      "ACTUAL GREATER_THAN 25 PERCENTAGE", "ACTUAL GREATER_THAN 50 PERCENTAGE",
      "ACTUAL GREATER_THAN 100 PERCENTAGE", "FORECASTED GREATER_THAN 100 PERCENTAGE",
    ])
    error_message = "The budget warns at 25, 50 and 100 % of the actual cost and 100 % of the forecast."
  }
  assert {
    condition = alltrue([
      for n in aws_budgets_budget.monthly.notification :
      tolist(n.subscriber_email_addresses) == tolist(["alerts@example.com"])
    ])
    error_message = "Every warning goes to the address given."
  }
}

run "the_plan_role_trusts_only_this_repository_and_only_reads" {
  assert {
    condition     = aws_iam_openid_connect_provider.github.url == "https://token.actions.githubusercontent.com"
    error_message = "The identity provider is the one of GitHub Actions."
  }
  assert {
    condition     = tolist(aws_iam_openid_connect_provider.github.client_id_list) == tolist(["sts.amazonaws.com"])
    error_message = "The tokens are issued for AWS."
  }
  assert {
    condition = jsondecode(aws_iam_role.plan.assume_role_policy).Statement[0].Condition == {
      StringEquals = { "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com" }
      StringLike   = { "token.actions.githubusercontent.com:sub" = "repo:JuanGarridoGarcia@93251195/credit-risk-mlops@1465395100:*" }
    }
    error_message = "Only runs of this repository can take the plan role."
  }
  assert {
    condition = (
      aws_iam_role_policy_attachment.plan_read_only.role == aws_iam_role.plan.name
      && aws_iam_role_policy_attachment.plan_read_only.policy_arn == "arn:aws:iam::aws:policy/ReadOnlyAccess"
    )
    error_message = "The plan role only reads."
  }
}

run "the_apply_role_trusts_only_main_and_stays_in_its_limits" {
  assert {
    condition = jsondecode(aws_iam_role.apply.assume_role_policy).Statement[0].Condition == {
      StringEquals = {
        "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com"
        "token.actions.githubusercontent.com:sub" = "repo:JuanGarridoGarcia@93251195/credit-risk-mlops@1465395100:ref:refs/heads/main"
      }
    }
    error_message = "Only runs of the branch main can take the apply role."
  }
  assert {
    condition = anytrue([
      for s in jsondecode(aws_iam_role_policy.apply_limits.policy).Statement :
      try(
        s.Effect == "Allow" && contains(s.Action, "iam:CreateRole")
        && s.Condition.StringEquals["iam:PermissionsBoundary"] == aws_iam_policy.workload_boundary.arn,
        false,
      )
    ])
    error_message = "The apply role creates roles only with the boundary."
  }
  assert {
    condition = anytrue([
      for s in jsondecode(aws_iam_role_policy.apply_limits.policy).Statement :
      try(s.Effect == "Deny" && s.Condition.StringNotEquals["aws:RequestedRegion"] == "eu-north-1", false)
    ])
    error_message = "The apply role works only in Stockholm."
  }
}

# T39.5
run "outside_ireland_the_apply_role_reaches_only_the_global_services_it_needs" {
  assert {
    condition = anytrue([
      for s in jsondecode(aws_iam_role_policy.apply_limits.policy).Statement :
      try(
        s.Effect == "Deny" && s.Condition.StringNotEquals["aws:RequestedRegion"] == "eu-north-1"
        && toset(s.NotAction) == toset([
          "iam:*", "sts:*", "budgets:*", "ce:*", "support:*", "account:*",
          "cloudfront:*", "route53:*",
        ]),
        false,
      )
    ])
    error_message = "Outside Stockholm only IAM, STS, budgets, billing, support, account, CloudFront and Route 53 (E-075)."
  }
  assert {
    condition = anytrue([
      for s in jsondecode(aws_iam_role_policy.apply_limits.policy).Statement :
      try(
        s.Action == "iam:PassRole" && toset(s.Condition.StringEquals["iam:PassedToService"]) == toset([
          "ecs-tasks.amazonaws.com", "lambda.amazonaws.com", "scheduler.amazonaws.com",
        ]),
        false,
      )
    ])
    error_message = "The roles of the system go only to ECS tasks and the kill switch."
  }
  assert {
    condition = anytrue([
      for s in jsondecode(aws_iam_policy.workload_boundary.policy).Statement :
      try(
        contains(s.Action, "rds:DeleteDBInstance")
        && s.Condition.StringEquals["aws:ResourceTag/Stack"] == "system",
        false,
      )
    ])
    error_message = "The kill switch may delete only what carries the tag of the system."
  }
}

# T39.2 (continued)
run "everything_is_in_ireland" {
  assert {
    condition     = output.region == "eu-north-1"
    error_message = "The project has one region, Stockholm."
  }
}

run "an_address_that_is_not_an_email_is_refused" {
  command = plan

  variables {
    alert_email = "not an address"
  }

  expect_failures = [var.alert_email]
}
