locals {
  is_aws     = var.env_name != "local"
  aws_count  = local.is_aws ? 1 : 0
  lookup_env = var.env_name == "local" ? "test" : var.env_name
}
