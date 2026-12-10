locals {
  # Stockholm, as the base (D-180, D-211); two zones, the fewest a load balancer and RDS accept.
  region  = "eu-north-1"
  zones   = ["eu-north-1a", "eu-north-1b"]
  project = "credit-risk"
  account = data.aws_caller_identity.current.account_id

  # The data bucket of infra/data (D-189), read here and never managed: destroying the
  # system cannot delete it (T42.7). Everything of this session goes under its folder.
  bucket       = data.aws_s3_bucket.data.bucket
  session_root = "s3://${local.bucket}/sessions/${var.session}"

  # The private names of the services (D-196): <service>.credit-risk.local.
  domain = "${local.project}.local"
}

provider "aws" {
  region = local.region

  # Every resource carries the tags of the system and of its session: the kill switch and
  # the check after every destroy find what is left by them (D-197, T42.9).
  default_tags {
    tags = {
      Project   = "credit-risk-mlops"
      Stack     = "system"
      ManagedBy = "terraform"
      Session   = var.session
    }
  }
}

data "aws_caller_identity" "current" {}

data "aws_s3_bucket" "data" {
  bucket = "${local.project}-data-${local.account}"
}

# The boundary of the base (D-181): every role of the system carries it. Read by its ARN:
# by name the provider lists every policy (iam:ListPolicies), which the apply role may not
# do (E-095); by ARN it only gets it (iam:GetPolicy).
data "aws_iam_policy" "boundary" {
  arn = "arn:aws:iam::${local.account}:policy/${local.project}-bootstrap/${local.project}-workload-boundary"
}
