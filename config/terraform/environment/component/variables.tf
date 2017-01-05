# General
variable "env_name" {}
variable "component_name" {}
variable "ami_id" {}
variable "instance_type" { default = "t2.nano" }
variable "userdata_instance_path" { default = "scripts/cloudinit_instance.sh" }

# Logging
variable "accesslogs_bucketname" {}

# Network
variable "vpc_id" {}
variable "subnets" {} // Must be a comma-separated string
variable "elb_subnets" {}
variable "route53_id" {}
variable "route53_name" {}
variable "knowit_ip" { default = "***REMOVED***/32" }
variable "associate_public_ip_address" { default = false }
variable "management_cidr" {}
variable "elb_ingress_cidr" {}

# Autoscaling
variable "autoscaling_max_size" { default = 4 }
variable "autoscaling_min_size" { default = 2 }
variable "autoscaling_grace_period" { default = 300 }
variable "health_check_type" { } # No default set. Use lookup-method when setting from component in order to enable initial deployment overrides.
variable "internal_elb" { default = true }
variable "health_port_and_endpoint" { default = "80/health" }

# SNS
variable "deployment_sns_arn" {} # ARN for the SNS queue used for codedeploy messages
variable "autoscaling_sns_arn" {} # ARN for the SNS queue used for autoscaling messages

# IAM
variable "instance_profile_id" {}

# CodeDeploy
variable "codedeploy_service_role" {}

variable "resource_count" { default = 1 }
