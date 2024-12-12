resource "helm_release" "ingress-controller" {
  depends_on = [
    helm_release.cert-manager
  ]

  chart = "ingress-nginx/ingress-nginx"
  name  = "ingress-nginx"

  version = "4.11.3"

  set {
    name  = "defaultBackend.replicaCount"
    value = local.ingressReplicaCount
  }

  set {
    name  = "controller.replicaCount"
    value = local.ingressReplicaCount
  }

  values = [
    file("${path.module}/ingress_controller_values.yaml")
  ]
}
