
locals {
  env_name = "test"
}

module "kubernetes" {
  source   = "../../kubernetes"
  env_name = local.env_name

  max_additional_cluster_nodes = 14

  enable_bookstack  = true
  enable_matomo     = true
  new_elasticsearch = var.new_elasticsearch
}

resource "helm_release" "ndla-chart-museum" {
  name       = "honest-quokka"
  repository = module.kubernetes.helm_repositories.chartmuseum.url
  chart      = "chartmuseum"
  version    = "3.10.3"

  values = [
    <<EOF
env:
  open:
    STORAGE: amazon
    STORAGE_AMAZON_BUCKET: chart-repository.ndla
    STORAGE_AMAZON_PREFIX:
    STORAGE_AMAZON_REGION: eu-west-1
    DISABLE_API: false
  existingSecret: ndla-chartmuseum-secrets
  existingSecretMappings:
    BASIC_AUTH_USER: BASIC_AUTH_USERNAME
    BASIC_AUTH_PASS: BASIC_AUTH_PASSWORD

service:
  servicename: ndla-chartmuseum
EOF
  ]

}
