# This file contains node port services for every service we want to access externally from the cluster.
locals {
  external_service_configs = {
    postgres = {
      port      = 5432
      node_port = 31020
    }
    redis = {
      port      = local.local_redis_port
      node_port = 31021
    }
    elasticsearch = {
      namespace = module.kubernetes.elasticsearch-ns-name
      port      = 9200
      node_port = 31022
      selector = {
        "elasticsearch.k8s.elastic.co/cluster-name" = module.local-elasticsearch.cluster-name
      }
    }
  }
}

resource "kubernetes_service_v1" "services" {
  for_each = local.external_service_configs
  metadata {
    name      = "${each.key}-external"
    namespace = try(each.value.namespace, "default")
  }
  spec {
    selector = try(each.value.selector, {
      app = each.key
    })
    port {
      port        = each.value.port
      target_port = try(each.value.target_port, each.value.port)
      node_port   = each.value.node_port
    }
    type = "NodePort"
  }

}
