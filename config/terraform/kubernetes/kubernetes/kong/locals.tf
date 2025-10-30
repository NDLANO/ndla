
locals {
  kong_namespace = "kong"
  lookup_env     = var.env_name == "local" ? "test" : var.env_name
}
