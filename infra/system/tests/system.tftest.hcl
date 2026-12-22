# T42 and T45.1: what the system plans, checked without AWS (D-186 to D-197), approved by
# Juan on 2026-12-01. The provider is simulated: nothing is created and no credential is
# needed. The values below stand in for what AWS would answer.

mock_provider "aws" {
  mock_data "aws_caller_identity" {
    defaults = { account_id = "123456789012" }
  }
  mock_data "aws_s3_bucket" {
    defaults = {
      bucket = "credit-risk-data-123456789012"
      arn    = "arn:aws:s3:::credit-risk-data-123456789012"
    }
  }
  mock_data "aws_iam_policy" {
    defaults = { arn = "arn:aws:iam::123456789012:policy/credit-risk-bootstrap/credit-risk-workload-boundary" }
  }
  mock_data "aws_ec2_managed_prefix_list" {
    defaults = { id = "pl-4fa04526" }
  }
  mock_resource "aws_db_instance" {
    defaults = {
      address = "credit-risk.abc.eu-north-1.rds.amazonaws.com"
      master_user_secret = [{
        secret_arn    = "arn:aws:secretsmanager:eu-north-1:123456789012:secret:rds!db-1234-AbCdEf"
        kms_key_id    = "arn:aws:kms:eu-north-1:123456789012:key/1234"
        secret_status = "active"
      }]
    }
  }
  mock_resource "aws_iam_role" {
    defaults = { arn = "arn:aws:iam::123456789012:role/credit-risk/mocked" }
  }
  mock_resource "aws_lambda_function" {
    defaults = { arn = "arn:aws:lambda:eu-north-1:123456789012:function:credit-risk-killswitch" }
  }
  mock_resource "aws_ssm_parameter" {
    defaults = { arn = "arn:aws:ssm:eu-north-1:123456789012:parameter/credit-risk/mocked" }
  }
  mock_resource "aws_lb" {
    defaults = {
      arn      = "arn:aws:elasticloadbalancing:eu-north-1:123456789012:loadbalancer/app/credit-risk/50dc6c495c0c9188"
      dns_name = "internal-credit-risk-1234.eu-north-1.elb.amazonaws.com"
    }
  }
  mock_resource "aws_lb_listener" {
    defaults = { arn = "arn:aws:elasticloadbalancing:eu-north-1:123456789012:listener/app/credit-risk/50dc6c495c0c9188/f2f7dc8efc522ab2" }
  }
  mock_resource "aws_lb_target_group" {
    defaults = { arn = "arn:aws:elasticloadbalancing:eu-north-1:123456789012:targetgroup/credit-risk/73e2d6bc24d8a067" }
  }
  mock_resource "aws_cloudwatch_metric_alarm" {
    defaults = { arn = "arn:aws:cloudwatch:eu-north-1:123456789012:alarm:credit-risk-nat-traffic" }
  }
  mock_resource "aws_cloudwatch_log_group" {
    defaults = { arn = "arn:aws:logs:eu-north-1:123456789012:log-group:/credit-risk/mocked" }
  }
  mock_resource "aws_ecs_task_definition" {
    defaults = { arn = "arn:aws:ecs:eu-north-1:123456789012:task-definition/credit-risk-mocked:1" }
  }
  mock_resource "aws_ecs_cluster" {
    defaults = { arn = "arn:aws:ecs:eu-north-1:123456789012:cluster/credit-risk", id = "arn:aws:ecs:eu-north-1:123456789012:cluster/credit-risk" }
  }
  mock_resource "aws_service_discovery_service" {
    defaults = { arn = "arn:aws:servicediscovery:eu-north-1:123456789012:service/srv-mocked" }
  }
  mock_resource "aws_cloudfront_distribution" {
    defaults = { domain_name = "d111111abcdef8.cloudfront.net" }
  }
}

# An address for each function, or the two passwords would look the same (T42.2).
override_resource {
  target = aws_cloudfront_function.password["web-password"]
  values = { arn = "arn:aws:cloudfront::123456789012:function/credit-risk-web-password" }
}
override_resource {
  target = aws_cloudfront_function.password["demo-password"]
  values = { arn = "arn:aws:cloudfront::123456789012:function/credit-risk-demo-password" }
}

variables {
  session    = "gh-123456"
  expires_at = "2026-12-03T18:00:00Z"
  image_tag  = "sha-0123456789abcdef0123456789abcdef01234567"
}

