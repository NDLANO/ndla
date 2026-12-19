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

variable "env_from_prefixed" {
  description = "Config maps and secrets whose keys get a prefix, so several applications in one container can each have their own"
  type = list(object({
    prefix     = string
    config_map = optional(string)
    secret     = optional(string)
  }))
  default = []

  validation {
    condition     = alltrue([for e in var.env_from_prefixed : (e.config_map == null) != (e.secret == null)])
    error_message = "Each prefixed env source must name exactly one of config_map and secret."
  }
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

