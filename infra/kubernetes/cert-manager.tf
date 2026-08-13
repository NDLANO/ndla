moved {
  from = helm_release.cert-manager[0]
  to   = helm_release.cert-manager
}

removed {
  from = kubectl_manifest.staging-cluster-issuer
  lifecycle {
    destroy = false
  }
}

removed {
  from = kubectl_manifest.prod-cluster-issuer
  lifecycle {
    destroy = false
  }
}

locals {
  // If you are hitting rate limits from LE, you can temporarily enable the 'staging' environment below. Otherwise,
  // 'prod' should always be used.
  // letsencrypt_env     = "staging"
  letsencrypt_env     = "prod"
  cluster_issuer_name = local.is_aws ? kubectl_manifest.cluster-issuer[local.letsencrypt_env].name : kubectl_manifest.ca-issuer[0].name

  tld = var.env_name == "prod" ? "ndla.no" : "${var.env_name}.ndla.no"
  host_helpers = {
    tld                  = local.tld
    grafana              = "grafana.${local.tld}"
    api_gateway          = "api.${local.tld}"
    images               = "images.${local.tld}"
    ndlafrontend         = "www.${local.tld}"
    editorialfrontend    = "ed.${local.tld}"
    learningpathfrontend = "stier.${local.tld}"
    bookstack_kvalitet   = "kvalitet.${local.tld}"
    matomo_domain        = "tall.${local.tld}"
    arena                = "arena.${local.tld}"
    airbyte              = "airbyte.${local.tld}"
    metabase_domain      = "metabase.${local.tld}"
    blogg                = "blogg.${local.tld}"
    edlib_hub            = "hub.h5p.${local.tld}"
    edlib_ca             = "ca.h5p.${local.tld}"
    edlib                = "h5p.${local.tld}"
  }
}

resource "kubernetes_namespace" "cert-manager-ns" {
  metadata {
    name = "cert-manager"
  }
}

resource "helm_release" "cert-manager" {
  chart      = "cert-manager"
  name       = "cert-manager"
  namespace  = kubernetes_namespace.cert-manager-ns.metadata[0].name
  repository = local.helm_repositories.jetstack.url
  version    = "v1.18.2"
  wait       = true
  values = [yamlencode({
    crds = {
      enabled = true
    }
    serviceAccount = {
      name = "cert-manager"
    }
  })]
}

resource "kubectl_manifest" "cluster-issuer" {
  for_each   = toset(local.is_aws ? ["staging", "prod"] : [])
  depends_on = [helm_release.cert-manager]
  yaml_body = yamlencode({
    apiVersion = "cert-manager.io/v1"
    kind       = "ClusterIssuer"
    metadata = {
      name = "letsencrypt-${each.value}-cluster-issuer"
    }
    spec = {
      acme = {
        email = "ndla@knowit.no"
        privateKeySecretRef = {
          name = "letsencrypt-secret-${each.value}-cluster-issuer"
        }
        server  = "https://acme-${each.value != "prod" ? format("%s-", each.value) : ""}v02.api.letsencrypt.org/directory"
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
  })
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
  count = local.is_aws ? 0 : 1
  yaml_body = yamlencode({

    apiVersion = "cert-manager.io/v1"
    kind       = "Certificate"
    metadata = {
      name      = "selfsigned-ca-cert"
      namespace = helm_release.cert-manager.namespace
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
