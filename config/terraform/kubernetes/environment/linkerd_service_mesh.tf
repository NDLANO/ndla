module "linkerd" {
  source       = "./linkerd"
  env_name     = var.env_name
  repositories = local.helm_repositories
}