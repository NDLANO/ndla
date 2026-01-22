variable "env_name" {}

variable "component_name" {}

variable "single_node" {
  description = "Whether or not to deploy a single node cluster, useful for local deployments"
  default     = false
}

variable "data_node_count" {
  description = "Number of data nodes in the cluster"
  default     = 2
}

variable "elasticsearch_namespace" {
  description = "Kubernetes namespace to install elasticsearch deployments in."
}

variable "es-java-opts" {
  description = "Java opts to pass to the JVM, useful for specifying memory limits (Coordinate with resources variable)"
  type        = string
  default     = "-Xmx2g -Xms2g"
}

variable "resources" {
  description = "Resources dedicated to a data node in the elasticsearch cluster. Format should be kubernetes resource format (https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/#requests-and-limits)."
  default = {
    requests = {
      memory = "2.5Gi"
    }
  }
}

variable "eck_status" {
  description = "Are the elasticsearch resources required installed"
  type        = bool
}

variable "storage_size" {
  description = "Size of the storage for the elasticsearch data nodes"
  default     = "3Gi"
}

variable "image" {
  description = "Elasticsearch image to use"
  default     = "950645517739.dkr.ecr.eu-central-1.amazonaws.com/ndla/search-engine"
}

variable "image-tag" {
  description = "Elasticsearch image tag to use"
  default     = "c3f7a34"
}

variable "es-version" {
  description = "Elasticsearch version"
  default     = "8.18.1"
}
