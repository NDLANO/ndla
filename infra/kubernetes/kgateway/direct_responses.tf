locals {
  test_robots_txt = <<-EOF
  User-agent: *
  Disallow: /
  EOF
  prod_robots_txt = <<-EOF
  User-agent: *
  Disallow: /
  Allow: /image-api/raw/*
  EOF

  robots_txt = {
    test    = local.test_robots_txt
    staging = local.test_robots_txt
    prod    = local.prod_robots_txt
  }[local.lookup_env]

  direct_responses = {
    grafana-metrics = {
      status = 404
      host   = var.host_helpers.grafana
      match  = { type = "PathPrefix", value = "/metrics" }
    }
    blogg = {
      enabled = local.lookup_env == "prod"
      status  = 410
      host    = var.host_helpers.blogg
      match   = { type = "PathPrefix", value = "/" }
    }
    bookstack-webconfig = {
      status = 404
      host   = var.host_helpers.bookstack_kvalitet
      match  = { type = "PathPrefix", value = "/web.config" }
    }
    api-robots-txt = {
      status           = 200
      body             = local.robots_txt
      host             = var.host_helpers.api_gateway
      match            = { type = "Exact", value = "/robots.txt" }
      response_headers = { "Content-Type" = "text/plain" }
    }
  }

  direct_response_routes = {
    for name, cfg in local.direct_responses : name => cfg
    if try(cfg.enabled, true)
  }
}

resource "kubectl_manifest" "direct_response_backend" {
  for_each   = local.direct_response_routes
  depends_on = [helm_release.kgateway-crds]

  yaml_body = yamlencode({
    apiVersion = "gateway.kgateway.dev/v1alpha1"
    kind       = "DirectResponse"
    metadata = {
      name      = "${each.key}-kgateway"
      namespace = local.kgateway_namespace
    }
    spec = merge(
      { status = each.value.status },
      try(each.value.body, null) != null ? { body = each.value.body } : {},
    )
  })
}

resource "kubectl_manifest" "direct_response_route" {
  for_each = local.direct_response_routes
  depends_on = [
    kubectl_manifest.kgateway_gateway,
    kubectl_manifest.kgateway_gateway_v2,
    kubectl_manifest.direct_response_backend,
  ]

  yaml_body = yamlencode({
    apiVersion = "gateway.networking.k8s.io/v1"
    kind       = "HTTPRoute"
    metadata = {
      name      = "${each.key}-kgateway"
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
          matches = [{ path = each.value.match }]
          filters = concat(
            length(try(each.value.response_headers, {})) > 0 ? [
              {
                type = "ResponseHeaderModifier"
                responseHeaderModifier = {
                  set = [for n, v in each.value.response_headers : { name = n, value = v }]
                }
              }
            ] : [],
            [
              {
                type = "ExtensionRef"
                extensionRef = {
                  group = "gateway.kgateway.dev"
                  kind  = "DirectResponse"
                  name  = "${each.key}-kgateway"
                }
              }
            ],
          )
        }
      ]
    }
  })
}
