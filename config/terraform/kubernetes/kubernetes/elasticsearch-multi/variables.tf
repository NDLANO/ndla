variable "env_name" {}

variable "component_name" {}

variable "data_node_count" {
  description = "Number of data nodes in the cluster"
  default     = 2
}

variable "elasticsearch_namespace" {
  description = "Kubernetes namespace to install elasticsearch deployments in."
}

variable "helm_repo_name" {
  description = "Helm repo to fetch elasticsearch from."
}

variable "point_to_new" {
  description = "Whether the configmap should point to old or new elasticsearch"
}

variable "es-java-opts" {
  description = "Java opts to pass to the JVM, useful for specifying memory limits (Coordinate with resources variable)"
  type        = string
  default     = "-Xmx2g -Xms2g"
}

variable "resources" {
  description = "Resources dedicated to a node in the cluster"
  type = object(
    {
      requests = object({ cpu = optional(string), memory = optional(string) }),
      limits   = object({ cpu = optional(string), memory = optional(string) })
    }
  )

  default = {
    requests = {
      cpu    = "1"
      memory = "2.5Gi"
    }

    limits = null
  }
}

variable "eck_status" {
  description = "Are the elasticsearch resources required installed"
  type        = bool
}
