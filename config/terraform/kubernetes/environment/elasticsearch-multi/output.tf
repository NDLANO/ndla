output "endpoint" {
  value = "${local.cluster_name}-client.${var.elasticsearch_namespace}.svc.cluster.local:9200"
}