# T42.1
run "the_tasks_are_private_behind_one_nat_and_the_database_has_no_way_out" {
  assert {
    condition     = alltrue([for subnet in aws_subnet.app : subnet.map_public_ip_on_launch == false])
    error_message = "The subnets of the tasks give no public address."
  }
  assert {
    condition = (
      length(aws_route_table.app.route) == 1
      && one(aws_route_table.app.route).cidr_block == "0.0.0.0/0"
      && one(aws_route_table.app.route).nat_gateway_id == aws_nat_gateway.main.id
    )
    error_message = "The tasks reach the internet only through the one NAT gateway."
  }
  assert {
    condition     = length(aws_route_table.db.route) == 0
    error_message = "The subnets of the database have no route out."
  }
  assert {
    condition = (
      aws_db_subnet_group.main.subnet_ids == toset(aws_subnet.db[*].id)
      && alltrue([for association in aws_route_table_association.db : association.route_table_id == aws_route_table.db.id])
    )
    error_message = "The database lives in the subnets with no way out."
  }
  assert {
    condition = (
      aws_vpc_endpoint.s3.vpc_endpoint_type == "Gateway"
      && aws_vpc_endpoint.s3.service_name == "com.amazonaws.eu-north-1.s3"
      && aws_vpc_endpoint.s3.route_table_ids == toset([aws_route_table.app.id])
    )
    error_message = "The tasks reach S3 through its free gateway endpoint, not the NAT."
  }
  assert {
    condition     = aws_nat_gateway.main.subnet_id == aws_subnet.public[0].id && aws_nat_gateway.main.allocation_id == aws_eip.nat.id
    error_message = "The NAT gateway sits in a public subnet with its one address."
  }
}

# T42.2
run "only_cloudfront_reaches_the_internal_load_balancer_over_https_and_every_service_asks_a_password" {
  assert {
    condition     = aws_lb.main.internal && aws_lb.main.drop_invalid_header_fields
    error_message = "The load balancer is internal."
  }
  assert {
    condition = (
      aws_vpc_security_group_ingress_rule.alb_from_cloudfront.prefix_list_id == "pl-4fa04526"
      && aws_vpc_security_group_ingress_rule.alb_from_cloudfront.from_port == 80
      && aws_vpc_security_group_ingress_rule.alb_from_cloudfront.to_port == 80
      && aws_vpc_security_group_ingress_rule.alb_from_cloudfront.cidr_ipv4 == null
    )
    error_message = "The load balancer accepts only CloudFront's addresses."
  }
  assert {
    condition = alltrue([
      for distribution in aws_cloudfront_distribution.web :
      one(distribution.default_cache_behavior).viewer_protocol_policy == "redirect-to-https"
      && one(distribution.origin).vpc_origin_config[0].vpc_origin_id == aws_cloudfront_vpc_origin.alb.id
    ])
    error_message = "Every distribution sends HTTP to HTTPS and reaches the load balancer through the VPC origin."
  }
  assert {
    condition = {
      for name, distribution in aws_cloudfront_distribution.web :
      name => [for f in one(distribution.default_cache_behavior).function_association : f.function_arn]
      } == {
      api     = ["arn:aws:cloudfront::123456789012:function/credit-risk-demo-password"]
      mlflow  = ["arn:aws:cloudfront::123456789012:function/credit-risk-web-password"]
      prefect = ["arn:aws:cloudfront::123456789012:function/credit-risk-web-password"]
      grafana = ["arn:aws:cloudfront::123456789012:function/credit-risk-web-password"]
    }
    error_message = "Every address asks for a password: MLflow, Prefect and Grafana share one; the live demo site, with the API, has its own (D-261)."
  }
  assert {
    condition = alltrue([
      for distribution in aws_cloudfront_distribution.web :
      alltrue([for f in one(distribution.default_cache_behavior).function_association : f.event_type == "viewer-request"])
    ])
    error_message = "The password is checked before any request goes on."
  }
  assert {
    condition = alltrue([
      for name, user in { "web-password" = "credit-risk", "demo-password" = "guest" } :
      strcontains(aws_cloudfront_function.password[name].code, sha256("Basic ${base64encode("${user}:${random_password.session[name].result}")}"))
      && !strcontains(aws_cloudfront_function.password[name].code, random_password.session[name].result)
    ])
    error_message = "Each function keeps only the hash of the header it expects, never the password."
  }
}

