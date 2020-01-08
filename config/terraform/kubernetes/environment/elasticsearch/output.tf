output "endpoint" {
  value = "${local.domain_name}-np-master.elasticsearch.svc.cluster.local:9200"
}