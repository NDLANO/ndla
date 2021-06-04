
module "api-gateway-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "api-gateway"
  target_cpu_util       = "50"
  target_memory_avg_val = "500Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "article-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "article-api"
  target_cpu_util       = "50"
  target_memory_avg_val = "800Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "article-converter-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "article-converter"
  target_cpu_util       = "50"
  target_memory_avg_val = "350Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "audio-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "audio-api"
  target_cpu_util       = "50"
  target_memory_avg_val = "500Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "concept-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "concept-api"
  target_cpu_util       = "50"
  target_memory_avg_val = "500Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "draft-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "draft-api"
  target_cpu_util       = "50"
  target_memory_avg_val = "500Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "editorial-frontend-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "editorial-frontend"
  target_cpu_util       = "50"
  target_memory_avg_val = "300Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "frontpage-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "frontpage-api"
  target_cpu_util       = "50"
  target_memory_avg_val = "300Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "graphql-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "graphql-api"
  target_cpu_util       = "50"
  target_memory_avg_val = "1500Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "image-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "image-api"
  target_cpu_util       = "50"
  target_memory_avg_val = "3500Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "learningpath-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "learningpath-api"
  target_cpu_util       = "50"
  target_memory_avg_val = "600Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "learningpath-frontend-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "learningpath-frontend"
  target_cpu_util       = "50"
  target_memory_avg_val = "600Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "listing-frontend-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "listing-frontend"
  target_cpu_util       = "50"
  target_memory_avg_val = "100Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "ndla-frontend-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "ndla-frontend"
  target_cpu_util       = "50"
  target_memory_avg_val = "550Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "oembed-proxy-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "oembed-proxy"
  target_cpu_util       = "50"
  target_memory_avg_val = "220Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "proxy-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "proxy"
  target_cpu_util       = "50"
  target_memory_avg_val = "150Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "search-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "search-api"
  target_cpu_util       = "50"
  target_memory_avg_val = "1150Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "taxonomy-api-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "taxonomy-api"
  target_cpu_util       = "50"
  target_memory_avg_val = "1200Mi"
  replica_override_map  = var.num_pod_replica_overrides
}

module "taxonomy-metadata-autoscaler" {
  source                = "./pod_autoscaler"
  service_name          = "taxonomy-metadata"
  target_cpu_util       = "50"
  target_memory_avg_val = "800Mi"
  replica_override_map  = var.num_pod_replica_overrides
}