# T42.3
run "the_database_password_is_rds_own_and_no_task_holds_a_secret_in_clear" {
  assert {
    condition     = aws_db_instance.main.manage_master_user_password
    error_message = "RDS makes and keeps the master password."
  }
  assert {
    condition = alltrue(flatten([
      for definition in aws_ecs_task_definition.task : [
        for variable in jsondecode(definition.container_definitions)[0].environment : alltrue([
          for secret in random_password.session : !strcontains(variable.value, secret.result)
        ])
      ]
    ]))
    error_message = "No secret of the session is in the environment of a task."
  }
  assert {
    condition = alltrue(flatten([
      for definition in aws_ecs_task_definition.task : [
        for secret in jsondecode(definition.container_definitions)[0].secrets :
        startswith(secret.valueFrom, "arn:aws:ssm:") || startswith(secret.valueFrom, "arn:aws:secretsmanager:")
      ]
    ]))
    error_message = "Every secret of a task is a reference to Parameter Store or Secrets Manager."
  }
  assert {
    condition = alltrue([
      for name in ["POSTGRES_PASSWORD", "API_KEYS_PREDICT", "API_KEYS_ADMIN", "API_ADMIN_KEY", "API_PREDICT_KEY", "GRAFANA_DB_PASSWORD", "GF_SECURITY_ADMIN_PASSWORD"] :
      alltrue([
        for definition in aws_ecs_task_definition.task :
        !contains([for variable in jsondecode(definition.container_definitions)[0].environment : variable.name], name)
      ])
    ])
    error_message = "No password or key is passed as a plain variable."
  }
  assert {
    condition     = alltrue([for parameter in aws_ssm_parameter.secret : parameter.type == "SecureString"])
    error_message = "The secrets of the session are encrypted in Parameter Store."
  }
}

# T42.17
run "with_the_bot_only_grafana_gets_it_and_only_its_two_parameters_can_be_read" {
  variables {
    telegram = true
  }

  assert {
    condition = {
      for name, definition in aws_ecs_task_definition.task :
      name => {
        for secret in jsondecode(definition.container_definitions)[0].secrets :
        secret.name => secret.valueFrom if startswith(secret.name, "TELEGRAM_")
      } if length([for secret in jsondecode(definition.container_definitions)[0].secrets : 1 if startswith(secret.name, "TELEGRAM_")]) > 0
      } == {
      grafana = {
        TELEGRAM_BOT_TOKEN = "arn:aws:ssm:eu-north-1:123456789012:parameter/credit-risk-telegram/bot-token"
        TELEGRAM_CHAT_ID   = "arn:aws:ssm:eu-north-1:123456789012:parameter/credit-risk-telegram/chat-id"
      }
    }
    error_message = "Only Grafana gets the bot, as references to Parameter Store."
  }
  assert {
    condition = toset(flatten([for s in jsondecode(aws_iam_role_policy.execution.policy).Statement : s.Resource if s.Sid == "SecretsOfTheSession"])) == toset([
      "arn:aws:ssm:eu-north-1:123456789012:parameter/credit-risk/mocked",
      "arn:aws:ssm:eu-north-1:123456789012:parameter/credit-risk-telegram/bot-token",
      "arn:aws:ssm:eu-north-1:123456789012:parameter/credit-risk-telegram/chat-id",
    ])
    error_message = "What starts the tasks may read the secrets of the session and those two, and nothing else."
  }
}

# T42.17: without it, as every session until the bot exists, nothing names it.
run "without_the_bot_the_session_is_the_same_and_asks_for_nothing_more" {
  assert {
    condition = alltrue([
      for definition in aws_ecs_task_definition.task : !strcontains(definition.container_definitions, "TELEGRAM_")
    ])
    error_message = "A task that asks for a parameter that is missing would never start."
  }
  assert {
    condition     = !strcontains(aws_iam_role_policy.execution.policy, "credit-risk-telegram")
    error_message = "Without the bot there is nothing more to read."
  }
}

# T42.17
run "a_build_never_sends_its_old_months_to_the_phone" {
  command = plan

  variables {
    telegram     = true
    save_version = "v456"
    replay_to    = "2018-10"
  }

  expect_failures = [var.telegram]
}

# T42.4
run "six_services_on_fargate_x86_from_ghcr_with_the_tag_of_a_commit_and_a_private_name" {
  assert {
    condition     = toset(keys(aws_ecs_service.service)) == toset(["api", "mlflow", "prefect", "worker", "clock", "grafana"])
    error_message = "The six services of compose run in ECS."
  }
  assert {
    condition = alltrue([
      for definition in aws_ecs_task_definition.task :
      can(regex("^ghcr\\.io/juangarridogarcia/credit-risk-(serve|train|grafana):sha-0123456789abcdef0123456789abcdef01234567$", jsondecode(definition.container_definitions)[0].image))
    ])
    error_message = "Every task runs an image of GHCR tagged with the commit, never latest."
  }
  assert {
    condition = alltrue([
      for definition in aws_ecs_task_definition.task :
      definition.requires_compatibilities == toset(["FARGATE"])
      && one(definition.runtime_platform).cpu_architecture == "X86_64"
    ])
    error_message = "Every task is for normal Fargate on x86 (D-192)."
  }
  assert {
    condition     = alltrue([for service in aws_ecs_service.service : service.launch_type == "FARGATE" && try(length(service.capacity_provider_strategy), 0) == 0])
    error_message = "Every service runs on normal Fargate, not Spot."
  }
  assert {
    condition = alltrue([
      for name, service in aws_ecs_service.service :
      one(service.service_registries).registry_arn == aws_service_discovery_service.service[name].arn
    ])
    error_message = "Every service has its private name in Cloud Map."
  }
  assert {
    condition = (
      aws_service_discovery_private_dns_namespace.main.name == "credit-risk.local"
      && alltrue([for s in aws_service_discovery_service.service : one(one(s.dns_config).dns_records).ttl == 10])
    )
    error_message = "The private names are <service>.credit-risk.local, with a TTL of 10 seconds (D-196)."
  }
}

