resource "helm_release" "linkerd-install" {
  count      = var.enabled == true ? 1 : 0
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
  count = var.enabled == true ? 1 : 0
  name  = "dashboard-ingress"
  chart = "linkerd-dashboard-ingress"

  namespace = "linkerd"

  version = "0.0.15"

  repository          = var.repositories.ndla-charts.url
  repository_username = var.repositories.ndla-charts.username
  repository_password = var.repositories.ndla-charts.password

  set {
    name  = "env"
    value = var.env_name
  }
}

data "kubernetes_service" "dashboard_service" {
  count = var.enabled == true ? 1 : 0
  metadata {
    name      = "dashboard-ingress-nginx-ingress-controller"
    namespace = "linkerd"
  }
}

resource "helm_release" "linkerd-dashboard-ingress" {
  chart = "linkerd-dashboard-ingress"
  name = "linkerd-dashingress"
  namespace = "linkerd"
  repository = var.repositories.ndla-charts.url
  repository_username = var.repositories.ndla-charts.username
  repository_password = var.repositories.ndla-charts.password

  version = "0.0.17"

  set {
    name = "env"
    value = var.env_name
  }

  set {
    name = "secretName"
    value = "linkerd-dashboard-certificate"
  }

  set {
    name = "clusterIssuerName"
    value = "letsencrypt-prod-cluster-issuer"
  }
}
