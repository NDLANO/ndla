locals {
  external_service = {
    grep = {
      host       = "data.udir.no"
      paths      = ["/grep"]
      cache      = "long"
      strip_path = true
    }
    github = {
      host       = "api.github.com"
      paths      = ["/repos"]
      strip_path = false
      cache      = true
    }
    arena = {
      cache      = false
      strip_path = true
      host = {
        test    = "arena.test.ndla.no"
        staging = "arena.staging.ndla.no"
        prod    = "arena.ndla.no"
      }[local.lookup_env]
      paths         = ["/groups"]
      upstream_path = "/api"
    }

    audio-files = {
      correlation_id = false
      s3             = true
      strip_path     = true
      paths          = ["/audio/files/"]
      host           = "${local.environment.audio-api-s3-bucket-name}.s3.amazonaws.com"
      extra_plugins  = ["flag-download-query", "add-download-header"]
    }

    sitemap-s3 = {
      correlation_id = false
      s3             = true
      strip_path     = false
      regex_paths    = ["/sitemap(.*)"]
      host           = "${local.lookup_env}.sitemap.ndla.s3.amazonaws.com"
      extra_plugins  = ["flag-download-query", "add-download-header"]
      hosts          = [var.host_helpers.tld]
    }

    files-s3 = {
      correlation_id = false
      s3             = true
      strip_path     = true
      paths          = ["/files"]
      host           = "${local.environment.article-api-attachments-s3-bucket-name}.s3.amazonaws.com"
      extra_plugins  = ["flag-download-query", "add-download-header"]
    }

    image-api-raw-s3 = {
      correlation_id = false
      s3             = true
      strip_path     = true
      paths          = ["/image-api/raw"]
      host           = "${local.environment.image-api-s3-bucket-name}.s3.amazonaws.com"
      extra_plugins  = ["flag-download-query", "add-download-header"]
    }

  }
}

resource "kubernetes_service" "external-services" {
  for_each = local.external_service
  metadata {
    name      = each.key
    namespace = local.service_namespace
    annotations = {
      "konghq.com/protocol"    = "https"
      "konghq.com/host-header" = each.value.host
    }
  }
  spec {
    type          = "ExternalName"
    external_name = each.value.host
    port {
      name        = "https"
      port        = 443
      target_port = 443
    }
  }
}

resource "kubectl_manifest" "external-routes" {
  depends_on = [helm_release.kong-ingress-controller]
  for_each   = local.external_service
  yaml_body = yamlencode({
    apiVersion = "gateway.networking.k8s.io/v1"
    kind       = "HTTPRoute"
    metadata = {
      name      = "${each.key}-route"
      namespace = local.service_namespace
      annotations = {
        "konghq.com/plugins" = join(", ", compact(concat([
          try(each.value.s3, false) == true ? "${each.key}-s3-plugin" : null,
          try(each.value.correlation_id, true) == true ? "correlation-id" : null,
          try(each.value.cors, null) == false ? null : "cors",
          ],
          try(each.value.extra_plugins, []),
          try(lookup(local.cache_configs, try(each.value.cache, false) == true ? "5m" : try(each.value.cache, false), { plugins = [] }).plugins)
        ))),
        "konghq.com/preserve-host"    = "false"
        "konghq.com/strip-path"       = tostring(try(each.value.strip_path, false)),
        "kubernetes.io/ingress.class" = "kong"
      }
    }
    spec = {
      parentRefs = [{
        name        = local.gateway_name
        namespace   = local.kong_namespace
        sectionName = "https"
      }]
      hostnames = try(each.value.hosts, local.api_gateway_hosts)
      rules = [{
        matches = concat(try([for p in each.value.paths : {
          path = {
            type  = "PathPrefix"
            value = p
          }
          }], []),
          try([for rp in each.value.regex_paths : {
            path = {
              type  = "RegularExpression"
              value = rp
            }
        }], []))
        backendRefs = [{
          name      = each.key
          namespace = local.service_namespace
          kind      = "Service"
          port      = 443
        }]
      }]
    }
  })
}

resource "kubectl_manifest" "s3-plugins" {
  depends_on = [helm_release.kong-ingress-controller]
  for_each = {
    for name, svc in local.external_service : name => {
      apiVersion = "configuration.konghq.com/v1"
      kind       = "KongPlugin"
      metadata = {
        name      = "${name}-s3-plugin"
        namespace = local.service_namespace
        annotations = {
          "konghq.com/preserve-host"    = "false"
          "kubernetes.io/ingress.class" = "kong"
        }
      }
      plugin = "request-transformer"
      config = {
        remove = {
          headers = ["Host", "Referer"]
        }
        add = {
          headers = [
            "Referer: ndla_proxy",
            "Host: ${svc.host}"
          ]
        }
      }
    } if try(svc.s3, false) == true
  }

  yaml_body = yamlencode(each.value)
}
