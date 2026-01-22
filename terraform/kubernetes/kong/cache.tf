locals {
  cache_dictionary_name              = "kong_proxy_cache"
  cached_content_types               = ["application/json", "application/xml", "text/html", "text/plain", "text/xml", "application/javascript", "text/css"]
  cached_content_types_with_charsets = flatten([for ct in local.cached_content_types : [ct, "${ct}; charset=utf-8"]])


  base_cache_configs = {
    "5m"  = { ttl = 300 }
    "15m" = { ttl = 900 }
  }

  cache_configs = {
    for k, v in local.base_cache_configs :
    k => merge(v, { plugins = ["cache-${k}", "cache-${k}-header"] })
  }
}

resource "kubectl_manifest" "apicaches" {
  depends_on = [helm_release.kong-ingress-controller]
  for_each   = local.cache_configs
  yaml_body = yamlencode({
    apiVersion = "configuration.konghq.com/v1"
    kind       = "KongPlugin"
    metadata = {
      name      = "cache-${each.key}"
      namespace = local.service_namespace
    }
    plugin = "proxy-cache"
    config = {
      strategy = "memory"
      memory = {
        dictionary_name = local.cache_dictionary_name
      }
      response_code  = [200, 302, 301]
      request_method = ["GET", "HEAD"]
      content_type   = local.cached_content_types_with_charsets
      vary_headers   = ["FeideAuthorization", "VersionHash"]
      cache_ttl      = each.value.ttl
      cache_control  = true
    }
  })
}

resource "kubectl_manifest" "cache_header" {
  depends_on = [helm_release.kong-ingress-controller]
  for_each   = local.cache_configs
  yaml_body = yamlencode({
    apiVersion = "configuration.konghq.com/v1"
    kind       = "KongPlugin"
    metadata = {
      name      = "cache-${each.key}-header"
      namespace = local.service_namespace
    }
    plugin = "response-transformer"
    config = {
      add = { headers = ["Cache-Control: public, max-age=${each.value.ttl}"] }
    }
  })
}
