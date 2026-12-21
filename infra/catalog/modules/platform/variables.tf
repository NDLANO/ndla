variable "env_name" {
  type        = string
  description = "The name to give the environment"
}

variable "aws_region" {
  type        = string
  description = "The aws region terraform is targeting. Not used in the local environment."
  default     = null
}

variable "dns_root_domain" {
  type        = string
  nullable    = false
  description = "Domain of the environment's Route53 zone. The Gateway certificate is issued for it and its subdomains."
}

variable "max_cluster_nodes" {
  type        = number
  description = "The maximum number of nodes (in addition to the existing 'static' nodes) that Karpenter should be allowed to scale up. Not used in the local environment."
  default     = null

  validation {
    condition     = var.env_name == "local" || var.max_cluster_nodes != null
    error_message = "max_cluster_nodes must be set in every environment except local."
  }
}

variable "cluster_name" {
  type        = string
  description = "Name of the EKS cluster created by the aws unit. Not used in the local environment."
  default     = null
}

variable "cluster_endpoint" {
  type        = string
  description = "API server endpoint of the EKS cluster. Not used in the local environment."
  default     = null
}

variable "kubernetes_version" {
  type        = string
  description = "Kubernetes version of the EKS cluster, used to pick the AMI of the Karpenter nodes. Not used in the local environment."
  default     = null
}

variable "vpc_id" {
  type        = string
  description = "ID of the VPC of the EKS cluster. Not used in the local environment."
  default     = null
}

variable "cluster_node_subnet_ids" {
  type        = list(string)
  description = "IDs of the private subnets for the Karpenter nodes. Not used in the local environment."
  default     = null
}

variable "karpenter_interruption_queue" {
  type        = string
  description = "Name of the interruption SQS queue for Karpenter. Not used in the local environment."
  default     = null
}

variable "karpenter_controller_iam_role_arn" {
  type        = string
  description = "IAM role ARN for the Karpenter controller. Not used in the local environment."
  default     = null
}
