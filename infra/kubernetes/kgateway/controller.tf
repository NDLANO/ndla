locals {
  kgateway_version = "2.4.2"
}

resource "helm_release" "kgateway-crds" {
  name             = "kgateway-crds"
  chart            = "kgateway-crds"
  repository       = var.helm_repositories.kgateway.url
  version          = local.kgateway_version
  namespace        = local.kgateway_namespace
  create_namespace = false
  wait             = true
}

resource "helm_release" "kgateway" {
  depends_on = [helm_release.kgateway-crds]

  name       = "kgateway"
  chart      = "kgateway"
  repository = var.helm_repositories.kgateway.url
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
