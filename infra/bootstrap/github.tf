# GitHub enters the account with OpenID Connect (D-181): each workflow run gets a signed
# token naming its repository and branch, and AWS trades it for credentials of one hour.
# The token names the owner and the repository with their fixed numbers too
# ("repo:owner@id/repository@id:..."), and the roles ask for them (E-093).
# No access key exists anywhere.
resource "aws_iam_openid_connect_provider" "github" {
  url            = "https://token.actions.githubusercontent.com"
  client_id_list = ["sts.amazonaws.com"]
}

locals {
  account_id = data.aws_caller_identity.current.account_id
  # What every token must say: issued for AWS, and by a run of this repository.
  token_audience = { "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com" }
  # The roles of the system (second pull request of 7.2) live under this path, and are
  # the only ones the apply role may create, always with the boundary below.
  workload_roles = "arn:aws:iam::${local.account_id}:role/${local.project}/*"
}

# Read-only: plans of pull requests and the weekly drift check (T39.4). Any run of the
# repository may use it, since it can change nothing.
resource "aws_iam_role" "plan" {
  name                 = "${local.project}-github-plan"
  path                 = "/${local.project}-bootstrap/"
  max_session_duration = 3600

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Federated = aws_iam_openid_connect_provider.github.arn }
      Action    = "sts:AssumeRoleWithWebIdentity"
      Condition = {
        StringEquals = local.token_audience
        StringLike   = { "token.actions.githubusercontent.com:sub" = "repo:${var.github_repository}:*" }
      }
    }]
  })
}

resource "aws_iam_role_policy_attachment" "plan_read_only" {
  role       = aws_iam_role.plan.name
  policy_arn = "arn:aws:iam::aws:policy/ReadOnlyAccess"
}

# Creates and destroys the system: only runs of the branch main (manual runs and schedules
# of main carry the same subject), so a pull request can never apply anything.
resource "aws_iam_role" "apply" {
  name                 = "${local.project}-github-apply"
  path                 = "/${local.project}-bootstrap/"
  max_session_duration = 3600

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Federated = aws_iam_openid_connect_provider.github.arn }
      Action    = "sts:AssumeRoleWithWebIdentity"
      Condition = {
        StringEquals = merge(local.token_audience, {
          "token.actions.githubusercontent.com:sub" = "repo:${var.github_repository}:ref:refs/heads/main"
        })
      }
    }]
  })
}

# Everything but IAM, and Organizations and account settings (AWS managed policy).
resource "aws_iam_role_policy_attachment" "apply_power_user" {
  role       = aws_iam_role.apply.name
  policy_arn = "arn:aws:iam::aws:policy/PowerUserAccess"
}

# The most a role of the system may ever do, whatever its own policy says: write logs,
# read and write objects, read its secrets, and, for the kill switch (D-197), stop what
# costs money in the system and nothing else. The apply role can only create roles that
# carry it, so it cannot make itself an administrator.
resource "aws_iam_policy" "workload_boundary" {
  name = "${local.project}-workload-boundary"
  path = "/${local.project}-bootstrap/"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "WhatTheSystemUses"
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup", "logs:CreateLogStream", "logs:PutLogEvents",
          "s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:ListBucket",
          "s3:GetBucketLocation", "s3:AbortMultipartUpload", "s3:ListMultipartUploadParts",
          "secretsmanager:GetSecretValue", "ssm:GetParameters", "kms:Decrypt",
          "servicediscovery:DiscoverInstances", "cloudwatch:PutMetricData",
        ]
        Resource = "*"
      },
      {
        # The kill switch finds the session by its tags (D-197).
        Sid    = "KillSwitchFinds"
        Effect = "Allow"
        Action = [
          "tag:GetResources", "ecs:ListClusters", "ecs:ListServices", "ecs:DescribeServices",
          "rds:DescribeDBInstances", "ec2:DescribeNatGateways", "ec2:DescribeAddresses",
          "elasticloadbalancing:DescribeLoadBalancers", "elasticloadbalancing:DescribeTags",
        ]
        Resource = "*"
      },
      {
        # ... and stops only what carries the tag of the system, never the base or the data.
        Sid    = "KillSwitchStopsOnlyTheSystem"
        Effect = "Allow"
        Action = [
          "ecs:UpdateService", "rds:DeleteDBInstance", "ec2:DeleteNatGateway",
          "ec2:ReleaseAddress", "elasticloadbalancing:DeleteLoadBalancer",
        ]
        Resource  = "*"
        Condition = { StringEquals = { "aws:ResourceTag/Stack" = "system" } }
      },
      {
        Sid      = "SchedulerCallsTheKillSwitch"
        Effect   = "Allow"
        Action   = "lambda:InvokeFunction"
        Resource = "arn:aws:lambda:${local.region}:${local.account_id}:function:${local.project}-*"
      },
    ]
  })
}

