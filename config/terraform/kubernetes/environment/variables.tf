variable "aws_region" {
  type        = string
  description = "The aws region terraform is targeting"
}

variable "env_name" {
  type        = string
  description = "The name to give the environment"
}

variable "instance_type_list" {
  type        = list(string)
  description = "List of EC2 instance type to use for worker nodes in the K8s cluster"
}

variable "max_worker_instances" {
  type        = string
  description = "The maximum number of worker nodes to be present in the cluster at any given time"
  default     = "20"
}

variable "min_worker_instances" {
  type        = string
  description = "The minimum number of worker nodes to be present in the cluster at any given time"
  default     = "4"
}

variable "ingress_domain_name" {
  type        = string
  description = "The hostname of the ingress handling all ingress traffic to the cluster"
  default     = ""
}

variable "domain_name" {
  type        = string
  description = "Override the automatically created domain name for this environment"
}

variable "vpc_availabilitie_zones" {
  type        = list(string)
  description = "Availability zones for the VPC"
  default     = ["eu-west-1a", "eu-west-1b", "eu-west-1c"]
}

variable "db_components" {
  type        = map(string)
  description = "A map containing overriding database settings for a specific component"
  default     = {}
}

variable "num_pod_replica_overrides" {
  type        = map(map(number))
  description = "A map containing overriding replica settings for all components, key is component name and value is map with min and max values"
  default     = {}
}

variable "elasticsearch_instance_types" {
  type        = map(string)
  description = "A map component_name -> elasticsearch_instance_type"
  default     = {}
}

variable "spot_price" {
  type        = string
  description = ""
  default     = ""
}

variable "additional_kubelet_extra_args" {
  type        = string
  description = "Additional args to send to kubelet. Usually used for adding node label to allow use of spot instance."
}

variable "keep_old_elasticsearch" {
  type        = bool
  description = "Keep old aws elasticsearch domains intact. Useful for migrating to internal elasticsearch instances without downtime."
  default     = true
}

variable "env-zone-id-override" {
  type        = string
  description = "The zone-id to use for env.ndla.no / ndla.no domain to use. Should only need to be overidden in tld environment (for ndla.no)"
  default     = null
}

variable "enable_linkerd" {
  description = "Whether to enable linkerd installation in environment"
  default     = false
}

variable "enable_matomo" {
  description = "Whether to deploy matomo analytics in environment or not"
  type        = bool
  default     = false
}
