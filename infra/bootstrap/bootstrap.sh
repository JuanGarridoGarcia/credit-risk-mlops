#!/usr/bin/env bash
# The base of the AWS account (step 7.2, D-181 to D-184): the bucket of the Terraform
# states, the trust in GitHub (OIDC) with its two roles, and the budget.
#
# It is the one thing GitHub cannot create for itself, so the owner of the account runs it
# from AWS CloudShell (the terminal of the AWS console, already signed in: no access key):
#
#   git clone https://github.com/JuanGarridoGarcia/credit-risk-mlops.git
#   ALERT_EMAIL=you@example.com credit-risk-mlops/infra/bootstrap/bootstrap.sh
#
# The first run applies with a local state and then moves it into the bucket it created.
# Later runs (after a change to infra/bootstrap) show the plan and ask before applying.
# The last teardown, once the system is destroyed: add "destroy" after the command.
set -euo pipefail

TERRAFORM_VERSION=1.17.2
declare -A TERRAFORM_SHA256=(
  [amd64]=e6f16b2f0b137ee5729caa8c4e79a3bae4ee261acd198a1fcfa8584a6296605b
  [arm64]=858e08c181a76b6b223e8c767a8e983922eebe2d062db949a2de66ce040c368c
)

: "${ALERT_EMAIL:?set ALERT_EMAIL to the address that gets the budget alerts}"
export TF_VAR_alert_email="$ALERT_EMAIL"
export TF_IN_AUTOMATION=1
cd "$(dirname "$0")"

# Terraform, exactly the version of the repository, checked against its published hash.
installed=$(terraform version 2>/dev/null | head -1 || true)
if [[ "$installed" != "Terraform v$TERRAFORM_VERSION" ]]; then
  arch=amd64
  [[ "$(uname -m)" == aarch64 ]] && arch=arm64
  zip="terraform_${TERRAFORM_VERSION}_linux_${arch}.zip"
  tmp=$(mktemp -d)
  curl -fsSL -o "$tmp/$zip" "https://releases.hashicorp.com/terraform/$TERRAFORM_VERSION/$zip"
  echo "${TERRAFORM_SHA256[$arch]}  $tmp/$zip" | sha256sum -c -
  mkdir -p "$HOME/bin"
  python3 -c "import sys, zipfile; zipfile.ZipFile(sys.argv[1]).extract('terraform', sys.argv[2])" \
    "$tmp/$zip" "$HOME/bin"
  chmod +x "$HOME/bin/terraform"
  rm -rf "$tmp"
  export PATH="$HOME/bin:$PATH"
fi
terraform version | head -1

account=$(aws sts get-caller-identity --query Account --output text)
bucket="credit-risk-tfstate-$account"

local_state() {
  printf 'terraform {\n  backend "local" {}\n}\n' > local_override.tf
}

if [[ "${1:-}" == destroy ]]; then
  # The state comes back from the bucket before the bucket goes.
  local_state
  terraform init -input=false -migrate-state -force-copy
  terraform apply -input=false -auto-approve -var allow_destroy=true \
    -target=aws_s3_bucket.state
  terraform destroy -input=false -var allow_destroy=true
  rm -f local_override.tf terraform.tfstate terraform.tfstate.backup
  exit 0
fi

if ! aws s3api head-bucket --bucket "$bucket" 2>/dev/null; then
  echo "First run: the bucket $bucket does not exist yet."
  local_state
  terraform init -input=false
  terraform apply -input=false
  rm -f local_override.tf
  terraform init -input=false -migrate-state -force-copy -backend-config="bucket=$bucket"
  rm -f terraform.tfstate terraform.tfstate.backup
else
  terraform init -input=false -reconfigure -backend-config="bucket=$bucket"
  terraform apply -input=false
fi

echo
echo "Done. In GitHub, Settings > Secrets and variables > Actions:"
echo "  variable AWS_ACCOUNT_ID = $account"
echo "  secret   BUDGET_ALERT_EMAIL = the address you gave (the drift check needs it)"
