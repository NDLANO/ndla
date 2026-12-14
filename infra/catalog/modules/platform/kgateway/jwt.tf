locals {
  auth0_issuer_host = {
    test    = "login.test.ndla.no"
    staging = "login.staging.ndla.no"
    prod    = "login.ndla.no"
  }[local.lookup_env]
  auth0_legacy_issuer_host = {
    test    = "ndla-test.eu.auth0.com"
    staging = "ndla-staging.eu.auth0.com"
    prod    = "ndla.eu.auth0.com"
  }[local.lookup_env]
  auth0_issuer        = "https://${local.auth0_issuer_host}/"
  auth0_legacy_issuer = "https://${local.auth0_legacy_issuer_host}/"
  auth0_jwks_url      = "${local.auth0_issuer}.well-known/jwks.json"
  auth0_backend_name  = "auth0-jwks"

  jwt_providers = {
    main   = local.auth0_issuer
    legacy = local.auth0_legacy_issuer
  }

  jwt_extension_name = "ndla-auth0-jwt"

  jwt_sub_header = "X-Jwt-Sub"
}

resource "kubectl_manifest" "auth0_backend" {
  depends_on = [helm_release.kgateway-crds]

  yaml_body = yamlencode({
    apiVersion = "gateway.kgateway.dev/v1alpha1"
    kind       = "Backend"
    metadata = {
      name      = local.auth0_backend_name
      namespace = local.kgateway_namespace
    }
    spec = {
      type = "Static"
      static = {
        hosts = [
          {
            host = local.auth0_issuer_host
            port = 443
          }
        ]
      }
    }
  })
}

resource "kubectl_manifest" "auth0_backend_tls" {
  depends_on = [helm_release.kgateway-crds, kubectl_manifest.auth0_backend]

  yaml_body = yamlencode({
    apiVersion = "gateway.kgateway.dev/v1alpha1"
    kind       = "BackendConfigPolicy"
    metadata = {
      name      = "${local.auth0_backend_name}-tls"
      namespace = local.kgateway_namespace
    }
    spec = {
      targetRefs = [
        {
          group = "gateway.kgateway.dev"
          kind  = "Backend"
          name  = local.auth0_backend_name
        }
      ]
      tls = {
        sni                     = local.auth0_issuer_host
        wellKnownCACertificates = "System"
      }
    }
  })
}

resource "kubectl_manifest" "jwt_extension" {
  depends_on = [
    helm_release.kgateway-crds,
    kubectl_manifest.auth0_backend,
    kubectl_manifest.auth0_backend_tls,
  ]

  yaml_body = yamlencode({
    apiVersion = "gateway.kgateway.dev/v1alpha1"
    kind       = "GatewayExtension"
    metadata = {
      name      = local.jwt_extension_name
      namespace = local.kgateway_namespace
    }
    spec = {
      jwt = {
        validationMode = "AllowMissing"
        providers = [
          for name, issuer in local.jwt_providers : {
            name         = name
            issuer       = issuer
            forwardToken = true
            claimsToHeaders = [
              {
                name   = "sub"
                header = local.jwt_sub_header
              }
            ]
            jwks = {
              remote = {
                url           = local.auth0_jwks_url
                cacheDuration = "24h" // Default of 5 minutes caused issues with Auth0 closing connection.
                backendRef = {
                  group     = "gateway.kgateway.dev"
                  kind      = "Backend"
                  name      = local.auth0_backend_name
                  namespace = local.kgateway_namespace
                }
              }
            }
          }
        ]
      }
    }
  })
}
