resource "kubernetes_namespace" "cert-manager-ns" {
  metadata {
    name = "cert-manager"
    labels = {
      "certmanager.k8s.io/disable-validation" = "true"
    }
  }
}

resource "helm_release" "cert-manager" {
  chart      = "cert-manager"
  name       = "cert-manager"
  namespace  = "cert-manager"
  repository = local.helm_repositories.jetstack.url
  version    = "v1.0.1"

  set {
    name  = "installCRDs"
    value = "true"
  }

  set {
    name  = "ingressShim.defaultIssuerName"
    value = "letsencrypt-staging"
  }

  set {

    name  = "ingressShim.defaultIssuerKind"
    value = "ClusterIssuer"
  }
  set {

    name  = "ingressShim.defaultACMEChallengeType"
    value = "dns01"
  }

  set {
    name  = "ingressShim.defaultACMEDNS01ChallengeProvider"
    value = "route53"
  }

}

resource "helm_release" "cluster-issuer" {
  chart               = "ndla-cert-manager"
  name                = "cluster-issuer"
  namespace           = "cert-manager"
  repository          = local.helm_repositories.ndla-charts.url
  repository_username = local.helm_repositories.ndla-charts.username
  repository_password = local.helm_repositories.ndla-charts.password
  version             = "0.0.14"
}

locals {
  letsencrypt_env     = "prod"
  ingressReplicaCount = var.env_name == "test" ? "2" : "10"
}

# TODO: Delete this when dns is moved to new ingress
resource "helm_release" "ndla-ingress" {
  chart               = "ndla-ingress"
  name                = "ndla-mainingress"
  repository          = local.helm_repositories.ndla-charts.url
  repository_username = local.helm_repositories.ndla-charts.username
  repository_password = local.helm_repositories.ndla-charts.password

  version = "0.0.22"

  set {
    name  = "env"
    value = var.env_name
  }

  set {
    name  = "nginx-ingress.defaultBackend.replicaCount"
    value = local.ingressReplicaCount
  }

  set {
    name  = "nginx-ingress.controller.replicaCount"
    value = local.ingressReplicaCount
  }

  set {
    name  = "secretName"
    value = "letsencrypt-secret-${local.letsencrypt_env}-cluster-issuer"
  }

  set {
    name  = "clusterIssuerName"
    value = "letsencrypt-${local.letsencrypt_env}-cluster-issuer"
  }
}

resource "helm_release" "ingress" {
  chart               = "ndla-ingress"
  name                = "ndla-ingress-nginx"
  repository          = local.helm_repositories.ndla-charts.url
  repository_username = local.helm_repositories.ndla-charts.username
  repository_password = local.helm_repositories.ndla-charts.password

  version = "0.0.29"

  set {
    name  = "env"
    value = var.env_name
  }

  set {
    name  = "ingress-nginx.defaultBackend.replicaCount"
    value = local.ingressReplicaCount
  }

  set {
    name  = "ingress-nginx.controller.replicaCount"
    value = local.ingressReplicaCount
  }

  set {
    name  = "secretName"
    value = "letsencrypt-secret-${local.letsencrypt_env}-cert-secret"
  }

  set {
    name  = "clusterIssuerName"
    value = "letsencrypt-${local.letsencrypt_env}-cluster-issuer"
  }
}
