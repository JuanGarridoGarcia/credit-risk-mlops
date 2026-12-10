# The credentials of a step that talks to AWS (D-181): GitHub signs a token for this run,
# and AWS trades it for the apply role, valid one hour, no stored key. Sourced at the start
# of each such step. Needs AWS_ACCOUNT_ID and the permission id-token: write.
#
# The token of GitHub expires in minutes, and every new process that talks to AWS (a second
# Terraform command, a renewal of the hour of a long Python step) trades it again (E-100).
# So a process in the background asks for a new one every few minutes while the step runs.
# The token lives alone in its own folder and each new one replaces it with a rename:
# Terraform runs in Docker with the folder mounted, so it always sees a whole, valid token.
AWS_TOKEN_DIR="$RUNNER_TEMP/aws-token"
mkdir -p "$AWS_TOKEN_DIR"

_aws_token() {
  curl -fsS -H "Authorization: bearer $ACTIONS_ID_TOKEN_REQUEST_TOKEN" \
    "$ACTIONS_ID_TOKEN_REQUEST_URL&audience=sts.amazonaws.com" \
    | python3 -c 'import json, sys; print(json.load(sys.stdin)["value"])' \
      > "$AWS_TOKEN_DIR/.next" \
    && mv -f "$AWS_TOKEN_DIR/.next" "$AWS_TOKEN_DIR/token"
}

# One renewal at a time: a step that sources this again replaces the renewal of the last.
if [ -f "$AWS_TOKEN_DIR/renewal.pid" ]; then
  kill "$(cat "$AWS_TOKEN_DIR/renewal.pid")" 2>/dev/null || true
fi
_aws_token || return 1
(
  while sleep "${AWS_TOKEN_EVERY:-240}"; do _aws_token || true; done
) </dev/null >/dev/null 2>&1 &
echo $! > "$AWS_TOKEN_DIR/renewal.pid"

export AWS_WEB_IDENTITY_TOKEN_FILE="$AWS_TOKEN_DIR/token"
# The apply role, unless the step names another: the single measurement only reads, so it
# asks for the read-only role (D-315, T67.2).
export AWS_ROLE_ARN="arn:aws:iam::$AWS_ACCOUNT_ID:role/credit-risk-bootstrap/${AWS_ROLE_NAME:-credit-risk-github-apply}"
export AWS_ROLE_SESSION_NAME="github-$GITHUB_RUN_ID"
export AWS_REGION=eu-north-1 AWS_DEFAULT_REGION=eu-north-1
