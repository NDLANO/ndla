# https://www.elastic.co/guide/en/cloud-on-k8s/current/index.html
resource "helm_release" "elastic-eck" {
  chart            = "eck-operator"
  version          = "3.6.0"
  namespace        = "elastic-system"
  create_namespace = true
  repository       = "https://helm.elastic.co"
  name             = "elastic-operator"
}
