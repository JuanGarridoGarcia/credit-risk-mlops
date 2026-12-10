# The kill switch (D-197): if GitHub does not turn the system off, AWS does. A schedule of
# EventBridge calls a Lambda function when the session ends (E-099), and an
# alarm calls it if the NAT moves more than 10 GB in an hour (a task restarting in a loop
# pulls its image again and again). The function stops only what carries the tags of the
# system (killswitch/handler.py), and its role cannot touch anything else.
# It is created before the costly resources and destroyed after them (their depends_on),
# so it watches the whole life of the session.

data "archive_file" "killswitch" {
  type        = "zip"
  source_file = "${path.module}/killswitch/handler.py"
  output_path = "${path.module}/.build/killswitch.zip"
}

resource "aws_iam_role" "killswitch" {
  name                 = "${local.project}-killswitch"
  path                 = local.role_path
  permissions_boundary = data.aws_iam_policy.boundary.arn

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "lambda.amazonaws.com" }
      Action    = "sts:AssumeRole"
      Condition = { StringEquals = { "aws:SourceAccount" = local.account } }
    }]
  })
}

resource "aws_iam_role_policy" "killswitch" {
  name = "stop-the-system"
  role = aws_iam_role.killswitch.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "Find"
        Effect = "Allow"
        Action = [
          "ecs:ListClusters", "ecs:ListServices", "ecs:DescribeServices",
          "rds:DescribeDBInstances", "ec2:DescribeNatGateways", "ec2:DescribeAddresses",
          "elasticloadbalancing:DescribeLoadBalancers", "elasticloadbalancing:DescribeTags",
        ]
        Resource = "*"
      },
      {
        # Only what carries the tag of the system: never the base, never the data bucket.
        Sid    = "StopOnlyTheSystem"
        Effect = "Allow"
        Action = [
          "ecs:UpdateService", "rds:DeleteDBInstance", "ec2:DeleteNatGateway",
          "ec2:ReleaseAddress", "elasticloadbalancing:DeleteLoadBalancer",
        ]
        Resource  = "*"
        Condition = { StringEquals = { "aws:ResourceTag/Stack" = "system" } }
      },
      {
        Sid      = "Logs"
        Effect   = "Allow"
        Action   = ["logs:CreateLogStream", "logs:PutLogEvents"]
        Resource = "${aws_cloudwatch_log_group.killswitch.arn}:*"
      },
    ]
  })
}

#trivy:ignore:AVD-AWS-0017
resource "aws_cloudwatch_log_group" "killswitch" {
  name              = "/aws/lambda/${local.project}-killswitch"
  retention_in_days = 7
}

# No tracing: X-Ray costs and the function logs every step.
#trivy:ignore:AVD-AWS-0066
resource "aws_lambda_function" "killswitch" {
  function_name    = "${local.project}-killswitch"
  role             = aws_iam_role.killswitch.arn
  runtime          = "python3.12"
  handler          = "handler.handler"
  filename         = data.archive_file.killswitch.output_path
  source_code_hash = data.archive_file.killswitch.output_base64sha256
  timeout          = 600
  memory_size      = 128
  # No reserved concurrency (E-097): a new account has 10 concurrent runs in all and AWS
  # keeps those 10 unreserved, so none can be reserved. Two runs at once are harmless:
  # each one only stops or deletes what is still there (T45.2).

  logging_config {
    log_format = "Text"
    log_group  = aws_cloudwatch_log_group.killswitch.name
  }

  depends_on = [aws_iam_role_policy.killswitch]
}

# The schedule calls the function with this role.
resource "aws_iam_role" "scheduler" {
  name                 = "${local.project}-scheduler"
  path                 = local.role_path
  permissions_boundary = data.aws_iam_policy.boundary.arn

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "scheduler.amazonaws.com" }
      Action    = "sts:AssumeRole"
      Condition = { StringEquals = { "aws:SourceAccount" = local.account } }
    }]
  })
}

resource "aws_iam_role_policy" "scheduler" {
  name = "call-the-kill-switch"
  role = aws_iam_role.scheduler.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = "lambda:InvokeFunction"
      Resource = aws_lambda_function.killswitch.arn
    }]
  })
}

locals {
  # When the session ends (E-099): the hourly workflow of GitHub runs only a few times a
  # day, so AWS stops what costs on time and aws-ttl removes the rest when it runs.
  killswitch_at = formatdate("YYYY-MM-DD'T'hh:mm:ss", var.expires_at)
}

resource "aws_scheduler_schedule" "killswitch" {
  name                         = "${local.project}-killswitch"
  schedule_expression          = "at(${local.killswitch_at})"
  schedule_expression_timezone = "UTC"

  flexible_time_window {
    mode = "OFF"
  }

  target {
    arn      = aws_lambda_function.killswitch.arn
    role_arn = aws_iam_role.scheduler.arn

    retry_policy {
      maximum_retry_attempts = 3
    }
  }

  depends_on = [aws_iam_role_policy.scheduler]
}

# Bytes in both directions through the NAT in the last hour.
resource "aws_cloudwatch_metric_alarm" "nat_traffic" {
  alarm_name          = "${local.project}-nat-traffic"
  alarm_description   = "More traffic through the NAT than a session needs: the kill switch stops the system (D-197)"
  comparison_operator = "GreaterThanThreshold"
  threshold           = var.nat_alarm_bytes_per_hour
  evaluation_periods  = 1
  datapoints_to_alarm = 1
  treat_missing_data  = "notBreaching"
  alarm_actions       = [aws_lambda_function.killswitch.arn]

  metric_query {
    id          = "total"
    expression  = "sent + received"
    label       = "Bytes through the NAT"
    return_data = true
  }

  dynamic "metric_query" {
    for_each = { sent = "BytesOutToDestination", received = "BytesInFromDestination" }
    content {
      id = metric_query.key
      metric {
        namespace   = "AWS/NATGateway"
        metric_name = metric_query.value
        stat        = "Sum"
        period      = 3600
        dimensions  = { NatGatewayId = aws_nat_gateway.main.id }
      }
    }
  }
}

# The alarm may call the function, and only this alarm.
resource "aws_lambda_permission" "alarm" {
  statement_id  = "nat-traffic-alarm"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.killswitch.function_name
  principal     = "lambda.alarms.cloudwatch.amazonaws.com"
  source_arn    = aws_cloudwatch_metric_alarm.nat_traffic.arn
}
