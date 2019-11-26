output "old-endpoint" {
  value = aws_elasticsearch_domain.es.endpoint
}

output "endpoint" {
  value = "${local.domain_name}-master.elasticsearch.svc.cluster.local:9200"
}