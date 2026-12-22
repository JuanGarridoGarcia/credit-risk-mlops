output "urls" {
  description = "The addresses of the services, HTTPS through CloudFront (D-188)."
  value       = { for name, distribution in aws_cloudfront_distribution.web : name => "https://${distribution.domain_name}" }
}

output "cluster" {
  description = "The ECS cluster, for the one-off tasks of the workflows."
  value       = aws_ecs_cluster.main.name
}

output "one_off_tasks" {
  description = "Task definitions run once by the workflows: the restore, the migrations, the replay of a demo, the build of the photo."
  value       = { for name in keys(local.one_off) : name => aws_ecs_task_definition.task[name].arn }
}

output "network" {
  description = "Where a one-off task runs: the private subnets and the group of the tasks."
  value = {
    subnets         = aws_subnet.app[*].id
    security_groups = [aws_security_group.app.id]
  }
}

output "services" {
  description = "The services of the system, for the workflow that waits for them."
  value       = [for service in aws_ecs_service.service : service.name]
}

output "web_user" {
  description = "User of the password in front of MLflow, Prefect and Grafana; the password is in Parameter Store, /credit-risk/web-password."
  value       = var.web_user
}

output "demo_user" {
  description = "User of the password in front of the live demo site; the password is in Parameter Store, /credit-risk/demo-password."
  value       = var.demo_user
}

output "killswitch_at" {
  description = "When the kill switch runs if the session is still on (UTC)."
  value       = local.killswitch_at
}

# What the session asked for, as Terraform received it: the workflow compares it with what
# it set before anything runs, so a session built from the wrong values stops (E-106).
output "asked" {
  description = "The variables of the session as Terraform received them (T43.15)."
  value = {
    session        = var.session
    expires_at     = var.expires_at
    image_tag      = var.image_tag
    photo_version  = var.photo_version
    save_version   = var.save_version
    replay_to      = var.replay_to
    replay_minutes = tostring(var.replay_minutes)
    telegram       = tostring(var.telegram)
  }
}
