output "endpoint" {
  value = "${local.domain_name}-7-master.${var.elasticsearch_namespace}.svc.cluster.local:9200"
}
