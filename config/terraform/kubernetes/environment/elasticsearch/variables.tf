variable "env_name" {}

variable "aws_region" {}

variable "component_name" {}

variable "keep_old_elasticsearch" {
  type        = bool
  description = "Keep old aws elasticsearch domains intact. Useful for migrating to internal elasticsearch instances without downtime."
}

variable "subnet_id" {
  type        = list(string)
  description = "VPC Subnet ID for the Elasticsearch domain endpoints to be created in."
}

variable "security_group_ids" {
  type        = list(string)
  description = "List of VPC Security Group IDs to be applied to the Elasticsearch domain endpoints"
}

variable "instance_type" {
  description = "Instance type of data nodes in the cluster"
  type        = string
  default     = "t2.small.elasticsearch"
}

variable "instance_count" {
  description = "Number of instances in the cluster"
  default     = 3
}

variable "volume_size" {
  description = "The size of EBS volumes attached to data nodes (in GB)"
  default     = 10
}

variable "elasticsearch_version" {
  default = "6.3"
}

variable "elasticsearch_namespace" {
  description = "Kubernetes namespace to install elasticsearch deployments in."
}

variable "helm_repo_name" {
  description = "Helm repo to fetch elasticsearch from."
}

