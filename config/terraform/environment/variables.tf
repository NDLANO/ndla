variable "env_name" {}

variable "aws_availability_zone_a" { default = "eu-central-1a" }
variable "aws_availability_zone_b" { default = "eu-central-1b" }
variable "aws_ubuntu_ami" { default = "ami-3ec10651" } // Generelt for alle servere pt.
variable "aws_jumpserver_ami" { default = "ami-73f5321c" }

variable "vpc_cidr" { default = "10.0.0.0/16" }
variable "management_cidr" { default = "10.0.0.0/24" }
variable "public_cidr_a" { default = "10.0.1.0/24" }
variable "private_cidr_a" { default = "10.0.2.0/24" }
variable "public_cidr_b" { default = "10.0.128.0/24" }
variable "private_cidr_b" { default = "10.0.129.0/24" }
variable "knowit_cidr" { type="list", default = [ "***REMOVED***/32", "***REMOVED***/32" ] }
variable "global_cidr" { default = "0.0.0.0/0" }

variable "timestamp" {}
variable "postgres_password" {}

variable "health_check_override_map" { type = "map" default = { dummy = "dummy" }}

variable "cloudinit_path" { default = "scripts/cloudinit_instance.sh" }

data "terraform_remote_state" "tfstate_files" {
  backend = "s3"
  config {
    bucket = "terraform-state-files.ndla"
    encrypt = true
    key = "${var.env_name}.terraform.tfstate"
    region = "eu-central-1"
  }
}


output "grafana_access_key_id" {
  value = "${aws_iam_access_key.grafana_access_keys.id}"
}

output "grafana_access_key_secret" {
  value = "${aws_iam_access_key.grafana_access_keys.secret}"
}
