# This file contains node port services for every service we want to access externally from the cluster.
locals {
  external_service_configs = {
    postgres = {
      port      = 5432
      node_port = 31020
      selector = {
        app = "postgres"
      }
    }
    valkey = {
      port      = local.local_valkey_port
      node_port = 31021
      selector = {
        app = "valkey"
      }
    }
    elasticsearch = {
      namespace = module.kubernetes.elasticsearch-ns-name
      port      = 9200
      node_port = 31022
      selector = {
        "elasticsearch.k8s.elastic.co/cluster-name" = module.local-elasticsearch.cluster-name
      }
    }
    mysql = {
      port      = 3306
      node_port = 31036
      selector = {
        app = "mysql"
      }
    }

    article-api         = { node_port = 31023 }
    audio-api           = { node_port = 31024 }
    concept-api         = { node_port = 31025 }
    draft-api           = { node_port = 31026 }
    frontpage-api       = { node_port = 31027 }
    image-api           = { node_port = 31028 }
    learningpath-api    = { node_port = 31029 }
    myndla-api          = { node_port = 31030 }
    oembed-proxy        = { node_port = 31031 }
    search-api          = { node_port = 31032 }
    taxonomy-api        = { node_port = 31033 }
    edlib-hub           = { node_port = 31034 }
    edlib-contentauthor = { node_port = 31035 }
  }
}

resource "kubernetes_service_v1" "services" {
  for_each = local.external_service_configs
  metadata {
    name      = "${each.key}-external"
    namespace = try(each.value.namespace, "default")
  }
  spec {
    # The apis in the monolith all run in its pod, each on its own port.
    selector = try(each.value.selector, {
      component = contains(keys(module.kubernetes.monolith_ports), each.key) ? "monolith" : each.key
    })
    port {
      port        = try(each.value.port, 80)
      target_port = try(each.value.target_port, each.value.port, lookup(module.kubernetes.monolith_ports, each.key, 80))
      node_port   = each.value.node_port
    }
    type = "NodePort"
  }

}
