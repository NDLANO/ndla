locals {
  rate_limits = {
    "very-high" = {
      second = 5000
      minute = 300000
      hour   = 18000000
    }
    "extra-high" = {
      second = 500
      minute = 30000
      hour   = 1800000
    }
    "high" = {
      second = 100
      minute = 6000
      hour   = 360000
    }
    "medium" = {
      second = 50
      minute = 3000
      hour   = 108000
    }
    "low" = {
      second = 5
      minute = 300
      hour   = 18000
    }
    anonymous = {
      second = 1000
      minute = 600000
      hour   = 3600000
    }
  }

  redis_host = local.environment.api_gateway_redis_host

  redis_config = {
    port = 6379
    host = local.redis_host
  }

  // Build a KongPlugin manifest for each rate limit tier
  rate_limiting_plugins = {
    for name, limits in local.rate_limits : name => {
      apiVersion = "configuration.konghq.com/v1"
      kind       = "KongPlugin"
      metadata = {
        name      = "rate-limiting-${name}"
        namespace = local.service_namespace
        annotations = {
          "kubernetes.io/ingress.class" = "kong"
        }
      }
      plugin = "rate-limiting"
      config = merge(limits, {
        policy = "redis"
        redis  = local.redis_config
      })
    }
  }
}

resource "kubectl_manifest" "rate_limiting" {
  depends_on = [helm_release.kong-ingress-controller]
  for_each   = local.rate_limiting_plugins
  yaml_body  = yamlencode(each.value)
}
