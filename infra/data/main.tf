locals {
  # Stockholm, as the base (D-180, D-211).
  region  = "eu-north-1"
  project = "credit-risk"
  # How long the files of a session are kept after it is turned off: long enough to look
  # at them the next day, short enough to cost nothing (D-189).
  session_days = 2
  # How long the checkpoints of a build are kept (D-217).
  checkpoint_days = 7
}

provider "aws" {
  region = local.region

  default_tags {
    tags = {
      Project   = "credit-risk-mlops"
      Stack     = "data"
      ManagedBy = "terraform"
    }
  }
}

data "aws_caller_identity" "current" {}