run "an_image_tag_that_is_not_a_commit_is_refused" {
  command = plan

  variables {
    image_tag = "latest"
  }

  expect_failures = [var.image_tag]
}

# T42.5
run "every_role_carries_the_boundary_and_each_task_has_only_its_own_permissions" {
  assert {
    condition = alltrue([
      for role in concat(
        [aws_iam_role.execution, aws_iam_role.killswitch, aws_iam_role.scheduler],
        values(aws_iam_role.task),
      ) :
      role.permissions_boundary == "arn:aws:iam::123456789012:policy/credit-risk-bootstrap/credit-risk-workload-boundary"
      && role.path == "/credit-risk/"
    ])
    error_message = "Every role of the system lives under credit-risk/ and carries the boundary of the base."
  }
  assert {
    condition = {
      for name, definition in aws_ecs_task_definition.task : name => definition.task_role_arn != null
      } == {
      api     = false, mlflow = true, prefect = false, worker = true, clock = true, grafana = false,
      migrate = false, replay = false,
    }
    error_message = "Only MLflow, the worker and the clock have a role of their own."
  }
  assert {
    condition = alltrue(flatten([
      for policy in aws_iam_role_policy.task : [
        for statement in jsondecode(policy.policy).Statement : [
          for resource in flatten([statement.Resource]) :
          resource == "arn:aws:s3:::credit-risk-data-123456789012"
          || startswith(resource, "arn:aws:s3:::credit-risk-data-123456789012/sessions/gh-123456/")
          || contains(["arn:aws:s3:::credit-risk-data-123456789012/raw/*", "arn:aws:s3:::credit-risk-data-123456789012/simulator/*"], resource)
        ]
      ]
    ]))
    error_message = "The tasks reach only the data bucket: their session, the source and its prepared copy."
  }
  assert {
    condition = alltrue([
      for statement in jsondecode(aws_iam_role_policy.task["mlflow"].policy).Statement :
      alltrue([for resource in flatten([statement.Resource]) : resource == "arn:aws:s3:::credit-risk-data-123456789012" || startswith(resource, "arn:aws:s3:::credit-risk-data-123456789012/sessions/gh-123456/mlflow/")])
    ])
    error_message = "MLflow reaches only the artefacts of its session."
  }
  assert {
    condition = !anytrue(flatten([
      for policy in aws_iam_role_policy.task : [
        for statement in jsondecode(policy.policy).Statement :
        contains(flatten([statement.Action]), "s3:PutObject") && contains(flatten([statement.Resource]), "arn:aws:s3:::credit-risk-data-123456789012/raw/*")
      ]
    ]))
    error_message = "No task can change the source of the world."
  }
}

# T42.14 (its part in Terraform; compose and the variables are in tests/unit/test_infra.py)
run "only_the_clock_reaches_the_source_of_the_world" {
  assert {
    condition = toset([
      for name, policy in aws_iam_role_policy.task : name
      if anytrue([
        for statement in jsondecode(policy.policy).Statement :
        anytrue([for resource in flatten([statement.Resource]) : strcontains(resource, "/raw/") || strcontains(resource, "/simulator/")])
      ])
    ]) == toset(["clock"])
    error_message = "Only the clock, the simulated world, reaches the source and its prepared copy (D-043)."
  }
  assert {
    condition = {
      for name, statement in { for s in jsondecode(aws_iam_role_policy.task["worker"].policy).Statement : s.Sid => s } :
      name => flatten([statement.Resource])
      } == {
      List   = ["arn:aws:s3:::credit-risk-data-123456789012"]
      Read   = ["arn:aws:s3:::credit-risk-data-123456789012/sessions/gh-123456/*"]
      Write  = ["arn:aws:s3:::credit-risk-data-123456789012/sessions/gh-123456/*"]
      Delete = ["arn:aws:s3:::credit-risk-data-123456789012/sessions/gh-123456/*"]
    }
    error_message = "The worker, the system, reads and writes only the files of its session (D-224)."
  }
  assert {
    condition = (
      aws_ecs_task_definition.task["worker"].task_role_arn == aws_iam_role.task["worker"].arn
      && aws_ecs_task_definition.task["clock"].task_role_arn == aws_iam_role.task["clock"].arn
    )
    error_message = "The worker and the clock each run with a role of their own."
  }
}

