variable "aws_region" {
  type = "string"
  description = "The aws region terraform is targeting"
}

variable "env_name" {
  type = "string"
  description = "The name to give the environment"
}

variable "instance_type" {
  type = "string"
  description = "The EC2 instance type to use for worker nodes in the K8s cluster"
}

variable "desired_capacity" {
  type = "string"
  description = "The desired number of worker nodes to be present in the cluster at any given time"
  default = "3"
}

variable "ingress_domain_name" {
  type = "string"
  description = "The hostname of the ingress handling all ingress traffic to the cluster"
  default = ""
}

variable "domain_name" {
  type = "string"
  description = "Override the automatically created domain name for this environment"
}

variable "vpc_availabilitie_zones" {
  type = "list"
  description = "Availability zones for the VPC"
  default = ["eu-west-1a", "eu-west-1b", "eu-west-1c"]
}

variable "db_components" {
  type = "map"
  description = "A map containing overriding database settings for a specific component"
  default = {}
}
