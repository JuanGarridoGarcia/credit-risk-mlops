# The base of the AWS account (step 7.2, D-178 to D-185): what must exist before anything
# else, and what stays while the system itself is created and destroyed on demand.
terraform {
  required_version = "~> 1.17.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.73.0"
    }
  }

  # The state lives in the bucket this stack creates (D-183). The bucket name carries the
  # account id, so it is given at init: bootstrap.sh does it, and so does the drift check.
  # The first run of bootstrap.sh starts with a local state and moves it here.
  backend "s3" {
    key          = "bootstrap/terraform.tfstate"
    region       = "eu-north-1"
    encrypt      = true
    use_lockfile = true
  }
}
