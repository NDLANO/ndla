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

variable "es-version" {
  description = "Elasticsearch version"
  # renovate: datasource=docker depName=docker.elastic.co/elasticsearch/elasticsearch
  default = "9.5.5"
}

variable "hyph_config_map_name" {
  description = "Name of the ConfigMap holding the hyphenation pattern dictionaries"
  default     = "elasticsearch-hyph"
}

variable "compound_words_config_map_name" {
  description = "Name of the ConfigMap holding the Norwegian compound-words wordlist"
  default     = "elasticsearch-compound-words"
}
