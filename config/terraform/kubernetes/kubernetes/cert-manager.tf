locals {
  cert_manager_namespace = "cert-manager"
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
  count      = 1
  chart      = "cert-manager"
  name       = "cert-manager"
  namespace  = local.cert_manager_namespace
  repository = local.helm_repositories.jetstack.url
  version    = "v1.18.2"
  wait       = true

  set = [{
    name  = "crds.enabled"
    value = "true"
    }, {
    name  = "ingressShim.defaultIssuerName"
    value = "letsencrypt-staging"
    }, {
    name  = "ingressShim.defaultIssuerKind"
    value = "ClusterIssuer"
  }]
}

locals {
  staging_cluster_issuer = {
    apiVersion = "cert-manager.io/v1"
    kind       = "ClusterIssuer"
    metadata = {
      name = "letsencrypt-staging-cluster-issuer"
    }
    spec = {
      acme = {
        email = "ndla@knowit.no"
        privateKeySecretRef = {
          name = "letsencrypt-secret-staging-cluster-issuer"
        }
        server  = "https://acme-staging-v02.api.letsencrypt.org/directory"
        profile = "tlsserver"
        solvers = [
          {
            dns01 = {
              route53 = {
                region = "eu-west-1"
              }
            }
          },
        ]
      }
    }
  }

  prod_cluster_issuer = {
    apiVersion = "cert-manager.io/v1"
    kind       = "ClusterIssuer"
    metadata = {
      name = "letsencrypt-prod-cluster-issuer"
    }
    spec = {
      acme = {
        email = "ndla@knowit.no"
        privateKeySecretRef = {
          name = "letsencrypt-secret-prod-cluster-issuer"
        }
        server  = "https://acme-v02.api.letsencrypt.org/directory"
        profile = "tlsserver"
        solvers = [
          {
            dns01 = {
              route53 = {
                region = "eu-west-1"
              }
            }
          },
        ]
      }
    }
  }
}

resource "kubectl_manifest" "staging-cluster-issuer" {
  count      = local.aws_count
  depends_on = [helm_release.cert-manager]
  yaml_body  = yamlencode(local.staging_cluster_issuer)
}

resource "kubectl_manifest" "prod-cluster-issuer" {
  count      = local.aws_count
  depends_on = [helm_release.cert-manager]
  yaml_body  = yamlencode(local.prod_cluster_issuer)
}

resource "kubectl_manifest" "self-signed-issuer" {
  count      = local.is_aws ? 0 : 1
  depends_on = [helm_release.cert-manager]
  yaml_body = yamlencode({
    apiVersion = "cert-manager.io/v1"
    kind       = "ClusterIssuer"
    metadata = {
      name = "selfsigned-issuer"
    }
    spec = {
      selfSigned = {}
    }
  })
}

resource "kubectl_manifest" "root-ca-certificate" {
  count      = local.is_aws ? 0 : 1
  depends_on = [helm_release.cert-manager]
  yaml_body = yamlencode({

    apiVersion = "cert-manager.io/v1"
    kind       = "Certificate"
    metadata = {
      name      = "selfsigned-ca-cert"
      namespace = local.cert_manager_namespace
    }
    spec = {
      isCA       = true
      commonName = "selfsigned-root-certificate"
      secretName = "root-ca-secret"
      privateKey = {
        algorithm = "ECDSA"
        size      = 256
      }
      issuerRef = {
        name  = "selfsigned-issuer"
        kind  = "ClusterIssuer"
        group = "cert-manager.io"
      }

    }
  })
}

resource "kubectl_manifest" "ca-issuer" {
  count      = local.is_aws ? 0 : 1
  depends_on = [helm_release.cert-manager]
  yaml_body = yamlencode({
    apiVersion = "cert-manager.io/v1"
    kind       = "ClusterIssuer"
    metadata = {
      name = "ca-issuer"
    }
    spec = {
      ca = {
        secretName = "root-ca-secret"
      }
    }
  })
}

locals {
  letsencrypt_env       = "prod"
  ingressReplicaCount   = var.env_name == "test" ? "2" : "10"
  cluster_issuer_name   = local.is_aws ? "letsencrypt-${local.letsencrypt_env}-cluster-issuer" : "ca-issuer"
  cert_base_domain_name = replace("${var.env_name}.ndla.no", "prod.", "")
  cert_secret_name      = "letsencrypt-secret-${local.letsencrypt_env}-cert-secret"

  tld = var.env_name == "prod" ? "ndla.no" : "${var.env_name}.ndla.no"
  host_helpers = {
    tld                  = local.tld
    grafana              = "grafana.${local.tld}"
    api_gateway          = "api.${local.tld}"
    ndlafrontend         = "www.${local.tld}"
    editorialfrontend    = "ed.${local.tld}"
    learningpathfrontend = "stier.${local.tld}"
    chartrepo            = "charts.${local.tld}"
    bookstack_kvalitet   = "kvalitet.${local.tld}"
    matomo_domain        = "tall.${local.tld}"
    arena                = "arena.${local.tld}"
    airbyte              = "airbyte.${local.tld}"
    metabase_domain      = "metabase.${local.tld}"
    blogg                = "blogg.${local.tld}"
  }

  host_names = compact([
    local.tld,
    local.host_helpers.grafana,
    local.host_helpers.api_gateway,
    local.host_helpers.ndlafrontend,
    local.host_helpers.editorialfrontend,
    local.host_helpers.learningpathfrontend,
    local.host_helpers.bookstack_kvalitet,
    local.host_helpers.arena,
    local.host_helpers.airbyte,
    var.enable_matomo ? local.host_helpers.matomo_domain : null,
    var.enable_matomo ? local.host_helpers.metabase_domain : null,
    var.env_name == "test" ? local.host_helpers.chartrepo : null,
    var.env_name == "prod" ? "blogg.ndla.no" : null,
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
  count      = local.aws_count
  depends_on = [helm_release.cert-manager]
  yaml_body  = yamlencode(local.certificate)
}
