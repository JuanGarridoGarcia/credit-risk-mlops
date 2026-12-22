variable "session" {
  description = "Name of the session (the workflow run that turned it on). Tags every resource and names the folder of its files in the data bucket."
  type        = string

  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{0,31}$", var.session))
    error_message = "session: lower-case letters, digits and hyphens, at most 32."
  }
}

variable "expires_at" {
  description = "When the session must be off, in UTC (RFC 3339, e.g. 2026-12-03T18:00:00Z). Written before anything is created (T43.3)."
  type        = string

  validation {
    condition     = can(regex("^\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}Z$", var.expires_at)) && can(timeadd(var.expires_at, "1h"))
    error_message = "expires_at: a UTC time such as 2026-12-03T18:00:00Z."
  }
}

variable "image_tag" {
  description = "Tag of the images in GHCR: always the commit of main that published them, never latest (T42.4)."
  type        = string

  validation {
    condition     = can(regex("^sha-[0-9a-f]{7,40}$", var.image_tag))
    error_message = "image_tag: sha- and the commit, as the publish job tags them (D-132)."
  }
}

variable "registry" {
  description = "Where the images of the project are published (D-130)."
  type        = string
  default     = "ghcr.io/juangarridogarcia"
}

variable "services_running" {
  description = "false for the first apply: everything exists but no service runs, so the database is migrated before anything uses it; then true."
  type        = bool
  default     = true
}

variable "web_user" {
  description = "User name of the password in front of MLflow, Prefect and Grafana (D-188)."
  type        = string
  default     = "credit-risk"
}

variable "demo_user" {
  description = "User name of the password in front of the live demo site (D-261)."
  type        = string
  default     = "guest"
}

variable "telegram" {
  description = "Whether Grafana sends the alerts to Telegram (D-262): only when the bot is in Parameter Store, which the workflow checks first, or the task could not start; never in a build, whose alerts are old months."
  type        = bool
  default     = false

  validation {
    condition     = !var.telegram || var.save_version == ""
    error_message = "A session that builds the photo sends no alerts."
  }
}

variable "sim_source_sha256" {
  description = "SHA-256 of the source of the simulated world in the data bucket; the real file of D-041 by default."
  type        = string
  default     = "55c16f75120f897683f02e7aabcf080d0e4a20c4832feb1d592cfa941bd62a2d"

  validation {
    condition     = can(regex("^[0-9a-f]{64}$", var.sim_source_sha256))
    error_message = "sim_source_sha256: 64 hexadecimal characters."
  }
}

variable "nat_alarm_bytes_per_hour" {
  description = "Traffic through the NAT in one hour above which the kill switch stops the system (D-197): a task restarting in a loop pulls its image again and again."
  type        = number
  default     = 10737418240 # 10 GiB
}

variable "sim_t0" {
  description = "The month the session replays up to when it starts: T0, where the system is handed over (D-041)."
  type        = string
  default     = "2014-01"

  validation {
    condition     = can(regex("^\\d{4}-(0[1-9]|1[0-2])$", var.sim_t0))
    error_message = "sim_t0: a month, YYYY-MM."
  }
}

variable "photo_version" {
  description = "The photo the session starts from (D-204): a version under golden/ in the data bucket, a checkpoint under checkpoints/ for a build that resumes (D-220), or empty to start from T0."
  type        = string
  default     = ""

  validation {
    condition     = can(regex("^(v[0-9]{1,20}(/[0-9]{4}-(0[1-9]|1[0-2]))?)?$", var.photo_version))
    error_message = "A version is v and the id of the run that built it; a checkpoint, that and /YYYY-MM (D-216); or empty."
  }
}

variable "save_version" {
  description = "The photo this session builds (D-214): a session that builds runs the task build, with its checkpoints; empty for a demo, which saves nothing."
  type        = string
  default     = ""

  validation {
    condition     = can(regex("^(v[0-9]{1,20})?$", var.save_version))
    error_message = "A version is v and the id of the run that builds it, or empty."
  }
}

variable "replay_to" {
  description = "The month the session reaches (YYYY-MM): T0 for a demo from T0 (its replay), the last month of the photo for a build (D-199)."
  type        = string
  default     = "2014-01"

  validation {
    condition     = can(regex("^\\d{4}-(0[1-9]|1[0-2])$", var.replay_to))
    error_message = "A month, YYYY-MM."
  }
}

variable "replay_minutes" {
  description = "How long the replay of a demo may take before the session gives up (E-105); a build gives up month by month instead (D-219)."
  type        = number
  default     = 20

  validation {
    condition     = var.replay_minutes >= 5 && var.replay_minutes <= 180 && floor(var.replay_minutes) == var.replay_minutes
    error_message = "From 5 to 180 whole minutes."
  }
}
