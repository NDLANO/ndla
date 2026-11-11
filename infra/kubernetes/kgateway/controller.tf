locals {
  # renovate: datasource=docker depName=cr.kgateway.dev/kgateway-dev/charts/kgateway
  kgateway_version = "2.5.1"
}

resource "helm_release" "kgateway-crds" {
  name             = "kgateway-crds"
  chart            = "kgateway-crds"
  repository       = "oci://cr.kgateway.dev/kgateway-dev/charts"
  version          = local.kgateway_version
  namespace        = local.kgateway_namespace
  create_namespace = false
  wait             = true
}

resource "helm_release" "kgateway" {
  depends_on = [helm_release.kgateway-crds]

  name       = "kgateway"
  chart      = "kgateway"
  repository = "oci://cr.kgateway.dev/kgateway-dev/charts"
  version    = local.kgateway_version
  namespace  = local.kgateway_namespace

  values = [
    yamlencode({
      controller = {
        replicaCount = 2
        podDisruptionBudget = {
          minAvailable = 1
        }
      }
    })
  ]
}
