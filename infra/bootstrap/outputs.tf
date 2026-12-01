output "region" {
  description = "The only region of the project (D-180)."
  value       = local.region
}

output "state_bucket" {
  description = "Bucket of every Terraform state of the project (D-183)."
  value       = aws_s3_bucket.state.bucket
}

output "plan_role_arn" {
  description = "Role of the read-only plans of pull requests and of the drift check (D-181)."
  value       = aws_iam_role.plan.arn
}

output "apply_role_arn" {
  description = "Role that creates and destroys the system, from main only (D-181)."
  value       = aws_iam_role.apply.arn
}
