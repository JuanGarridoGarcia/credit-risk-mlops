# The roles of the system (D-181): under the path credit-risk/, and all with the boundary
# of the base, so none can ever do more than it allows whatever its own policy says.
# Each one has only what its tasks use (T42.5).

locals {
  role_path = "/${local.project}/"

  ecs_tasks_trust = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ecs-tasks.amazonaws.com" }
      Action    = "sts:AssumeRole"
      Condition = { StringEquals = { "aws:SourceAccount" = local.account } }
    }]
  })
}

# What ECS itself needs to start a task: write its logs and read its secrets.
resource "aws_iam_role" "execution" {
  name                 = "${local.project}-execution"
  path                 = local.role_path
  permissions_boundary = data.aws_iam_policy.boundary.arn
  assume_role_policy   = local.ecs_tasks_trust
}

resource "aws_iam_role_policy" "execution" {
  name = "start-tasks"
  role = aws_iam_role.execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "Logs"
        Effect   = "Allow"
        Action   = ["logs:CreateLogStream", "logs:PutLogEvents"]
        Resource = [for group in aws_cloudwatch_log_group.task : "${group.arn}:*"]
      },
      {
        Sid      = "SecretsOfTheSession"
        Effect   = "Allow"
        Action   = "ssm:GetParameters"
        Resource = [for parameter in aws_ssm_parameter.secret : parameter.arn]
      },
      {
        Sid      = "PasswordOfTheDatabase"
        Effect   = "Allow"
        Action   = "secretsmanager:GetSecretValue"
        Resource = aws_db_instance.main.master_user_secret[0].secret_arn
      },
      {
        Sid      = "TheirKeys"
        Effect   = "Allow"
        Action   = "kms:Decrypt"
        Resource = "*"
        Condition = {
          StringEquals = {
            "kms:ViaService" = ["ssm.${local.region}.amazonaws.com", "secretsmanager.${local.region}.amazonaws.com"]
          }
        }
      },
    ]
  })
}

# The roles of the tasks themselves. The API, Prefect, Grafana, the migrations and the
# replay have none: they touch nothing of AWS. No service can read or write a photo: only
# the task that restores one reads it, and only the task that saves one writes it (D-201).
locals {
  task_roles = merge(
    {
      # The worker and the clock: read the source and the prepared copy, keep the prepared
      # copy if it is missing, and read and write the files of their own session.
      flow = {
        read  = ["raw/*", "simulator/*", "sessions/${var.session}/*"]
        write = ["simulator/*", "sessions/${var.session}/*"]
      }
      # MLflow: the artefacts of the models of this session.
      mlflow = {
        read  = ["sessions/${var.session}/mlflow/*"]
        write = ["sessions/${var.session}/mlflow/*"]
      }
    },
    # Restore: reads the photo it was given, and fills the folder of its session.
    local.restoring ? {
      restore = {
        read  = ["golden/${var.photo_version}/*", "sessions/${var.session}/*"]
        write = ["sessions/${var.session}/*"]
      }
    } : {},
    # Save: reads the folder of its session, and writes only the photo it was given.
    local.building ? {
      save = {
        read  = ["sessions/${var.session}/*", "golden/${var.save_version}/*"]
        write = ["golden/${var.save_version}/*"]
      }
    } : {},
  )
}

resource "aws_iam_role" "task" {
  for_each = local.task_roles

  name                 = "${local.project}-${each.key}"
  path                 = local.role_path
  permissions_boundary = data.aws_iam_policy.boundary.arn
  assume_role_policy   = local.ecs_tasks_trust
}

resource "aws_iam_role_policy" "task" {
  for_each = local.task_roles

  name = "files"
  role = aws_iam_role.task[each.key].id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "List"
        Effect    = "Allow"
        Action    = "s3:ListBucket"
        Resource  = data.aws_s3_bucket.data.arn
        Condition = { StringLike = { "s3:prefix" = concat(each.value.read, [for p in each.value.read : trimsuffix(p, "*")]) } }
      },
      {
        Sid      = "Read"
        Effect   = "Allow"
        Action   = "s3:GetObject"
        Resource = [for p in each.value.read : "${data.aws_s3_bucket.data.arn}/${p}"]
      },
      {
        Sid      = "Write"
        Effect   = "Allow"
        Action   = ["s3:PutObject", "s3:DeleteObject", "s3:AbortMultipartUpload", "s3:ListMultipartUploadParts"]
        Resource = [for p in each.value.write : "${data.aws_s3_bucket.data.arn}/${p}"]
      },
    ]
  })
}
