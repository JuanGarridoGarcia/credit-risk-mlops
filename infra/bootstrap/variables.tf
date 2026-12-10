variable "alert_email" {
  description = "Where the budget alerts go (D-184). Given when the stack is applied, never written in the repository."
  type        = string
  sensitive   = true

  validation {
    condition     = can(regex("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", var.alert_email))
    error_message = "alert_email must be an e-mail address."
  }
}

variable "github_repository" {
  description = "The only repository whose workflows may enter the account (D-181), as the subject of GitHub's tokens names it: owner@id/repository@id. The numbers never change nor are reused, so a repository created later with the same name cannot enter (E-093)."
  type        = string
  default     = "JuanGarridoGarcia@93251195/credit-risk-mlops@1465395100"
}

variable "monthly_budget_usd" {
  description = "Monthly budget of the account, in US dollars, before credits (D-184)."
  type        = number
  default     = 10
}

variable "allow_destroy" {
  description = "Set to true only for the last teardown: lets Terraform delete the state bucket with its versions."
  type        = bool
  default     = false
}
