# General
variable "userdata_instance_path" { default = "../scripts/cloudinit_instance.sh" }
variable "ami_id" { default = "ami-0b0b1542dd0076de0" }
variable "instance_type" { default = "t3.nano" }

# Autoscaling
variable "autoscaling_grace_period" { default = 300 }