# T42.6
run "nothing_of_the_system_is_public_but_cloudfront" {
  assert {
    condition     = alltrue([for service in aws_ecs_service.service : one(service.network_configuration).assign_public_ip == false])
    error_message = "No task gets a public address."
  }
  assert {
    condition     = alltrue([for service in aws_ecs_service.service : toset(one(service.network_configuration).subnets) == toset(aws_subnet.app[*].id)])
    error_message = "Every task runs in the private subnets."
  }
  assert {
    condition     = aws_db_instance.main.publicly_accessible == false && aws_db_instance.main.storage_encrypted
    error_message = "The database is not public, and is encrypted."
  }
  assert {
    condition     = alltrue([for subnet in aws_subnet.public : subnet.map_public_ip_on_launch == false])
    error_message = "Not even the public subnets give an address by themselves."
  }
  assert {
    condition     = aws_vpc_security_group_ingress_rule.db_from_app.referenced_security_group_id == aws_security_group.app.id
    error_message = "The database answers only the tasks."
  }
}

# T42.8 (with tests/unit/test_infra.py, which keeps the list of the types of resource)
run "what_costs_money_has_a_fixed_size" {
  assert {
    condition = (
      aws_db_instance.main.instance_class == "db.t4g.micro"
      && aws_db_instance.main.multi_az == false
      && aws_db_instance.main.allocated_storage == 20
      && aws_db_instance.main.max_allocated_storage == 0
      && aws_db_instance.main.storage_type == "gp3"
      && aws_db_instance.main.performance_insights_enabled == false
      && aws_db_instance.main.monitoring_interval == 0
    )
    error_message = "A demo from T0 has one micro database in one zone, 20 GB that never grow (a t4g.large only to build the photo or start from it, D-215, D-223)."
  }
  assert {
    condition     = alltrue([for service in aws_ecs_service.service : service.desired_count == 1])
    error_message = "One copy of each service."
  }
  assert {
    condition = (
      sum([for name in keys(aws_ecs_service.service) : tonumber(aws_ecs_task_definition.task[name].cpu)]) == 6656
      && sum([for name in keys(aws_ecs_service.service) : tonumber(aws_ecs_task_definition.task[name].memory)]) == 13824
    )
    error_message = "The services use 6.5 vCPU and 13.5 GB in all, the size the cost of a demo was reckoned with (D-229)."
  }
  assert {
    condition     = tonumber(aws_ecs_task_definition.task["clock"].cpu) == 4096 && tonumber(aws_ecs_task_definition.task["clock"].memory) == 8192
    error_message = "The clock of a demo trains with 4 vCPU and 8 GB, as a build (D-229, E-124)."
  }
  assert {
    condition     = alltrue([for group in concat(values(aws_cloudwatch_log_group.task), [aws_cloudwatch_log_group.killswitch]) : group.retention_in_days == 7])
    error_message = "The logs are kept 7 days."
  }
  assert {
    condition     = aws_lambda_function.killswitch.memory_size == 128 && coalesce(aws_lambda_function.killswitch.reserved_concurrent_executions, -1) == -1
    error_message = "The kill switch is the smallest function, and reserves no concurrency (E-097)."
  }
  assert {
    condition     = aws_cloudfront_distribution.web["api"].price_class == "PriceClass_100"
    error_message = "CloudFront serves from its cheapest edges."
  }
  assert {
    condition     = one(aws_ecs_cluster.main.setting).name == "containerInsights" && one(aws_ecs_cluster.main.setting).value == "disabled"
    error_message = "No Container Insights."
  }
}

run "while_the_database_is_migrated_no_service_runs" {
  variables {
    services_running = false
  }

  assert {
    condition     = alltrue([for service in aws_ecs_service.service : service.desired_count == 0])
    error_message = "The first apply starts no service."
  }
}

# T42.9
run "everything_is_destroyed_without_a_hand_and_leaves_nothing_behind" {
  assert {
    condition = (
      aws_db_instance.main.deletion_protection == false
      && aws_db_instance.main.skip_final_snapshot
      && aws_db_instance.main.backup_retention_period == 0
      && aws_db_instance.main.delete_automated_backups
    )
    error_message = "The database is deleted with no snapshot and no backup kept."
  }
  assert {
    condition     = aws_lb.main.enable_deletion_protection == false
    error_message = "The load balancer can be deleted."
  }
  assert {
    condition     = toset(keys(aws_cloudwatch_log_group.task)) == toset(keys(aws_ecs_task_definition.task))
    error_message = "Terraform makes the log group of every task, so a destroy deletes it (ECS would leave its own)."
  }
  assert {
    condition = alltrue([
      for name, definition in aws_ecs_task_definition.task :
      jsondecode(definition.container_definitions)[0].logConfiguration.options["awslogs-group"] == aws_cloudwatch_log_group.task[name].name
      && !contains(keys(jsondecode(definition.container_definitions)[0].logConfiguration.options), "awslogs-create-group")
    ])
    error_message = "Every task logs to the group Terraform made."
  }
  assert {
    condition     = alltrue([for s in aws_service_discovery_service.service : s.force_destroy])
    error_message = "The private names are deleted even with tasks registered."
  }
  assert {
    condition     = alltrue([for name, definition in aws_ecs_task_definition.task : contains(flatten([for variable in jsondecode(definition.container_definitions)[0].environment : variable.value]), "s3://credit-risk-data-123456789012/sessions/gh-123456") if contains(["worker", "clock"], name)])
    error_message = "The files of the session go under sessions/, which expire by themselves (infra/data)."
  }
}

