variable "service_name" {
  description = "Name of service, must match a kubernetes service deployed in the cluster, used to find scale_target_ref and naming"
  type        = string
}

variable "target_cpu_util" {
  description = "Target average cpu utilization. Ex: '50'"
  type        = string
  default     = null
}

variable "target_cpu_avg_val" {
  description = "Target average cpu usage. Ex: '1'"
  type        = string
  default     = null
}

variable "target_memory_avg_val" {
  description = "Target average memory usage. Ex: '500Mi'"
  type        = string
}

variable "replica_override_map" {
  type        = map(map(number))
  description = "A map containing overriding replica settings for all components, key is component name and value is map with min and max values"
}

variable "deployment_name" {
  description = "Name of deployment, used to find scale_target_ref"
  type        = string
  default     = null
}
