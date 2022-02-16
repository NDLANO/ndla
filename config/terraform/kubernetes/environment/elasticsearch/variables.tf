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

