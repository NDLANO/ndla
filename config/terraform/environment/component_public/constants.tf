# General
variable "userdata_instance_path" { default = "scripts/cloudinit_instance.sh" }
variable "ami_id" { default = "ami-0832c9e5844c2410c" }
variable "instance_type" { default = "t2.nano" }

# Autoscaling
variable "autoscaling_grace_period" { default = 300 }