resource "aws_iam_role_policy" "apply_limits" {
  name = "limits"
  role = aws_iam_role.apply.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "RolesOfTheSystemWithTheBoundary"
        Effect   = "Allow"
        Action   = ["iam:CreateRole", "iam:PutRolePolicy", "iam:AttachRolePolicy"]
        Resource = local.workload_roles
        Condition = {
          StringEquals = { "iam:PermissionsBoundary" = aws_iam_policy.workload_boundary.arn }
        }
      },
      {
        Sid    = "ManageRolesOfTheSystem"
        Effect = "Allow"
        Action = [
          "iam:GetRole", "iam:DeleteRole", "iam:TagRole", "iam:UntagRole", "iam:UpdateRole",
          "iam:UpdateAssumeRolePolicy", "iam:GetRolePolicy", "iam:DeleteRolePolicy",
          "iam:ListRolePolicies", "iam:DetachRolePolicy", "iam:ListAttachedRolePolicies",
          "iam:ListInstanceProfilesForRole",
        ]
        Resource = local.workload_roles
      },
      {
        Sid      = "PassRolesOfTheSystem"
        Effect   = "Allow"
        Action   = "iam:PassRole"
        Resource = local.workload_roles
        Condition = {
          StringEquals = {
            # The tasks of ECS, and the kill switch: its function and the schedule that calls it.
            "iam:PassedToService" = [
              "ecs-tasks.amazonaws.com", "lambda.amazonaws.com", "scheduler.amazonaws.com",
            ]
          }
        }
      },
      {
        Sid      = "ReadPolicies"
        Effect   = "Allow"
        Action   = ["iam:GetPolicy", "iam:GetPolicyVersion"]
        Resource = "*"
      },
      {
        Sid      = "KeepTheBoundary"
        Effect   = "Deny"
        Action   = ["iam:DeleteRolePermissionsBoundary", "iam:PutRolePermissionsBoundary"]
        Resource = "*"
      },
      {
        # Stockholm only (D-180, D-211). The global services answer from us-east-1: IAM, STS,
        # the budget and billing, and the two the system uses, CloudFront (D-188) and Route 53,
        # where Cloud Map keeps the private names (D-196). Without these two, E-075.
        Sid    = "OnlyStockholm"
        Effect = "Deny"
        NotAction = [
          "iam:*", "sts:*", "budgets:*", "ce:*", "support:*", "account:*",
          "cloudfront:*", "route53:*",
        ]
        Resource  = "*"
        Condition = { StringNotEquals = { "aws:RequestedRegion" = local.region } }
      },
      {
        # The base is changed only by its owner, from CloudShell (bootstrap.sh).
        Sid    = "LeaveTheBaseAlone"
        Effect = "Deny"
        Action = [
          "s3:DeleteBucket", "s3:PutBucketPolicy", "s3:DeleteBucketPolicy",
          "s3:PutBucketVersioning", "s3:PutLifecycleConfiguration",
          "s3:PutEncryptionConfiguration", "s3:PutBucketPublicAccessBlock",
        ]
        Resource = aws_s3_bucket.state.arn
      },
      {
        Sid      = "LeaveTheBudgetAlone"
        Effect   = "Deny"
        Action   = ["budgets:ModifyBudget", "budgets:DeleteBudgetAction"]
        Resource = "*"
      },
    ]
  })
}
