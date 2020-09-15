resource "kubernetes_namespace" "cert-manager-ns" {
  metadata {
    name = "cert-manager"
    labels = {
      "certmanager.k8s.io/disable-validation" = "true"
    }
  }
}

resource "helm_release" "cert-manager" {
  chart = "cert-manager"
  name = "cert-manager"
  namespace = "cert-manager"
  repository = local.helm_repositories.jetstack.url

  set {
    name = "installCRDs"
    value = "false"
  }

  set {
    name = "ingressShim.defaultIssuerName"
    value = "letsencrypt-staging"
  }

  set {

    name = "ingressShim.defaultIssuerKind"
    value = "ClusterIssuer"
  }
  set {

    name = "ingressShim.defaultACMEChallengeType"
    value = "dns01"
  }

  set {
    name = "ingressShim.defaultACMEDNS01ChallengeProvider"
    value = "route53"
  }

}

resource "helm_release" "cluster-issuer" {
  chart = "ndla-cert-manager"
  name = "cluster-issuer"
  namespace = "cert-manager"
  repository = local.helm_repositories.ndla-charts.url
  repository_username = local.helm_repositories.ndla-charts.username
  repository_password = local.helm_repositories.ndla-charts.password
}
