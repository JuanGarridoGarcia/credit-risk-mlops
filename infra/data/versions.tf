# The data that outlives every session (D-189): one bucket with the source file of the
# simulated world and its prepared copy, filled once by the workflow aws-data, and the
# files of each session under sessions/, which expire by themselves. Apart from the system
# (infra/system), so turning the system off can never delete it (T42.7).
terraform {
  required_version = "~> 1.17.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.73.0"
    }
  }

  # The bucket of the states of the base (D-183); its name carries the account id, given
  # at init by the workflows.
  backend "s3" {
    key          = "data/terraform.tfstate"
    region       = "eu-north-1"
    encrypt      = true
    use_lockfile = true
  }
}
