# Postgres in RDS (D-186, D-187): the same major version as compose, the smallest
# instance, one zone, nothing kept after it is deleted (T42.9). Its master password is made
# and kept by RDS in Secrets Manager; it never passes through Terraform (D-190).

resource "aws_db_subnet_group" "main" {
  name       = local.project
  subnet_ids = aws_subnet.db[*].id
}

# No backups: a session is rebuilt from nothing (or from the reference state, D-191), and
# kept backups survive the instance and cost (T42.9). No deletion protection, so a destroy
# never needs a hand. No IAM login: the tasks use the password of Secrets Manager. No
# Performance Insights: it costs and nobody would look at it within a session.
#trivy:ignore:AVD-AWS-0077
#trivy:ignore:AVD-AWS-0176
#trivy:ignore:AVD-AWS-0177
#trivy:ignore:AVD-AWS-0133
resource "aws_db_instance" "main" {
  identifier     = local.project
  engine         = "postgres"
  engine_version = "18"
  instance_class = "db.t4g.micro"

  allocated_storage     = 20
  max_allocated_storage = 0
  storage_type          = "gp3"
  storage_encrypted     = true
  multi_az              = false

  db_name                     = "credit_risk"
  username                    = "credit_risk"
  manage_master_user_password = true

  db_subnet_group_name   = aws_db_subnet_group.main.name
  vpc_security_group_ids = [aws_security_group.db.id]
  publicly_accessible    = false

  backup_retention_period      = 0
  delete_automated_backups     = true
  skip_final_snapshot          = true
  deletion_protection          = false
  performance_insights_enabled = false
  monitoring_interval          = 0
  auto_minor_version_upgrade   = true
  apply_immediately            = true

  # Watched by the kill switch for all its life (killswitch.tf).
  depends_on = [aws_scheduler_schedule.killswitch]
}
