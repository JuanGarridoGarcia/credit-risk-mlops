# The six services of compose as tasks of ECS on Fargate (D-186, D-192), x86, one copy
# each, from the images main published in GHCR with the tag of a commit (T42.4).

locals {
  # A session that starts from a photo restores it before anything else; a session that
  # builds one runs the task build (D-204, D-214).
  restoring = var.photo_version != ""
  building  = var.save_version != ""

  images = {
    serve   = "${var.registry}/credit-risk-serve:${var.image_tag}"
    train   = "${var.registry}/credit-risk-train:${var.image_tag}"
    grafana = "${var.registry}/credit-risk-grafana:${var.image_tag}"
  }

  # The services behind CloudFront: their port, the path the load balancer checks, and the
  # password in front (D-188). The API, which serves the live demo site, has its own: it
  # can be given to a visitor without opening the rest of the system (D-261).
  web = {
    api     = { port = 8000, health = "/health/live", asks_for = "demo-password" }
    mlflow  = { port = 5000, health = "/health", asks_for = "web-password" }
    prefect = { port = 4200, health = "/api/health", asks_for = "web-password" }
    grafana = { port = 3000, health = "/api/health", asks_for = "web-password" }
  }

  # The bot that sends the alerts to the phone of the owner (D-262). Written once by hand
  # in Parameter Store, outside Terraform: named here, never read, so no value reaches the
  # state, and with none of the tags the sweep looks for, so it outlives every session.
  telegram_bot = {
    TELEGRAM_BOT_TOKEN = "arn:aws:ssm:${local.region}:${local.account}:parameter/credit-risk-telegram/bot-token"
    TELEGRAM_CHAT_ID   = "arn:aws:ssm:${local.region}:${local.account}:parameter/credit-risk-telegram/chat-id"
  }

  # Inside the network, every service is <name>.credit-risk.local (D-196).
  url = {
    api     = "http://api.${local.domain}:8000"
    mlflow  = "http://mlflow.${local.domain}:5000"
    prefect = "http://prefect.${local.domain}:4200/api"
  }

  postgres = {
    POSTGRES_HOST = aws_db_instance.main.address
    POSTGRES_PORT = "5432"
    POSTGRES_DB   = aws_db_instance.main.db_name
    POSTGRES_USER = aws_db_instance.main.username
  }
  # RDS keeps the master password as JSON; ECS takes the one key.
  postgres_password = { POSTGRES_PASSWORD = "${aws_db_instance.main.master_user_secret[0].secret_arn}:password::" }

  # Where the flow keeps its files (D-194), and the addresses it calls.
  flow_files = {
    DATA_LOCATION       = local.session_root
    MLFLOW_TRACKING_URI = local.url.mlflow
    PREFECT_API_URL     = local.url.prefect
    API_URL             = local.url.api
  }
  # Only the clock gets the source of the world and its prepared copy (D-043, D-224).
  world = {
    SIM_SOURCE        = "s3://${local.bucket}/raw/accepted_2007_to_2018Q4.csv.gz"
    SIM_SOURCE_SHA256 = var.sim_source_sha256
    SIM_CACHE         = "s3://${local.bucket}/simulator"
    SIM_T0            = var.sim_t0
  }

  # Size of each task: 6.5 vCPU and 13.5 GB in all (T42.8). The clock runs the monthly flow
  # in its own process, training included (E-056), so it has the most: in every session
  # the 4 vCPU and 8 GB the training was measured with (4 threads, D-205). A month that
  # retrains needs 3.7 GB, and with 1 vCPU the months of 2018 would not end within their
  # 2 hours (D-219, E-124, D-229).
  services = {
    api = {
      image   = local.images.serve
      command = ["python", "-m", "credit_risk.api"]
      cpu     = 512
      memory  = 1024
      role    = null
      env = merge(local.postgres, {
        MLFLOW_TRACKING_URI = local.url.mlflow
      })
      secrets = merge(local.postgres_password, {
        API_KEYS_PREDICT = aws_ssm_parameter.secret["api-keys-predict"].arn
        API_KEYS_ADMIN   = aws_ssm_parameter.secret["api-keys-admin"].arn
      })
      health = ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health/live')"]
    }
    mlflow = {
      image   = local.images.train
      command = ["python", "-m", "credit_risk.tracking", "server"]
      cpu     = 256
      memory  = 1024
      role    = "mlflow"
      env = merge(local.postgres, {
        # The artefacts of the models go to the folder of the session (D-194).
        MLFLOW_ARTIFACTS_DESTINATION = "${local.session_root}/mlflow"
        # Its own private name, the load balancer's checks (by address) and CloudFront.
        MLFLOW_SERVER_ALLOWED_HOSTS = join(",", [
          "localhost", "localhost:*", "mlflow.${local.domain}", "mlflow.${local.domain}:*",
          "10.40.*", aws_cloudfront_distribution.web["mlflow"].domain_name,
        ])
        # The browser comes through CloudFront: MLflow refuses a change (a POST, such as
        # the search of runs) from any other origin than localhost and these (E-133, D-238).
        MLFLOW_SERVER_CORS_ALLOWED_ORIGINS = "https://${aws_cloudfront_distribution.web["mlflow"].domain_name}"
      })
      secrets = local.postgres_password
      health  = ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')"]
    }
    prefect = {
      image   = local.images.train
      command = ["python", "-m", "credit_risk.flows", "server"]
      cpu     = 512
      memory  = 1024
      role    = null
      env = merge(local.postgres, {
        PREFECT_SERVER_ANALYTICS_ENABLED = "false"
        # The web interface calls the API from the browser, through CloudFront.
        PREFECT_UI_API_URL = "https://${aws_cloudfront_distribution.web["prefect"].domain_name}/api"
      })
      secrets = local.postgres_password
      health  = ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:4200/api/health')"]
    }
    worker = {
      image   = local.images.train
      command = ["python", "-m", "credit_risk.flows", "serve"]
      cpu     = 1024
      memory  = 2048
      role    = "worker"
      env     = merge(local.postgres, local.flow_files)
      secrets = merge(local.postgres_password, {
        API_ADMIN_KEY = aws_ssm_parameter.secret["api-admin-key"].arn
      })
      # Only its own file, written once its deployments exist: a slow Prefect server
      # must not get a working container killed (D-222, E-119).
      health = ["CMD", "python", "-c", "import pathlib, sys; sys.exit(not pathlib.Path('/tmp/credit-risk-ready').is_file())"]
    }
    clock = {
      image   = local.images.train
      command = ["python", "-m", "credit_risk.simulator.clock", "serve"]
      cpu     = 4096
      memory  = 8192
      role    = "clock"
      env     = merge(local.postgres, local.flow_files, local.world)
      secrets = merge(local.postgres_password, {
        API_PREDICT_KEY = aws_ssm_parameter.secret["api-predict-key"].arn
        API_ADMIN_KEY   = aws_ssm_parameter.secret["api-admin-key"].arn
      })
      # Only its own file, written once its deployments exist: a slow Prefect server
      # must not get a working container killed (D-222, E-119).
      health = ["CMD", "python", "-c", "import pathlib, sys; sys.exit(not pathlib.Path('/tmp/credit-risk-ready').is_file())"]
    }
    grafana = {
      image   = local.images.grafana
      command = null
      cpu     = 256
      memory  = 512
      role    = null
      env = {
        GF_SECURITY_ADMIN_USER                = "admin"
        GF_SERVER_ROOT_URL                    = "https://${aws_cloudfront_distribution.web["grafana"].domain_name}/"
        GF_AUTH_ANONYMOUS_ENABLED             = "false"
        GF_AUTH_DISABLE_LOGIN_FORM            = "false"
        GF_USERS_ALLOW_SIGN_UP                = "false"
        GF_ANALYTICS_REPORTING_ENABLED        = "false"
        GF_ANALYTICS_CHECK_FOR_UPDATES        = "false"
        GF_ANALYTICS_CHECK_FOR_PLUGIN_UPDATES = "false"
        GF_NEWS_NEWS_FEED_ENABLED             = "false"
        GF_PLUGINS_PREINSTALL_DISABLED        = "true"
        GRAFANA_DB_HOST                       = aws_db_instance.main.address
        # RDS refuses connections without TLS.
        GRAFANA_DB_SSLMODE = "require"
        GRAFANA_DB_NAME    = aws_db_instance.main.db_name
      }
      secrets = merge(var.telegram ? local.telegram_bot : {}, {
        GF_SECURITY_ADMIN_PASSWORD = aws_ssm_parameter.secret["grafana-admin-password"].arn
        GRAFANA_DB_PASSWORD        = aws_ssm_parameter.secret["grafana-db-password"].arn
      })
      # The image has no Python; wget is there, as in compose.
      health = ["CMD", "wget", "-q", "-O", "/dev/null", "http://localhost:3000/api/health"]
    }
  }

  # What the photo tasks need: the database, as the migrations reach it, and the folder of
  # the session (D-200, D-201).
  golden = merge(local.postgres, {
    DATA_LOCATION    = local.session_root
    POSTGRES_SSLMODE = "require"
  })

  # Tasks run once by the workflows, not services: the photo restored before anything
  # else, the migrations before any service starts (on top of the photo, D-203), the
  # replay of the world once everything runs, and in a session that builds the photo, the
  # task that lives the world month by month and saves its checkpoints and the photo.
  one_off = merge(
    {
      migrate = {
        image   = local.images.train
        command = ["python", "-m", "credit_risk.migrate"]
        cpu     = 512
        memory  = 1024
        role    = null
        env     = merge(local.postgres, { POSTGRES_SSLMODE = "require" })
        secrets = merge(local.postgres_password, {
          GRAFANA_DB_PASSWORD = aws_ssm_parameter.secret["grafana-db-password"].arn
        })
        health = null
      }
      # Waits for the run to end and fails unless it completed (E-079), within its limit.
      replay = {
        image = local.images.train
        command = [
          "prefect", "deployment", "run", "replay/replay", "--param", "until=${var.replay_to}",
          "--watch", "--watch-timeout", tostring(var.replay_minutes * 60),
        ]
        cpu     = 256
        memory  = 512
        role    = null
        env     = { PREFECT_API_URL = local.url.prefect }
        secrets = {}
        health  = null
      }
    },
    local.restoring ? {
      restore = {
        image   = local.images.train
        command = ["python", "-m", "credit_risk.simulator.golden", "restore", "--version", var.photo_version]
        cpu     = 1024
        memory  = 2048
        role    = "restore"
        env     = local.golden
        secrets = local.postgres_password
        health  = null
      }
    } : {},
    # 1 vCPU and 2 GB for all of the build: the photos (pg_dump and its compression)
    # need them, and the whole system waits while one is taken (D-214).
    local.building ? {
      build = {
        image   = local.images.train
        command = ["python", "-m", "credit_risk.simulator.build", "--version", var.save_version, "--final", var.replay_to]
        cpu     = 1024
        memory  = 2048
        role    = "build"
        env = merge(local.golden, {
          # The share of its storage the databases may fill (T46.10), the commit the
          # photo is made with (D-203), the checkpoint it resumes from (D-220), where it
          # asks for each month and where an empty clock starts.
          DB_STORAGE_GB      = tostring(aws_db_instance.main.allocated_storage)
          CREDIT_RISK_COMMIT = trimprefix(var.image_tag, "sha-")
          RESUMED_FROM       = var.photo_version
          PREFECT_API_URL    = local.url.prefect
          SIM_T0             = var.sim_t0
        })
        secrets = local.postgres_password
        health  = null
      }
    } : {},
  )

  tasks = merge(local.services, local.one_off)
}

