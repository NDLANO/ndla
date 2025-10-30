resource "kubernetes_service_v1" "client_node_service" {
  metadata {
    name      = local.cluster_name
    namespace = var.elasticsearch_namespace
  }
  spec {
    port {
      name        = "https"
      port        = 9200
      target_port = 9200
    }
    selector = var.single_node ? {
      "elasticsearch.k8s.elastic.co/cluster-name" = local.cluster_name
      } : {
      "elasticsearch.k8s.elastic.co/cluster-name"   = local.cluster_name
      "elasticsearch.k8s.elastic.co/node-master"    = "false"
      "elasticsearch.k8s.elastic.co/node-data"      = "false"
      "elasticsearch.k8s.elastic.co/node-ingest"    = "false"
      "elasticsearch.k8s.elastic.co/node-ml"        = "false"
      "elasticsearch.k8s.elastic.co/node-transform" = "false"
    }
  }
}
