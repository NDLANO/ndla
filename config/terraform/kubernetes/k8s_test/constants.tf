variable "env_name" {
  default = "k8s_test"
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

