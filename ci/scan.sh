#!/bin/sh
# The gate of Trivy (D-135): a HIGH or CRITICAL finding that has a fixed version and is
# not listed in .trivyignore.yaml blocks. One with no fix anywhere does not: there is
# nothing to update to, and the weekly scan (security.yml) shows it (D-265). It runs on every pull request, in the integration job, and again before
# publishing, in the publish job (E-134, D-240). Every image is scanned before the
# gate fails, so one run shows every finding (E-134: the old loop stopped at the first).
# Run from the root of the repository, with the images credit-risk:serve, :train and
# :grafana present: `sh ci/scan.sh` (or `make scan`).
set -u
TRIVY="aquasec/trivy:0.76.2@sha256:8f6bb947dbc528902e11f2f5be52f7b519f6a39d5d148f41166f2040499768fb"
failed=""
for image in serve train grafana; do
  echo "== Trivy: credit-risk:$image"
  docker run --rm \
    -v /var/run/docker.sock:/var/run/docker.sock \
    -v "$PWD/.trivyignore.yaml:/work/.trivyignore.yaml:ro" \
    "$TRIVY" \
    image --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 \
    --ignorefile /work/.trivyignore.yaml "credit-risk:$image" || failed="$failed $image"
done
if [ -n "$failed" ]; then
  echo "::error::Trivy blocks:$failed (findings in the tables above; D-135)"
  exit 1
fi
echo "Trivy: no blocking finding in serve, train, grafana (those with no fix: weekly scan)"