# T42.10
run "the_services_behind_the_load_balancer_have_five_minutes_to_start" {
  assert {
    condition = alltrue([
      for name, service in aws_ecs_service.service :
      coalesce(service.health_check_grace_period_seconds, -1) == (contains(["api", "mlflow", "prefect", "grafana"], name) ? 300 : -1)
    ])
    error_message = "The four services behind the load balancer have 300 s before a failed health check counts (E-101); the others have none."
  }
}

# T45.1
run "the_kill_switch_runs_at_the_end_or_on_heavy_traffic_and_stops_only_the_system" {
  assert {
    condition = (
      aws_scheduler_schedule.killswitch.schedule_expression == "at(2026-12-03T18:00:00)"
      && aws_scheduler_schedule.killswitch.schedule_expression_timezone == "UTC"
      && one(aws_scheduler_schedule.killswitch.flexible_time_window).mode == "OFF"
    )
    error_message = "The schedule runs exactly when the session ends (E-099)."
  }
  assert {
    condition = (
      aws_cloudwatch_metric_alarm.nat_traffic.threshold == 10737418240
      && aws_cloudwatch_metric_alarm.nat_traffic.comparison_operator == "GreaterThanThreshold"
      && [for q in aws_cloudwatch_metric_alarm.nat_traffic.metric_query : one(q.metric).period if try(length(q.metric), 0) > 0] == [3600, 3600]
    )
    error_message = "The alarm fires above 10 GB through the NAT in an hour."
  }
  assert {
    condition = (
      one(aws_scheduler_schedule.killswitch.target).arn == aws_lambda_function.killswitch.arn
      && aws_cloudwatch_metric_alarm.nat_traffic.alarm_actions == toset([aws_lambda_function.killswitch.arn])
      && aws_lambda_permission.alarm.source_arn == aws_cloudwatch_metric_alarm.nat_traffic.arn
    )
    error_message = "The schedule and the alarm call the same function."
  }
  assert {
    condition = alltrue([
      for statement in jsondecode(aws_iam_role_policy.killswitch.policy).Statement :
      statement.Sid != "StopOnlyTheSystem" || statement.Condition.StringEquals["aws:ResourceTag/Stack"] == "system"
    ])
    error_message = "The function may stop or delete only what carries the tag of the system."
  }
  assert {
    condition = !anytrue(flatten([
      for statement in jsondecode(aws_iam_role_policy.killswitch.policy).Statement : [
        for action in flatten([statement.Action]) : startswith(action, "s3:") || startswith(action, "iam:") || startswith(action, "budgets:")
      ]
    ]))
    error_message = "The function can never touch the data bucket or the base."
  }
}

run "an_end_that_is_not_a_utc_time_is_refused" {
  command = plan

  variables {
    expires_at = "in 4 hours"
  }

  expect_failures = [var.expires_at]
}

