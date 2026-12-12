output "bucket" {
  description = "The data bucket: the source of the simulated world, its prepared copy and the files of each session (D-189)."
  value       = aws_s3_bucket.data.bucket
}

output "session_days" {
  description = "Days the files of a session are kept (T42.9)."
  value       = local.session_days
}

output "checkpoint_days" {
  description = "Days the checkpoints of a build are kept (D-217, T46.17)."
  value       = local.checkpoint_days
}
