output "endpoint" {
  value = "${local.domain_name}-np-master.${var.elasticsearch_namespace}.svc.cluster.local:9200"
}

output "endpoint-new" {
  value = "${local.domain_name}-7-master.${var.elasticsearch_namespace}.svc.cluster.local:9200"
}
