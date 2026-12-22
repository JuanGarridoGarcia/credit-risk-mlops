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
        Sid    = "SecretsOfTheSession"
        Effect = "Allow"
        Action = "ssm:GetParameters"
        Resource = concat(
          [for parameter in aws_ssm_parameter.secret : parameter.arn],
          var.telegram ? values(local.telegram_bot) : [],
        )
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
# the task that restores one reads it, and only the task that builds one writes it, and
# never deletes anything (D-201, D-214, T46.4).
locals {
  # Where the photo a session starts from lives: a photo under golden/, the checkpoint of
  # a build that resumes under checkpoints/ (D-216, D-220).
  photo_prefix = length(regexall("/", var.photo_version)) > 0 ? "checkpoints/${var.photo_version}" : "golden/${var.photo_version}"

  task_roles = merge(
    {
      # The clock, the simulated world: reads the source and the prepared copy, keeps the
      # prepared copy if it is missing, and reads and writes the files of its session,
      # where it delivers each month and runs the monthly flow (E-056).
      clock = {
        read   = ["raw/*", "simulator/*", "sessions/${var.session}/*"]
        write  = ["simulator/*", "sessions/${var.session}/*"]
        delete = ["simulator/*", "sessions/${var.session}/*"]
      }
      # The worker, the system: only the files of its session. It never reaches the source
      # of the world nor its prepared copy, as in compose, where it does not mount them
      # (D-043, D-224).
      worker = {
        read   = ["sessions/${var.session}/*"]
        write  = ["sessions/${var.session}/*"]
        delete = ["sessions/${var.session}/*"]
      }
      # MLflow: the artefacts of the models of this session.
      mlflow = {
        read   = ["sessions/${var.session}/mlflow/*"]
        write  = ["sessions/${var.session}/mlflow/*"]
        delete = ["sessions/${var.session}/mlflow/*"]
      }
    },
    # Restore: reads the photo it was given, and fills the folder of its session.
    local.restoring ? {
      restore = {
        read   = ["${local.photo_prefix}/*", "sessions/${var.session}/*"]
        write  = ["sessions/${var.session}/*"]
        delete = ["sessions/${var.session}/*"]
      }
    } : {},
    # Build: reads the folder of its session and writes only its own checkpoints and its
    # photo, which it reads back to check them whole. A photo is written once, so it
    # deletes nothing (T46.3).
    local.building ? {
      build = {
        read   = ["sessions/${var.session}/*", "checkpoints/${var.save_version}/*", "golden/${var.save_version}/*"]
        write  = ["checkpoints/${var.save_version}/*", "golden/${var.save_version}/*"]
        delete = []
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
    Statement = concat(
      [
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
          Action   = ["s3:PutObject", "s3:AbortMultipartUpload", "s3:ListMultipartUploadParts"]
          Resource = [for p in each.value.write : "${data.aws_s3_bucket.data.arn}/${p}"]
        },
      ],
      length(each.value.delete) > 0 ? [
        {
          Sid      = "Delete"
          Effect   = "Allow"
          Action   = "s3:DeleteObject"
          Resource = [for p in each.value.delete : "${data.aws_s3_bucket.data.arn}/${p}"]
        },
      ] : [],
    )
  })
}
