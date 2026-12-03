# The system in AWS (step 7.2, D-186 to D-197): everything that is turned on for a session
# and destroyed after it. Created by the workflow aws-up and destroyed by aws-down, by the
# hourly aws-ttl when its time is up, and, if GitHub fails, by the kill switch (D-197).
terraform {
  required_version = "~> 1.17.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.73.0"
    }
    # The secrets of a session are made here, new on every start (D-190).
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9.0"
    }
    # The code of the kill switch, zipped for Lambda (D-197).
    archive = {
      source  = "hashicorp/archive"
      version = "~> 2.8.0"
    }
  }

  # The bucket of the states of the base (D-183); its name carries the account id, given
  # at init by the workflows.
  backend "s3" {
    key          = "system/terraform.tfstate"
    region       = "eu-north-1"
    encrypt      = true
    use_lockfile = true
  }
}
