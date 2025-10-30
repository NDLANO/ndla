locals {
  cache_plugin_name                  = "cache-5m"
  long_cache_plugin_name             = "cache-15m"
  cached_content_types               = ["application/json", "application/xml", "text/html", "text/plain", "text/xml", "application/javascript", "text/css"]
  cached_content_types_with_charsets = flatten([for ct in local.cached_content_types : [ct, "${ct}; charset=utf-8"]])
}

resource "kubectl_manifest" "apicache" {
  depends_on = [helm_release.kong-ingress-controller]
  yaml_body = yamlencode({
    apiVersion = "configuration.konghq.com/v1"
    kind       = "KongPlugin"
    metadata = {
      name      = local.cache_plugin_name
      namespace = local.service_namespace
    }
    plugin = "proxy-cache"
    config = {
      strategy       = "memory"
      response_code  = [200, 302, 301]
      request_method = ["GET", "HEAD"]
      content_type   = local.cached_content_types_with_charsets
      vary_headers   = ["FeideAuthorization", "VersionHash"]
      cache_ttl      = 300
      cache_control  = true
    }
  })
}

resource "kubectl_manifest" "apicachelong" {
  depends_on = [helm_release.kong-ingress-controller]
  yaml_body = yamlencode({
    apiVersion = "configuration.konghq.com/v1"
    kind       = "KongPlugin"
    metadata = {
      name      = local.long_cache_plugin_name
      namespace = local.service_namespace
    }
    plugin = "proxy-cache"
    config = {
      strategy       = "memory"
      response_code  = [200, 302, 301]
      request_method = ["GET", "HEAD"]
      content_type   = local.cached_content_types_with_charsets
      vary_headers   = ["FeideAuthorization", "VersionHash"]
      cache_ttl      = 900
      cache_control  = true
    }
  })
}
