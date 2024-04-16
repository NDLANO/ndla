
locals {
  env_name = "test"
}

module "kubernetes" {
  source   = "../../kubernetes"
  env_name = local.env_name

  enable_bookstack  = true
  enable_matomo     = true
  new_elasticsearch = var.new_elasticsearch

  old_ingress_chart  = false
  disable_tf_ingress = false
}

resource "helm_release" "ndla-chart-museum" {
  name       = "honest-quokka"
  repository = module.kubernetes.helm_repositories.stable.url
  chart      = "chartmuseum"
  version    = "2.7.0"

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
