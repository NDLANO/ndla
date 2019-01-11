locals {
  env_name = "k8s_test"
  aws_region = "eu-west-1"
}

//data "terraform_remote_state" "tfstate_files" {
//  backend = "s3"
//  config {
//    bucket = "terraform-state-files.ndla"
//    encrypt = true
//    key = "${var.env_name}-terraform.tfstate"
//    region = "eu-central-1"
//  }
//}
//
//terraform {
//  backend "s3" {
//    region = "eu-central-1"
//  }
//}

