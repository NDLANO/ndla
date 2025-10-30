resource "kubernetes_namespace_v1" "goldilocks-namespace" {
  metadata {
    name = "goldilocks"
  }
}

resource "helm_release" "goldilocks" {
  count      = local.aws_count # TODO: Consider this locally later
  name       = "goldilocks"
  repository = local.helm_repositories.fairwinds.url
  chart      = "goldilocks"
  namespace  = kubernetes_namespace_v1.goldilocks-namespace.metadata.0.name
  version    = "8.0.2"

  set = [{
    name  = "vpa.enabled"
    value = "true"
  }]
}
