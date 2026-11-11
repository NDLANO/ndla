variable "name" {
  type = string
}

variable "component" {
  type = string
}

variable "namespace" {
  type    = string
  default = "default"
}

variable "image" {
  type = string
}

variable "create_service_account" {
  type     = bool
  nullable = false
  default  = false
}

variable "service_account_name" {
  type     = string
  nullable = false
  default  = "default"
  validation {
    condition     = var.service_account_name != "default" || var.create_service_account == false
    error_message = "Service account name cannot be 'default' when creating a service account."
  }
}

variable "container_name" {
  type     = string
  default  = null
  nullable = true
}

variable "ports" {
  type = list(object({
    name           = optional(string)
    container_port = number
  }))
  default = [
    {
      name           = "http"
      container_port = 80
    }
  ]

  validation {
    condition     = length(var.ports) > 0
    error_message = "At least one container port must be defined."
  }
}

variable "resources" {
  type     = any
  default  = null
  nullable = true
}

variable "env_from_config_maps" {
  type    = list(string)
  default = []
}

variable "env_from_secrets" {
  type    = list(string)
  default = []
}

variable "env" {
  type = list(object({
    name  = string
    value = optional(string)
    value_from_secret = optional(object({
      name = string
      key  = string
    }))
  }))
  default = []
}

variable "standalone_cronjobs" {
  type = map(object({
    schedule                = string
    active_deadline_seconds = optional(number, 43200)
    resources = optional(object({
      limits   = optional(map(string))
      requests = optional(map(string))
    }))
    env_from_secrets = optional(list(string), [])
    env = optional(list(object({
      name  = string
      value = string
    })), [])
  }))
  default     = {}
  nullable    = false
  description = "Standalone jobs to run on a schedule with the image and configuration of the deployment, keyed by the job name passed in `STANDALONE_JOB`. A job running longer than `active_deadline_seconds` is stopped and marked as failed, so a hanging job doesn't block later runs. `resources` replaces the resources of the deployment, `env_from_secrets` and `env` are added to the configuration of the deployment."
}

variable "startup_probe" {
  type = object({
    path                  = optional(string)
    port                  = optional(number)
    failure_threshold     = optional(number)
    period_seconds        = optional(number)
    timeout_seconds       = optional(number)
    initial_delay_seconds = optional(number)
  })
  default  = null
  nullable = true
}

variable "liveness_probe" {
  type = object({
    path                  = optional(string)
    port                  = optional(number)
    failure_threshold     = optional(number)
    period_seconds        = optional(number)
    timeout_seconds       = optional(number)
    initial_delay_seconds = optional(number)
  })
  default  = null
  nullable = true
}

variable "readiness_probe" {
  type = object({
    path                  = optional(string)
    port                  = optional(number)
    success_threshold     = optional(number)
    failure_threshold     = optional(number)
    period_seconds        = optional(number)
    timeout_seconds       = optional(number)
    initial_delay_seconds = optional(number)
  })
  default  = null
  nullable = true
}

variable "create_pdb" {
  type    = bool
  default = true
}

variable "pdb_min_available" {
  type    = number
  default = 1
}

variable "env_name" {}

variable "instrumentation_inject" {
  type        = string
  default     = null
  nullable    = true
  description = "When set, annotates the pod template so the OpenTelemetry Operator injects auto-instrumentation. Use \"java\" for the Scala/Tapir services and \"sdk\" for the Node apps. null disables injection."
  validation {
    condition     = var.instrumentation_inject == null || contains(["java", "sdk"], var.instrumentation_inject)
    error_message = "instrumentation_inject must be one of: java, sdk."
  }
}

