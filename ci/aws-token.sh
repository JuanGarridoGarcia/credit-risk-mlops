# The credentials of a step that talks to AWS (D-181): GitHub signs a token for this run,
# and AWS trades it for the apply role, valid one hour, no stored key. Sourced at the start
# of each such step, so every step gets a token of its own and none outlives its hour.
# Needs AWS_ACCOUNT_ID and the permission id-token: write.
curl -fsS -H "Authorization: bearer $ACTIONS_ID_TOKEN_REQUEST_TOKEN" \
  "$ACTIONS_ID_TOKEN_REQUEST_URL&audience=sts.amazonaws.com" \
  | python3 -c 'import json, sys; print(json.load(sys.stdin)["value"])' > "$RUNNER_TEMP/token"
export AWS_WEB_IDENTITY_TOKEN_FILE="$RUNNER_TEMP/token"
export AWS_ROLE_ARN="arn:aws:iam::$AWS_ACCOUNT_ID:role/credit-risk-bootstrap/credit-risk-github-apply"
export AWS_ROLE_SESSION_NAME="github-$GITHUB_RUN_ID"
export AWS_REGION=eu-north-1 AWS_DEFAULT_REGION=eu-north-1
