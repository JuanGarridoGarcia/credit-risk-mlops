# The Grafana of the system (D-195): the official image with our provisioning inside, so
# what CI tests is what runs in AWS, where there is no folder of the repository to mount.
# Built by `make build`, tested by compose in CI and published to GHCR with the other two.
FROM grafana/grafana:13.3.2@sha256:81556409ba48b2b922e0adb69a2511337d8ba7578f11962eefa6149a2d815101

LABEL org.opencontainers.image.title="credit-risk-grafana" \
      org.opencontainers.image.source="https://github.com/JuanGarridoGarcia/credit-risk-mlops"

# The data source and the dashboards (D-153), the alert rules and their policy (D-147),
# and the start that writes the contact points of the channels that are set (D-148).
COPY provisioning/datasources /etc/grafana/provisioning/datasources
COPY provisioning/dashboards /etc/grafana/provisioning/dashboards
COPY provisioning/alerting /etc/grafana/alerting
COPY dashboards /etc/grafana/dashboards
COPY start.sh /etc/grafana/start.sh

ENV GF_DASHBOARDS_DEFAULT_HOME_DASHBOARD_PATH=/etc/grafana/dashboards/system.json

ENTRYPOINT ["/bin/sh", "/etc/grafana/start.sh"]
