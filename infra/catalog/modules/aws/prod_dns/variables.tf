variable "env_name" {
  type        = string
  description = "Name of the environment"
}

variable "zone_id" {
  type        = string
  description = "ID of the ndla.no zone"
}

variable "ingress_domain_name" {
  type        = string
  description = "Hostname of the edge NLB handling all ingress traffic to the cluster"
}

variable "ingress_zone_id" {
  type        = string
  description = "Route53 zone ID of the edge NLB, used for alias records pointing at it"
}
