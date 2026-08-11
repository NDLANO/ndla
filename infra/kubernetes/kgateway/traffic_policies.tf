locals {
  rate_limit_tiers = {
    authenticated = {
      fill_interval   = "1s"
      max_tokens      = 5000
      tokens_per_fill = 5000
    }
    anonymous = {
      fill_interval   = "1s"
      max_tokens      = 1000
      tokens_per_fill = 1000
    }
  }

  traffic_policy_variants = {
    for k, v in local.kgateway_route_variants :
    k => merge(v, { rate_limit_tier = v.validate_jwt ? "authenticated" : "anonymous" })
    if !v.internal
  }
}

resource "kubectl_manifest" "traffic_policy" {
  for_each   = local.traffic_policy_variants
  depends_on = [kubectl_manifest.service_route]

  yaml_body = yamlencode({
    apiVersion = "gateway.kgateway.dev/v1alpha1"
    kind       = "TrafficPolicy"
    metadata = {
      name      = each.value.route_name
      namespace = each.value.service_namespace
    }
    spec = merge(
      {
        targetRefs = [
          {
            group = "gateway.networking.k8s.io"
            kind  = "HTTPRoute"
            name  = each.value.route_name
          }
        ]
        rateLimit = {
          local = {
            tokenBucket = {
              fillInterval  = local.rate_limit_tiers[each.value.rate_limit_tier].fill_interval
              maxTokens     = local.rate_limit_tiers[each.value.rate_limit_tier].max_tokens
              tokensPerFill = local.rate_limit_tiers[each.value.rate_limit_tier].tokens_per_fill
            }
          }
        }
        compression = {
          responseCompression = {}
        }
      },
      each.value.basic_auth_secret_ref != null ? {
        basicAuth = {
          secretRef = {
            name = each.value.basic_auth_secret_ref
          }
        }
      } : {},
      each.value.jwt_auth ? {} : {
        jwtAuth = {
          disable = {}
        }
      },
    )
  })
}
