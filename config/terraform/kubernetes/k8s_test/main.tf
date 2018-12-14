module "k8s_test" {
  source = "../environment"
  env_name = "${var.env_name}"
}