# T46.4 (its part in Terraform): the photo is read only by the task that restores it and
# written only by the task that builds it; no service ever reaches golden/ (D-201, D-214).
run "a_session_from_a_photo_restores_it_with_a_role_that_only_reads_it" {
  variables {
    photo_version = "v123"
  }

  assert {
    condition     = toset(keys(aws_ecs_task_definition.task)) == toset(["api", "mlflow", "prefect", "worker", "clock", "grafana", "migrate", "replay", "restore"])
    error_message = "A session from a photo has the task that restores it, and none that saves one."
  }
  assert {
    condition     = jsondecode(aws_ecs_task_definition.task["restore"].container_definitions)[0].command == ["python", "-m", "credit_risk.simulator.golden", "restore", "--version", "v123"]
    error_message = "The restore task restores the photo it was given."
  }
  assert {
    condition = {
      for name, statement in { for s in jsondecode(aws_iam_role_policy.task["restore"].policy).Statement : s.Sid => s } :
      name => flatten([statement.Resource])
      } == {
      List   = ["arn:aws:s3:::credit-risk-data-123456789012"]
      Read   = ["arn:aws:s3:::credit-risk-data-123456789012/golden/v123/*", "arn:aws:s3:::credit-risk-data-123456789012/sessions/gh-123456/*"]
      Write  = ["arn:aws:s3:::credit-risk-data-123456789012/sessions/gh-123456/*"]
      Delete = ["arn:aws:s3:::credit-risk-data-123456789012/sessions/gh-123456/*"]
    }
    error_message = "The restore task reads the photo it was given and writes only the folder of its session."
  }
  assert {
    condition = alltrue(flatten([
      for name in ["worker", "clock", "mlflow"] : [
        for statement in jsondecode(aws_iam_role_policy.task[name].policy).Statement : [
          for resource in flatten([statement.Resource]) : !strcontains(resource, "/golden/") && !strcontains(resource, "/checkpoints/")
        ]
      ]
    ]))
    error_message = "No service reaches a photo or a checkpoint."
  }
  assert {
    condition = {
      for name, definition in aws_ecs_task_definition.task : name => definition.task_role_arn != null
      } == {
      api     = false, mlflow = true, prefect = false, worker = true, clock = true, grafana = false,
      migrate = false, replay = false, restore = true,
    }
    error_message = "Of the one-off tasks, only the restore has a role of its own."
  }
  assert {
    condition     = tonumber(aws_ecs_task_definition.task["clock"].cpu) == 4096 && tonumber(aws_ecs_task_definition.task["clock"].memory) == 8192
    error_message = "A demo from the photo has the clock of a build, 4 vCPU and 8 GB, so that it can retrain (D-229, E-124)."
  }
  assert {
    condition     = aws_db_instance.main.instance_class == "db.t4g.large"
    error_message = "A demo from the photo has the database of a build, which holds its 12 GB (D-223, E-119, E-120)."
  }
}

# A build that resumes restores the checkpoint it was given, from checkpoints/ (D-220).
run "a_build_that_resumes_restores_its_checkpoint_with_a_role_that_only_reads_it" {
  variables {
    photo_version = "v455/2016-07"
    save_version  = "v456"
    replay_to     = "2018-10"
  }

  assert {
    condition     = jsondecode(aws_ecs_task_definition.task["restore"].container_definitions)[0].command == ["python", "-m", "credit_risk.simulator.golden", "restore", "--version", "v455/2016-07"]
    error_message = "The restore task restores the checkpoint it was given."
  }
  assert {
    condition = (
      flatten([for s in jsondecode(aws_iam_role_policy.task["restore"].policy).Statement : s.Resource if s.Sid == "Read"])
      == ["arn:aws:s3:::credit-risk-data-123456789012/checkpoints/v455/2016-07/*", "arn:aws:s3:::credit-risk-data-123456789012/sessions/gh-123456/*"]
    )
    error_message = "The restore task reads only the checkpoint it was given, and its session."
  }
  assert {
    condition     = contains(jsondecode(aws_ecs_task_definition.task["build"].container_definitions)[0].environment, { name = "RESUMED_FROM", value = "v455/2016-07" })
    error_message = "The build knows the checkpoint it resumes from, and writes it in its manifests (D-220)."
  }
}

