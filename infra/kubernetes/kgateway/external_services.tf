locals {
  external_services = {
    grep = {
      external_host = "data.udir.no"
      paths         = ["/grep"]
      strip_path    = true
    }

    github = {
      external_host = "api.github.com"
      paths         = ["/repos"]
      strip_path    = false
    }

    arena = {
      external_host = {
        test    = "arena.test.ndla.no"
        staging = "arena.staging.ndla.no"
        prod    = "arena.ndla.no"
      }[local.lookup_env]
      paths      = ["/groups"]
      strip_path = true
    }

    audio-files = {
      external_host = "${var.environment.audio-api-s3-bucket-name}.s3.amazonaws.com"
      paths         = ["/audio/files/"]
      strip_path    = true
      downloadable  = true
    }

    sitemap-s3 = {
      external_host = "${local.lookup_env}.sitemap.ndla.s3.amazonaws.com"
      regex_paths   = ["/sitemap(.*)"]
      strip_path    = false
      hostnames     = [var.host_helpers.tld]
      downloadable  = true
    }

    files-s3 = {
      external_host = "${var.environment.article-api-attachments-s3-bucket-name}.s3.amazonaws.com"
      paths         = ["/files"]
      strip_path    = true
      downloadable  = true
    }
  }

  external_public_route_variants = {
    for name, cfg in local.external_services :
    "${name}-public" => merge(cfg, {
      backend_name    = "${name}-external"
      route_name      = "${name}-external-kgateway"
      parent_gateways = local.edge_gateway_names
      parent_section  = "https"
      hostnames       = try(cfg.hostnames, [var.host_helpers.api_gateway])
    })
  }

  external_internal_route_variants = {
    for name, cfg in local.external_services :
    "${name}-internal" => merge(cfg, {
      backend_name    = "${name}-external"
      route_name      = "${name}-external-internal-kgateway"
      parent_gateways = [local.internal_gateway_name]
      parent_section  = "http"
      hostnames       = []
    })
    if try(cfg.hostnames, null) == null
  }

  external_route_variants = merge(
    local.external_public_route_variants,
    local.external_internal_route_variants,
  )
}

resource "kubectl_manifest" "external_backend" {
  for_each   = local.external_services
  depends_on = [helm_release.kgateway-crds]

  yaml_body = yamlencode({
    apiVersion = "gateway.kgateway.dev/v1alpha1"
    kind       = "Backend"
    metadata = {
      name      = "${each.key}-external"
      namespace = local.kgateway_namespace
    }
    spec = {
      type = "Static"
      static = {
        hosts = [
          {
            host = each.value.external_host
            port = 443
          }
        ]
      }
    }
  })
}

resource "kubectl_manifest" "external_backend_tls" {
  for_each = local.external_services
  depends_on = [
    helm_release.kgateway-crds,
    kubectl_manifest.external_backend,
  ]

  yaml_body = yamlencode({
    apiVersion = "gateway.kgateway.dev/v1alpha1"
    kind       = "BackendConfigPolicy"
    metadata = {
      name      = "${each.key}-external-tls"
      namespace = local.kgateway_namespace
    }
    spec = {
      targetRefs = [
        {
          group = "gateway.kgateway.dev"
          kind  = "Backend"
          name  = "${each.key}-external"
        }
      ]
      tls = {
        sni                     = each.value.external_host
        wellKnownCACertificates = "System"
      }
    }
  })
}

resource "kubectl_manifest" "external_route" {
  for_each = local.external_route_variants
  depends_on = [
    kubectl_manifest.kgateway_gateway,
    kubectl_manifest.kgateway_gateway_v2,
    kubectl_manifest.kgateway_internal_gateway,
    kubectl_manifest.external_backend,
  ]

  yaml_body = yamlencode({
    apiVersion = "gateway.networking.k8s.io/v1"
    kind       = "HTTPRoute"
    metadata = {
      name      = each.value.route_name
      namespace = local.kgateway_namespace
    }
    spec = {
      parentRefs = [
        for gateway in each.value.parent_gateways : {
          name        = gateway
          namespace   = local.kgateway_namespace
          sectionName = each.value.parent_section
        }
      ]
      hostnames = each.value.hostnames
      rules = [for download in try(each.value.downloadable, false) ? [true, false] : [false] : {
        matches = [
          for path in concat(
            [for p in try(each.value.paths, []) : { type = "PathPrefix", value = p }],
            [for rp in try(each.value.regex_paths, []) : { type = "RegularExpression", value = rp }],
            ) : merge(
            { path = path },
            download ? { queryParams = [{ type = "RegularExpression", name = "download", value = ".*" }] } : {},
          )
        ]
        filters = concat(
          [
            {
              type = "URLRewrite"
              urlRewrite = merge(
                { hostname = each.value.external_host },
                each.value.strip_path ? {
                  path = {
                    type               = "ReplacePrefixMatch"
                    replacePrefixMatch = "/"
                  }
                } : {}
              )
            },
            {
              type = "RequestHeaderModifier"
              requestHeaderModifier = {
                set = [{ name = "Referer", value = "ndla_proxy" }]
              }
            },
          ],
          download ? [{
            type = "ResponseHeaderModifier"
            responseHeaderModifier = {
              set = [{ name = "Content-Disposition", value = "attachment" }]
            }
          }] : [],
        )
        backendRefs = [
          {
            group = "gateway.kgateway.dev"
            kind  = "Backend"
            name  = each.value.backend_name
          }
        ]
      }]
    }
  })
}
