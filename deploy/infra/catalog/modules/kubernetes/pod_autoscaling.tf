
module "article-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "article-api"
  target_cpu_avg_val    = "1"
  target_memory_avg_val = "4000Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "audio-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "audio-api"
  target_cpu_avg_val    = "1"
  target_memory_avg_val = "4000Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "concept-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "concept-api"
  target_cpu_avg_val    = "1"
  target_memory_avg_val = "4000Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "draft-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "draft-api"
  target_cpu_avg_val    = "1"
  target_memory_avg_val = "4000Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "editorial-frontend-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "editorial-frontend"
  target_cpu_avg_val    = "1"
  target_memory_avg_val = "4000Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "frontpage-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "frontpage-api"
  target_cpu_avg_val    = "1"
  target_memory_avg_val = "4000Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "graphql-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "graphql-api"
  target_cpu_avg_val    = "1"
  target_memory_avg_val = "4000Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "image-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "image-api"
  target_cpu_avg_val    = "1"
  target_memory_avg_val = "4000Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "learningpath-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "learningpath-api"
  target_cpu_avg_val    = "1"
  target_memory_avg_val = "4000Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "mcp-server-autoscaler" {
  count                 = var.enable_mcp_server ? 1 : 0
  source                = "./pod_autoscaler"
  service_name          = "mcp-server"
  target_cpu_avg_val    = "1"
  target_memory_avg_val = "4000Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "myndla-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "myndla-api"
  target_cpu_avg_val    = "1"
  target_memory_avg_val = "4000Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "ndla-frontend-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "ndla-frontend"
  target_cpu_avg_val    = "1"
  target_memory_avg_val = "4000Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "oembed-proxy-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "oembed-proxy"
  target_cpu_avg_val    = "1"
  target_memory_avg_val = "4000Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "search-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "search-api"
  target_cpu_avg_val    = "1"
  target_memory_avg_val = "4000Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "taxonomy-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "taxonomy-api"
  target_cpu_avg_val    = "1"
  target_memory_avg_val = "4000Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "nodebb-replica-autoscaler" {
  source                = "./pod_autoscaler"
  deployment_name       = "nodebb-replicas"
  service_name          = "nodebb"
  target_cpu_avg_val    = "3"
  target_memory_avg_val = "300Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "edlib-hub-autoscaler" {
  count                 = var.enable_edlib ? 1 : 0
  source                = "./pod_autoscaler"
  service_name          = "edlib-hub"
  target_cpu_util       = "75"
  target_memory_avg_val = "700Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "edlib-contentauthor-autoscaler" {
  count                 = var.enable_edlib ? 1 : 0
  source                = "./pod_autoscaler"
  service_name          = "edlib-contentauthor"
  target_cpu_util       = "75"
  target_memory_avg_val = "1000Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "edlib-hub-worker-autoscaler" {
  count                 = var.enable_edlib ? 1 : 0
  source                = "./pod_autoscaler"
  service_name          = "edlib-hub-worker"
  target_cpu_util       = "70"
  target_memory_avg_val = "350Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "edlib-contentauthor-worker-autoscaler" {
  count                 = var.enable_edlib ? 1 : 0
  source                = "./pod_autoscaler"
  service_name          = "edlib-contentauthor-worker"
  target_cpu_util       = "70"
  target_memory_avg_val = "500Mi"
  replica_override_map  = var.num_pod_replica_overrides
}