# T46.4, T42.5 and T42.8 for the session that builds the photo (D-214, D-215).
run "a_build_writes_only_its_own_checkpoints_and_photo_and_deletes_nothing" {
  variables {
    save_version = "v456"
    replay_to    = "2018-10"
  }

  assert {
    condition     = toset(keys(aws_ecs_task_definition.task)) == toset(["api", "mlflow", "prefect", "worker", "clock", "grafana", "migrate", "replay", "build"])
    error_message = "A build from T0 has the task build, and none that restores or saves on its own."
  }
  assert {
    condition = {
      for name, statement in { for s in jsondecode(aws_iam_role_policy.task["build"].policy).Statement : s.Sid => s } :
      name => flatten([statement.Resource])
      } == {
      List  = ["arn:aws:s3:::credit-risk-data-123456789012"]
      Read  = ["arn:aws:s3:::credit-risk-data-123456789012/sessions/gh-123456/*", "arn:aws:s3:::credit-risk-data-123456789012/checkpoints/v456/*", "arn:aws:s3:::credit-risk-data-123456789012/golden/v456/*"]
      Write = ["arn:aws:s3:::credit-risk-data-123456789012/checkpoints/v456/*", "arn:aws:s3:::credit-risk-data-123456789012/golden/v456/*"]
    }
    error_message = "The build reads its session and writes only its own checkpoints and photo; it has no statement that deletes (T46.3)."
  }
  assert {
    condition = !anytrue([
      for statement in jsondecode(aws_iam_role_policy.task["build"].policy).Statement :
      anytrue([for action in flatten([statement.Action]) : !contains(["s3:ListBucket", "s3:GetObject", "s3:PutObject", "s3:AbortMultipartUpload", "s3:ListMultipartUploadParts"], action)])
    ])
    error_message = "The build may not delete, nor touch ECS, IAM or anything but its files."
  }
  assert {
    condition = jsondecode(aws_ecs_task_definition.task["build"].container_definitions)[0].command == [
      "python", "-m", "credit_risk.simulator.build", "--version", "v456", "--final", "2018-10",
    ]
    error_message = "The build builds the photo of its run up to the last month asked."
  }
  assert {
    condition = alltrue([
      for variable in [
        { name = "DB_STORAGE_GB", value = "20" },
        { name = "CREDIT_RISK_COMMIT", value = "0123456789abcdef0123456789abcdef01234567" },
        { name = "DATA_LOCATION", value = "s3://credit-risk-data-123456789012/sessions/gh-123456" },
        { name = "PREFECT_API_URL", value = "http://prefect.credit-risk.local:4200/api" },
        { name = "SIM_T0", value = "2014-01" },
        { name = "RESUMED_FROM", value = "" },
      ] : contains(jsondecode(aws_ecs_task_definition.task["build"].container_definitions)[0].environment, variable)
    ])
    error_message = "The build knows the storage of the database (T46.10), the commit of its images, its session, the Prefect server, T0 and that it starts from T0."
  }
  assert {
    condition     = tonumber(aws_ecs_task_definition.task["build"].cpu) == 1024 && tonumber(aws_ecs_task_definition.task["build"].memory) == 2048
    error_message = "The build has 1 vCPU and 2 GB, what a photo needs (D-214)."
  }
  assert {
    condition     = tonumber(aws_ecs_task_definition.task["clock"].cpu) == 4096 && tonumber(aws_ecs_task_definition.task["clock"].memory) == 8192
    error_message = "While a photo is built the clock trains with 4 vCPU and 8 GB, as measured (D-205)."
  }
  assert {
    condition = (
      aws_db_instance.main.instance_class == "db.t4g.large"
      && aws_db_instance.main.allocated_storage == 20
      && aws_db_instance.main.max_allocated_storage == 0
    )
    error_message = "While a photo is built the database is a t4g.large, with the same 20 GB (D-215)."
  }
  assert {
    condition = (
      sum([for name in concat(keys(aws_ecs_service.service), ["build"]) : tonumber(aws_ecs_task_definition.task[name].cpu)]) == 7680
      && sum([for name in concat(keys(aws_ecs_service.service), ["build"]) : tonumber(aws_ecs_task_definition.task[name].memory)]) == 15872
    )
    error_message = "A build runs 7.5 vCPU and 15.5 GB of Fargate at once, the size its cost was reckoned with."
  }
}

run "a_version_that_is_not_v_and_a_run_id_is_refused" {
  command = plan

  variables {
    photo_version = "../raw"
    save_version  = "current"
  }

  expect_failures = [var.photo_version, var.save_version]
}

# The names of the chunks of before (D-206) are names no more, and a build is never named
# as a checkpoint (T46.16).
run "a_chunk_or_a_checkpoint_is_not_the_name_of_a_build" {
  command = plan

  variables {
    photo_version = "v455-1"
    save_version  = "v456/2016-07"
  }

  expect_failures = [var.photo_version, var.save_version]
}

run "a_replay_without_a_limit_is_refused" {
  command = plan

  variables {
    replay_to      = "2018-13"
    replay_minutes = 600
  }

  expect_failures = [var.replay_to, var.replay_minutes]
}

# T46.11 (its part in Terraform): what a session runs at once fits in what the workflow
# checks the account may run on Fargate before creating anything (ci.aws NEEDED_VCPU).
run "a_demo_runs_at_most_8_vcpu_at_once" {
  variables {
    photo_version = "v123"
  }

  assert {
    condition = (
      sum([for name in keys(aws_ecs_service.service) : tonumber(aws_ecs_task_definition.task[name].cpu)])
      + max([for name in keys(local.one_off) : tonumber(aws_ecs_task_definition.task[name].cpu)]...)
    ) <= 8192
    error_message = "A demo runs its services, with the clock of 4 vCPU, and its biggest one-off task within 8 vCPU (D-229)."
  }
}

run "a_build_runs_at_most_8_vcpu_at_once" {
  variables {
    photo_version = "v455/2016-07"
    save_version  = "v456"
  }

  assert {
    condition = (
      sum([for name in keys(aws_ecs_service.service) : tonumber(aws_ecs_task_definition.task[name].cpu)])
      + max([for name in keys(local.one_off) : tonumber(aws_ecs_task_definition.task[name].cpu)]...)
    ) <= 8192
    error_message = "A build runs its services, with the clock of a build, and its biggest one-off task (the build) within 8 vCPU."
  }
}
