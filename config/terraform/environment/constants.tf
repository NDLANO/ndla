# Network
variable "aws_availability_zone_a" { default = "eu-central-1a" }
variable "aws_availability_zone_b" { default = "eu-central-1b" }
variable "vpc_cidr" { default = "10.0.0.0/16" }
variable "management_cidr" { default = "10.0.0.0/24" }
variable "public_cidr_a" { default = "10.0.1.0/24" }
variable "private_cidr_a" { default = "10.0.2.0/24" }
variable "public_cidr_b" { default = "10.0.128.0/24" }
variable "private_cidr_b" { default = "10.0.129.0/24" }
variable "knowit_cidr" { type="list", default = [ "***REMOVED***/32", "***REMOVED***/32" ] }


variable "aws_jumpserver_ami" { default = "ami-52f4693d" }


data "terraform_remote_state" "tfstate_files" {
  backend = "s3"
  config {
    bucket = "terraform-state-files.ndla"
    encrypt = true
    key = "terraform.tfstate"
    region = "eu-central-1"
  }
}

terraform {
  backend "s3" {}
}

# Variables used for generating ACM certificates
locals {
  envdot = "${var.env_name}."
  domain_with_env = "${var.env_name == "prod" ? "" : local.envdot }"

  # Because terraform does not support nested maps, we simulate one by naming the keys <component>.<environment>
  # It is important that both these have the exact same keys,
  # with zoneids in "additional_zoneids" in the same position as the domain in "additional_domains"
  # Can specify multiple domains/zoneids by comma separating in string ie: "<domain>,<domain>" and "<zoneid>,<zoneid>"

  additional_domains = {
    learningpath-frontend.prod = "beta.sti.ndla.no"
    listing-frontend.prod = "liste.ndla.no"
    ndla-frontend.prod = "beta.ndla.no"
  }
  additional_zoneids = {
    learningpath-frontend.prod = "${element(concat(aws_route53_zone.beta_sti.*.id, list("")),0)}"
    listing-frontend.prod = "${element(concat(aws_route53_zone.liste.*.id, list("")), 0)}"
    ndla-frontend.prod = "${element(concat(aws_route53_zone.beta.*.id, list("")), 0)}"
  }
}
