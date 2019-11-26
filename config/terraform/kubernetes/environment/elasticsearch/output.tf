output "endpoint" {
  value = "${local.domain_name}-master.elasticsearch.svc.cluster.local:9200"
}