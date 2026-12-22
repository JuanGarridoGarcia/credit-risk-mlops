# The secrets of a session (D-190): new ones on every start, made here and kept in
# Parameter Store as SecureString (free). The tasks get them as references, never as
# values in their definition (T42.3). The master password of the database is RDS's own.

locals {
  secrets = {
    # The keys of the API (D-118): the simulated investor predicts, the flow reloads.
    "api-predict-key" = { length = 40, special = false }
    "api-admin-key"   = { length = 40, special = false }
    # Grafana's administrator and its read-only role in Postgres (D-155).
    "grafana-admin-password" = { length = 32, special = false }
    "grafana-db-password"    = { length = 32, special = false }
    # The password in front of MLflow, Prefect and Grafana (D-188).
    "web-password" = { length = 24, special = false }
    # The one in front of the live demo site, apart so that it can be shared (D-261).
    "demo-password" = { length = 24, special = false }
  }
}

resource "random_password" "session" {
  for_each = local.secrets

  length  = each.value.length
  special = each.value.special
}

resource "aws_ssm_parameter" "secret" {
  for_each = merge(
    { for name, _ in local.secrets : name => random_password.session[name].result },
    {
      # As the API reads its keys: name:key, one per client (D-118).
      "api-keys-predict" = "replayer:${random_password.session["api-predict-key"].result}"
      "api-keys-admin"   = "flow:${random_password.session["api-admin-key"].result}"
    },
  )

  name  = "/${local.project}/${each.key}"
  type  = "SecureString"
  value = each.value
}
