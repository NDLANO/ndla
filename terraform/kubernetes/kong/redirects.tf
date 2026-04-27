
locals {
  redirects = {
    metrics = {
      from = "/metrics"
      to   = "/404"
      type = 301
      host = var.host_helpers.tld
    }
    grafana-metrics = {
      from = "/metrics"
      to   = "/"
      type = 404
      host = var.host_helpers.grafana
    }
    forlarere = {
      from = "/forlarere"
      to   = "https://statisk.ndla.no/forlarere/"
      type = 301
      host = var.host_helpers.tld
    }
    www = {
      from               = "/"
      to                 = "https://${var.host_helpers.tld}"
      type               = 301
      host               = var.host_helpers.ndlafrontend
      keep_incoming_path = true
    }
    blogg = {
      enabled = local.lookup_env == "prod"
      from    = "/"
      to      = "https://${var.host_helpers.tld}"
      type    = 410
      host    = var.host_helpers.blogg
    }
    stier = {
      from = "/"
      to   = "https://${var.host_helpers.tld}/minndla"
      type = 301
      host = var.host_helpers.learningpathfrontend
    }
    webconfigworkaraoundmakehelsecertstopcomplaining = {
      from = "/web.config"
      to   = "/"
      type = 404
      host = var.host_helpers.bookstack_kvalitet
    }
  }

  redirect_plugins = {
    for name, config in local.redirects : name => {
      apiVersion = "configuration.konghq.com/v1"
      kind       = "KongPlugin"
      metadata = {
        name      = "redirect-${name}"
        namespace = local.service_namespace
      }
      plugin = "redirect"
      config = {
        keep_incoming_path = try(config.keep_incoming_path, false)
        location           = startswith(config.to, "http") ? config.to : "https://${config.host}${config.to}"
        status_code        = config.type
      }
    } if try(config.enabled, true) == true
  }

  redirect_http_routes = {
    for name, config in local.redirects : name => {
      apiVersion = "gateway.networking.k8s.io/v1"
      kind       = "HTTPRoute"
      metadata = {
        name      = "redirect-${name}-route"
        namespace = local.service_namespace
        annotations = {
          "konghq.com/plugins" = join(", ", compact([
            "redirect-${name}",
            try(config.cors, true) == false ? null : "cors"
          ]))
        }
      }
      spec = {
        parentRefs = [
          {
            name        = kubectl_manifest.kong_gateway.name
            namespace   = local.kong_namespace
            sectionName = "https"
          }
        ]
        hostnames = try(config.host, null) != null ? [config.host] : [var.host_helpers.api_gateway]
        rules = [{
          matches = [
            {
              path = {
                type  = "PathPrefix"
                value = config.from
              }
            }
          ]
          backendRefs = []
        }]
      }
    } if try(config.enabled, true) == true
  }
}

resource "kubectl_manifest" "redirect-plugins" {
  depends_on = [helm_release.kong-ingress-controller]
  for_each   = local.redirect_plugins
  yaml_body  = yamlencode(each.value)
}

resource "kubectl_manifest" "redirect-http-routes" {
  depends_on = [helm_release.kong-ingress-controller]
  for_each   = local.redirect_http_routes
  yaml_body  = yamlencode(each.value)
}
