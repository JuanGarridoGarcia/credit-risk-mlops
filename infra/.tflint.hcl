# T39.1: tflint with the rules for AWS (step 7.2). The plugin is pinned to its version and
# its signing key is checked by tflint --init.
config {
  call_module_type = "local"
}

plugin "terraform" {
  enabled = true
  preset  = "recommended"
}

plugin "aws" {
  enabled = true
  version = "0.50.0"
  source  = "github.com/terraform-linters/tflint-ruleset-aws"
}