resource "aws_ecs_cluster" "main" {
  name = local.project

  # Container Insights costs per metric; the logs and the load balancer's checks are enough
  # for a session of hours.
  setting {
    name  = "containerInsights"
    value = "disabled"
  }
}

# The logs of every task, made by Terraform so that a destroy deletes them (T42.9), kept 7
# days. No key of our own: one in KMS costs 1 USD a month (D-184).
#trivy:ignore:AVD-AWS-0017
resource "aws_cloudwatch_log_group" "task" {
  for_each = local.tasks

  name              = "/${local.project}/${each.key}"
  retention_in_days = 7
}

resource "aws_ecs_task_definition" "task" {
  for_each = local.tasks

  family                   = "${local.project}-${each.key}"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = each.value.cpu
  memory                   = each.value.memory
  execution_role_arn       = aws_iam_role.execution.arn
  task_role_arn            = each.value.role == null ? null : aws_iam_role.task[each.value.role].arn

  runtime_platform {
    operating_system_family = "LINUX"
    cpu_architecture        = "X86_64"
  }

  container_definitions = jsonencode([merge(
    {
      name      = each.key
      image     = each.value.image
      essential = true
      environment = [
        for name in sort(keys(each.value.env)) : { name = name, value = each.value.env[name] }
      ]
      # References to Parameter Store and Secrets Manager, never the values (T42.3).
      secrets = [
        for name in sort(keys(each.value.secrets)) : { name = name, valueFrom = each.value.secrets[name] }
      ]
      portMappings = contains(keys(local.web), each.key) ? [
        { containerPort = local.web[each.key].port, protocol = "tcp" }
      ] : []
      logConfiguration = {
        logDriver = "awslogs"
        options = {
          awslogs-group         = aws_cloudwatch_log_group.task[each.key].name
          awslogs-region        = local.region
          awslogs-stream-prefix = each.key
        }
      }
    },
    each.value.command == null ? {} : { command = each.value.command },
    each.value.health == null ? {} : {
      healthCheck = {
        command     = each.value.health
        interval    = 15
        timeout     = 10
        retries     = 10
        startPeriod = 60
      }
    },
  )])
}

