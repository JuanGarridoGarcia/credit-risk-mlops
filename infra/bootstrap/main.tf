locals {
  # Stockholm (D-180, D-211): one region only; the apply role cannot work anywhere else.
  region = "eu-north-1"
  # Every name starts with this, so the base and the system are easy to tell apart.
  project = "credit-risk"
}

provider "aws" {
  region = local.region

  default_tags {
    tags = {
      Project   = "credit-risk-mlops"
      Stack     = "bootstrap"
      ManagedBy = "terraform"
    }
  }
}

data "aws_caller_identity" "current" {}
