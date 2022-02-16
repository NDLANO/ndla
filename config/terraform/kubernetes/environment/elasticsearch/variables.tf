variable "env_name" {}

variable "component_name" {}

variable "instance_count" {
  description = "Number of instances in the cluster"
  default     = 3
}

variable "elasticsearch_namespace" {
  description = "Kubernetes namespace to install elasticsearch deployments in."
}

variable "helm_repo_name" {
  description = "Helm repo to fetch elasticsearch from."
}

variable "num-cluster-pods" {
  description = "Number of pods to spawn in the elasticsearch cluster"
  type        = number
  default     = 3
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
      requests = object({ cpu = string, memory = string }),
      limits   = object({ cpu = string, memory = string })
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