# The private names (D-196): a private zone of Route 53 that Cloud Map keeps, TTL 10 s, so
# a task that is replaced is found again within seconds.
resource "aws_service_discovery_private_dns_namespace" "main" {
  name = local.domain
  vpc  = aws_vpc.main.id
}

resource "aws_service_discovery_service" "service" {
  for_each = local.services

  name          = each.key
  force_destroy = true

  dns_config {
    namespace_id   = aws_service_discovery_private_dns_namespace.main.id
    routing_policy = "MULTIVALUE"

    dns_records {
      type = "A"
      ttl  = 10
    }
  }
}

resource "aws_ecs_service" "service" {
  for_each = local.services

  name            = each.key
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.task[each.key].arn
  launch_type     = "FARGATE"
  # One copy, or none while the database is migrated; never more, no autoscaling (T42.8).
  desired_count  = var.services_running ? 1 : 0
  propagate_tags = "SERVICE"

  network_configuration {
    subnets          = aws_subnet.app[*].id
    security_groups  = [aws_security_group.app.id]
    assign_public_ip = false
  }

  service_registries {
    registry_arn = aws_service_discovery_service.service[each.key].arn
  }

  dynamic "load_balancer" {
    for_each = contains(keys(local.web), each.key) ? [each.key] : []
    content {
      target_group_arn = aws_lb_target_group.web[load_balancer.value].arn
      container_name   = load_balancer.value
      container_port   = local.web[load_balancer.value].port
    }
  }

  # Behind the load balancer, a new task has 5 minutes to start before a failed health
  # check counts against it: without it, the API was killed while it still loaded its
  # models, again and again (E-101).
  health_check_grace_period_seconds = contains(keys(local.web), each.key) ? 300 : null

  # A task that keeps failing stops the deployment instead of restarting for ever: every
  # restart pulls its image again through the NAT (D-197).
  deployment_circuit_breaker {
    enable   = true
    rollback = false
  }

  # The workflow waits for the whole system with a time limit of its own (T43.3).
  wait_for_steady_state = false

  depends_on = [aws_lb_listener_rule.web, aws_scheduler_schedule.killswitch]
}
