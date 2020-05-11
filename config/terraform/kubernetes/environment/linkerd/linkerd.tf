resource "helm_release" "linkerd-install" {
  name       = "linkerd"
  chart      = "linkerd2"
  repository = "https://helm.linkerd.io/stable"
  version    = "2.7.1"

  set {
    name  = "identity.issuer.crtExpiry"
    value = "2120-01-01T00:00:00Z"
  }

  set_sensitive {
    name  = "global.identityTrustAnchorsPEM"
    value = file("${path.module}/certificate/ca.crt")
  }

  set_sensitive {
    name  = "identity.issuer.tls.crtPEM"
    value = file("${path.module}/certificate/issuer.crt")
  }

  set_sensitive {
    name  = "identity.issuer.tls.keyPEM"
    value = file("${path.module}/certificate/issuer.key")
  }

  values = [
    file("${path.module}/values-ha.yaml")
  ]
}

resource "helm_release" "linkerd-dashboard" {
  name  = "dashboard-ingress"
  chart = "linkerd-dashboard-ingress"

  namespace = "linkerd"

  version = "0.0.11"

  repository          = var.repositories.ndla-charts.url
  repository_username = var.repositories.ndla-charts.username
  repository_password = var.repositories.ndla-charts.password

  set {
    name  = "env"
    value = var.env_name
  }
}

data "kubernetes_service" "dashboard_service" {
  depends_on = [helm_release.linkerd-dashboard]
  metadata {
    name = "dashboard-ingress-nginx-ingress-controller"
    namespace = "linkerd"
  }
}