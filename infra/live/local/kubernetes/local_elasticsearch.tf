module "local-elasticsearch" {
  depends_on              = [module.kubernetes.eck-operator-name]
  source                  = "../../../catalog/modules/kubernetes/elasticsearch-multi"
  component_name          = "shared"
  elasticsearch_namespace = module.kubernetes.elasticsearch-ns-name
  env_name                = "local"
  single_node             = true
  eck_status              = true
  es-java-opts            = "-Xmx1g -Xms1g"
  resources               = {}
}
