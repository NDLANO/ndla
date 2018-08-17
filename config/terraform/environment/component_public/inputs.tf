# General
variable "env_name" {}
variable "component_name" {}

# Logging
variable "accesslogs_bucketname" {}

# Network
variable "vpc_id" {}
variable "management_cidr" {}
variable "vpc_cidr" {}
variable "private_subnets" {} // Must be a comma-separated string
variable "public_subnets" {}
variable "route53_private_zone_id" {}
variable "route53_public_zone_id" {}
variable "route53_public_zone_name" {}
variable "route53_public_url_name" { default = "" }

# Autoscaling
variable "autoscaling_max_size" { default = 4 }
variable "autoscaling_min_size" { default = 2 }
variable "autoscaling_health_check_function" { } # No default set. Use lookup-method when setting from component in order to enable initial deployment overrides.
variable "health_port_and_endpoint" { default = "HTTP:80/health" }

# SNS
variable "deployment_notification_arn" {} # ARN for the SNS queue used for codedeploy messages
variable "autoscaling_notification_arn" {} # ARN for the SNS queue used for autoscaling messages

# IAM
variable "system_auth_instance_profile_id" {}
variable "codedeploy_auth_role" {}

# In lack of support for count on the module
variable "poor_mans_module_count" { default = 1 }

# Certificate info
variable "certificate_name" {}
variable "additional_domains" { type = "map" }
variable "additional_zoneids" { type = "map" }

variable "forward_https" { default = false }
