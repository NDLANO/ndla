variable "env_name" {}
variable "component_name" {}
variable "instance_type" { default = "t2.small.elasticsearch" }
variable "instance_count" { default = "3" }
variable "volume_size" { default = "10" }
variable "route53_id" {}
variable "elasticsearch_version" {default = "5.1"}
