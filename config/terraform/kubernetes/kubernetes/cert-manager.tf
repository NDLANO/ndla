terraform {
  required_providers {
    kubectl = {
      source = "alekc/kubectl"
    }
  }
}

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
  letsencrypt_env       = "prod"
  ingressReplicaCount   = var.env_name == "test" ? "2" : "10"
  cluster_issuer_name   = "letsencrypt-${local.letsencrypt_env}-cluster-issuer"
  cert_base_domain_name = replace("${var.env_name}.ndla.no", "prod.", "")
  cert_secret_name      = "letsencrypt-secret-${local.letsencrypt_env}-cert-secret"
}

resource "helm_release" "ingress" {
  depends_on = [
    helm_release.cert-manager
  ]

  chart               = local.old_ingress_chart ? "ndla-ingress" : "${path.module}/../../../charts/ndla-ingress"
  name                = "ndla-ingress-nginx"
  repository          = local.old_ingress_chart ? local.helm_repositories.ndla-charts.url : null
  repository_username = local.old_ingress_chart ? local.helm_repositories.ndla-charts.username : null
  repository_password = local.old_ingress_chart ? local.helm_repositories.ndla-charts.password : null

  version = local.old_ingress_chart ? "0.0.74" : "1.1.1"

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

locals {
  host_helpers = {
    api_gateway                  = replace("${var.env_name}.api.ndla.no", "prod.", "")
    ndlafrontendfriendly         = replace("www.${var.env_name}.api.ndla.no", "prod.", "")
    ndlafrontend                 = replace("ndla-frontend.${var.env_name}.api.ndla.no", "prod.", "")
    editorialfrontend            = replace("editorial-frontend.${var.env_name}.api.ndla.no", "prod.", "")
    editorialfrontendfriendly    = replace("ed.${var.env_name}.api.ndla.no", "prod.", "")
    learningpathfrontendfriendly = replace("stier.${var.env_name}.api.ndla.no", "prod.", "")
    learningpathfrontend         = replace("learningpath-frontend.${var.env_name}.api.ndla.no", "prod.", "")
    listingfrontend              = replace("listing-frontend.${var.env_name}.api.ndla.no", "prod.", "")
    listingfrontendfriendly      = replace("liste.${var.env_name}.api.ndla.no", "prod.", "")
    chartrepo                    = replace("charts.${var.env_name}.api.ndla.no", "prod.", "")

    tld_new                          = replace("${var.env_name}.ndla.no", "prod.", "")
    grafana                          = replace("grafana.${var.env_name}.ndla.no", "prod.", "")
    api_gateway_new                  = replace("api.${var.env_name}.ndla.no", "prod.", "")
    ndlafrontendfriendly_new         = replace("www.${var.env_name}.ndla.no", "prod.", "")
    ndlafrontend_new                 = replace("ndla-frontend.${var.env_name}.ndla.no", "prod.", "")
    editorialfrontend_new            = replace("editorial-frontend.${var.env_name}.ndla.no", "prod.", "")
    editorialfrontendfriendly_new    = replace("ed.${var.env_name}.ndla.no", "prod.", "")
    learningpathfrontendfriendly_new = replace("stier.${var.env_name}.ndla.no", "prod.", "")
    learningpathfrontend_new         = replace("learningpath-frontend.${var.env_name}.ndla.no", "prod.", "")
    listingfrontend_new              = replace("listing-frontend.${var.env_name}.ndla.no", "prod.", "")
    listingfrontendfriendly_new      = replace("liste.${var.env_name}.ndla.no", "prod.", "")
    chartrepo_new                    = replace("charts.${var.env_name}.ndla.no", "prod.", "")
    bookstack_kvalitet               = replace("kvalitet.${var.env_name}.ndla.no", "prod.", "")
    ff_main_for_redirect             = replace("ff.ndla.no", "prod.", "")
    ff_www_for_redirect              = replace("www.ff.ndla.no", "prod.", "")
    ff_stier_for_redirect            = replace("stier.ff.ndla.no", "prod.", "")
    ff_liste_for_redirect            = replace("liste.ff.ndla.no", "prod.", "")
    ff_ed_for_redirect               = replace("ed.ff.ndla.no", "prod.", "")
    ff_ed_api_for_redirect           = replace("ed.ff.api.ndla.no", "prod.", "")
    matomo_domain                    = replace("tall.${var.env_name}.ndla.no", "prod.", "")
    grupper                          = replace("grupper.${var.env_name}.ndla.no", "prod.", "")
    airbyte                          = replace("airbyte.${var.env_name}.ndla.no", "prod.", "")
    metabase_domain                  = replace("metabase.${var.env_name}.ndla.no", "prod.", "")
  }

  host_names = compact([
    local.host_helpers.api_gateway,
    local.host_helpers.ndlafrontend,
    local.host_helpers.ndlafrontendfriendly,
    local.host_helpers.editorialfrontend,
    local.host_helpers.editorialfrontendfriendly,
    local.host_helpers.learningpathfrontend,
    local.host_helpers.learningpathfrontendfriendly,
    local.host_helpers.listingfrontend,
    local.host_helpers.listingfrontendfriendly,
    local.host_helpers.tld_new,
    local.host_helpers.grafana,
    local.host_helpers.api_gateway_new,
    local.host_helpers.ndlafrontend_new,
    local.host_helpers.ndlafrontendfriendly_new,
    local.host_helpers.editorialfrontend_new,
    local.host_helpers.editorialfrontendfriendly_new,
    local.host_helpers.learningpathfrontend_new,
    local.host_helpers.learningpathfrontendfriendly_new,
    local.host_helpers.listingfrontend_new,
    local.host_helpers.listingfrontendfriendly_new,
    local.host_helpers.bookstack_kvalitet,
    local.host_helpers.grupper,
    local.host_helpers.airbyte,
    var.enable_matomo ? local.host_helpers.matomo_domain : null,
    var.enable_matomo ? local.host_helpers.metabase_domain : null,
    var.env_name == "prod" ? local.host_helpers.ff_main_for_redirect : null,
    var.env_name == "prod" ? local.host_helpers.ff_www_for_redirect : null,
    var.env_name == "prod" ? local.host_helpers.ff_stier_for_redirect : null,
    var.env_name == "prod" ? local.host_helpers.ff_liste_for_redirect : null,
    var.env_name == "prod" ? local.host_helpers.ff_ed_for_redirect : null,
    var.env_name == "prod" ? local.host_helpers.ff_ed_api_for_redirect : null,
    var.env_name == "test" ? local.host_helpers.chartrepo : null,
    var.env_name == "test" ? local.host_helpers.chartrepo_new : null,
  ])

  certificate = {
    apiVersion = "cert-manager.io/v1"
    kind       = "Certificate"
    metadata = {
      name      = "ndla-ingress-ndla-ingress-nginx-certificate"
      namespace = "default"
    }
    spec = {
      secretName = local.cert_secret_name
      dnsNames   = local.host_names
      issuerRef = {
        name = local.cluster_issuer_name
        kind = "ClusterIssuer"
      }
    }
  }
}

resource "kubectl_manifest" "shared-certificate" {
  count     = local.disable_tf_ingress ? 0 : 1
  yaml_body = yamlencode(local.certificate)
}
