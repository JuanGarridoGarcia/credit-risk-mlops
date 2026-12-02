# The Grafana of the system (D-195): the official image with our provisioning inside, so
# what CI tests is what runs in AWS, where there is no folder of the repository to mount.
# Built by `make build`, tested by compose in CI and published to GHCR with the other two.
#
# Only the data source plugin it uses, Postgres (D-208): the 14 others that the official
# image bundles are never used, and each brings its own vulnerabilities (T41.3).
FROM grafana/grafana:13.3.2@sha256:81556409ba48b2b922e0adb69a2511337d8ba7578f11962eefa6149a2d815101 AS official

USER root
RUN find /usr/share/grafana/data/plugins-bundled -mindepth 1 -maxdepth 1 \
      ! -name grafana-postgresql-datasource -exec rm -rf {} +

# Removing files in a layer does not make an image smaller, so the trimmed files are copied
# into an empty one, with the configuration of the official image written again (T41.3).
FROM scratch
COPY --from=official / /
ENV PATH=/usr/share/grafana/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    GF_PATHS_CONFIG=/etc/grafana/grafana.ini \
    GF_PATHS_DATA=/var/lib/grafana \
    GF_PATHS_HOME=/usr/share/grafana \
    GF_PATHS_LOGS=/var/log/grafana \
    GF_PATHS_PLUGINS=/var/lib/grafana/plugins \
    GF_PATHS_PROVISIONING=/etc/grafana/provisioning
WORKDIR /usr/share/grafana
EXPOSE 3000
USER 472

LABEL org.opencontainers.image.title="credit-risk-grafana" \
      org.opencontainers.image.source="https://github.com/JuanGarridoGarcia/credit-risk-mlops"

# The data source and the dashboards (D-153), the alert rules and their policy (D-147),
# and the start that writes the contact points of the channels that are set (D-148).
COPY provisioning/datasources /etc/grafana/provisioning/datasources
COPY provisioning/dashboards /etc/grafana/provisioning/dashboards
COPY provisioning/alerting /etc/grafana/alerting
COPY dashboards /etc/grafana/dashboards
COPY start.sh /etc/grafana/start.sh

ENV GF_DASHBOARDS_DEFAULT_HOME_DASHBOARD_PATH=/etc/grafana/dashboards/system.json \
    GF_PLUGINS_PREINSTALL_DISABLED=true
# Grafana would otherwise download, at every start, the plugins removed above and a few
# apps, from grafana.com through the NAT in AWS: unscanned code and traffic paid (T41.3).

ENTRYPOINT ["/bin/sh", "/etc/grafana/start.sh"]
