module "kubernetes" {
  source   = "../../kubernetes"
  env_name = var.env_name

  environment = var.environment

  max_cluster_nodes         = var.max_cluster_nodes
  num_pod_replica_overrides = var.num_pod_replica_overrides

  enable_matomo    = var.enable_matomo
  enable_nodebb    = var.enable_nodebb
  enable_bookstack = var.enable_bookstack
  enable_edlib     = var.enable_edlib
  edlib_version    = var.edlib_version
}
