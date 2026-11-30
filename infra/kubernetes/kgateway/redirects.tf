locals {
  redirects = {
    metrics = {
      from = "/metrics"
      to   = { path = "/404" }
      type = 301
      host = var.host_helpers.tld
    }
    editorial-frontend-metrics = {
      from = "/metrics"
      to   = { path = "/404" }
      type = 301
      host = var.host_helpers.editorialfrontend
    }
    forlarere = {
      from = "/forlarere"
      to   = { scheme = "https", host = "statisk.ndla.no", path = "/forlarere/" }
      type = 301
      host = var.host_helpers.tld
    }
    www = {
      from = "/"
      to   = { scheme = "https", host = var.host_helpers.tld }
      type = 301
      host = var.host_helpers.ndlafrontend
    }
    stier = {
      from = "/"
      to   = { scheme = "https", host = var.host_helpers.tld, path = "/minndla" }
      type = 301
      host = var.host_helpers.learningpathfrontend
    }
  }
}

resource "kubectl_manifest" "redirect_route" {
  for_each   = local.redirects
  depends_on = [kubectl_manifest.kgateway_gateway, kubectl_manifest.kgateway_gateway_v2]

  yaml_body = yamlencode({
    apiVersion = "gateway.networking.k8s.io/v1"
    kind       = "HTTPRoute"
    metadata = {
      name      = "redirect-${each.key}-kgateway"
      namespace = local.kgateway_namespace
    }
    spec = {
      parentRefs = [
        for gateway in local.edge_gateway_names : {
          name        = gateway
          namespace   = local.kgateway_namespace
          sectionName = "https"
        }
      ]
      hostnames = [each.value.host]
      rules = [
        {
          matches = [
            { path = { type = "PathPrefix", value = each.value.from } }
          ]
          filters = [
            {
              type = "RequestRedirect"
              requestRedirect = merge(
                { statusCode = each.value.type },
                try(each.value.to.scheme, null) != null ? { scheme = each.value.to.scheme } : {},
                try(each.value.to.host, null) != null ? { hostname = each.value.to.host } : {},
                try(each.value.to.path, null) != null ? {
                  path = {
                    type            = "ReplaceFullPath"
                    replaceFullPath = each.value.to.path
                  }
                } : {},
              )
            }
          ]
        }
      ]
    }
  })
}
