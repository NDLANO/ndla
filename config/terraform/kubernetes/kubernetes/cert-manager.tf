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
  version    = "v1.9.1"
  wait       = true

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

resource "kubernetes_manifest" "staging-cluster-issuer" {
  manifest = {
    "apiVersion" = "cert-manager.io/v1"
    "kind"       = "ClusterIssuer"
    "metadata" = {
      "name" = "letsencrypt-staging-cluster-issuer"
    }
    "spec" = {
      "acme" = {
        "email" = "ndla@knowit.no"
        "privateKeySecretRef" = {
          "name" = "letsencrypt-secret-staging-cluster-issuer"
        }
        "server" = "https://acme-staging-v02.api.letsencrypt.org/directory"
        "solvers" = [
          {
            "dns01" = {
              "route53" = {
                "region" = "eu-west-1"
              }
            }
          },
        ]
      }
    }
  }
}

resource "kubernetes_manifest" "prod-cluster-issuer" {
  manifest = {
    "apiVersion" = "cert-manager.io/v1"
    "kind"       = "ClusterIssuer"
    "metadata" = {
      "name" = "letsencrypt-prod-cluster-issuer"
    }
    "spec" = {
      "acme" = {
        "email" = "ndla@knowit.no"
        "privateKeySecretRef" = {
          "name" = "letsencrypt-secret-prod-cluster-issuer"
        }
        "server" = "https://acme-v02.api.letsencrypt.org/directory"
        "solvers" = [
          {
            "dns01" = {
              "route53" = {
                "region" = "eu-west-1"
              }
            }
          },
        ]
      }
    }
  }
}

locals {
  letsencrypt_env     = "prod"
  ingressReplicaCount = var.env_name == "test" ? "2" : "10"
}

resource "helm_release" "ingress" {

  depends_on = [
    helm_release.cert-manager
  ]

  chart               = "ndla-ingress"
  name                = "ndla-ingress-nginx"
  repository          = local.helm_repositories.ndla-charts.url
  repository_username = local.helm_repositories.ndla-charts.username
  repository_password = local.helm_repositories.ndla-charts.password

  version = "0.0.65"

  set {
    name  = "env"
    value = var.env_name
  }

  set {
    name  = "enableMatomo"
    value = var.enable_matomo ? "true" : "false"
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
