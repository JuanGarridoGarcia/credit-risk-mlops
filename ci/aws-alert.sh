#!/bin/sh
# Tell the owner that a workflow of the system in AWS failed (T43.4): it may have left
# something on that costs. Opens an issue assigned to the owner, which GitHub e-mails, or
# adds a comment to the one already open. Needs GH_TOKEN with issues: write.
set -eu
title="AWS: the system may still be on"
run="$GITHUB_SERVER_URL/$GITHUB_REPOSITORY/actions/runs/$GITHUB_RUN_ID"
body="The workflow **$GITHUB_WORKFLOW** failed: $run

Look at the run, then at the AWS console (Stockholm and us-east-1). \`aws-down\` destroys the system; the kill switch stops what costs an hour after the end of the session."
number="$(gh api "repos/$GITHUB_REPOSITORY/issues?state=open&creator=app/github-actions&per_page=100" \
  --jq "[.[] | select(.title == \"$title\")][0].number // empty")"
if [ -n "$number" ]; then
  gh api "repos/$GITHUB_REPOSITORY/issues/$number/comments" -f body="$body" > /dev/null
else
  gh api "repos/$GITHUB_REPOSITORY/issues" -f title="$title" -f body="$body" \
    -f "assignees[]=$GITHUB_REPOSITORY_OWNER" > /dev/null
fi
echo "::error::$title: see the issue opened or updated for $run"
