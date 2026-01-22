resource "helm_release" "ingress-controller" {
  count = local.aws_count
  depends_on = [
    helm_release.cert-manager
  ]

  chart      = "ingress-nginx"
  name       = "ingress-nginx"
  repository = local.helm_repositories.ingress-nginx.url

  version = "4.12.1"

  set = [{
    name  = "defaultBackend.replicaCount"
    value = local.ingressReplicaCount
    }, {
    name  = "controller.replicaCount"
    value = local.ingressReplicaCount
  }]

  values = [
    file("${path.module}/ingress_controller_values.yaml")
  ]
}
