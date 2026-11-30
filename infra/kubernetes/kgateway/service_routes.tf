locals {
  airbyte_namespace         = "airbyte-v2"
  airbyte_basic_auth_secret = "airbyte-auth"

  kgateway_services = {
    api-documentation   = { paths = ["/"] }
    article-api         = { paths = ["/article-api"], openapi = true }
    audio-api           = { paths = ["/audio-api"], openapi = true }
    concept-api         = { paths = ["/concept-api"], openapi = true }
    draft-api           = { paths = ["/draft-api"], openapi = true }
    editorial-frontend  = { paths = ["/"], hosts = [var.host_helpers.editorialfrontend] }
    frontpage-api       = { paths = ["/frontpage-api"], openapi = true }
    graphql-api         = { paths = ["/graphql-api"] }
    image-api           = { paths = ["/image-api"], openapi = true, extra_hosts = [var.host_helpers.images] }
    learningpath-api    = { paths = ["/learningpath-api"], openapi = true }
    myndla-api          = { paths = ["/myndla-api"], openapi = true }
    ndla-frontend       = { paths = ["/"], hosts = [var.host_helpers.tld] }
    oembed-proxy        = { paths = ["/oembed-proxy"], openapi = true }
    search-api          = { paths = ["/search-api"], openapi = true }
    taxonomy-api        = { paths = ["/taxonomy"], openapi = true, strip_path = true }
    edlib               = { enabled = var.enable_edlib, paths = ["/"], hosts = [var.host_helpers.edlib] }
    edlib-hub           = { enabled = var.enable_edlib, paths = ["/"], hosts = [var.host_helpers.edlib_hub] }
    edlib-contentauthor = { enabled = var.enable_edlib, paths = ["/"], hosts = [var.host_helpers.edlib_ca] }

    bookstack = { paths = ["/"], hosts = [var.host_helpers.bookstack_kvalitet], jwt_auth = false }
    matomo    = { enabled = var.enable_matomo, paths = ["/"], hosts = [var.host_helpers.matomo_domain], jwt_auth = false }
    metabase  = { enabled = var.enable_matomo, paths = ["/"], hosts = [var.host_helpers.metabase_domain], jwt_auth = false }
    nodebb    = { paths = ["/"], hosts = [var.host_helpers.arena], jwt_auth = false }

    airbyte = {
      enabled               = var.enable_matomo
      service_name          = "airbyte-v2-airbyte-server-svc"
      service_namespace     = local.airbyte_namespace
      service_port          = 8001
      paths                 = ["/"]
      hosts                 = [var.host_helpers.airbyte]
      jwt_auth              = false
      basic_auth_secret_ref = local.airbyte_basic_auth_secret
    }

    airbyte-connector = {
      enabled               = var.enable_matomo
      service_name          = "airbyte-v2-airbyte-connector-builder-server-svc"
      service_namespace     = local.airbyte_namespace
      paths                 = ["/api/v1/connector_builder/"]
      hosts                 = [var.host_helpers.airbyte]
      jwt_auth              = false
      basic_auth_secret_ref = local.airbyte_basic_auth_secret
    }

    grafana = {
      service_name      = "monitoring-stack-grafana"
      service_namespace = "monitoring"
      paths             = ["/"]
      hosts             = [var.host_helpers.grafana]
      jwt_auth          = false
    }
  }

  kgateway_service_routes = {
    for name, cfg in local.kgateway_services :
    name => {
      service_name          = try(cfg.service_name, name)
      service_namespace     = try(cfg.service_namespace, local.service_namespace)
      service_port          = try(cfg.service_port, 80)
      paths                 = cfg.paths
      hostnames             = concat(try(cfg.hosts, [var.host_helpers.api_gateway]), try(cfg.extra_hosts, []))
      strip_path            = try(cfg.strip_path, false)
      basic_auth_secret_ref = try(cfg.basic_auth_secret_ref, null)
      jwt_auth              = try(cfg.jwt_auth, true)
      internal_eligible     = try(cfg.hosts, null) == null
    }
    if try(cfg.enabled, true)
  }

  auth_route_variants = {
    for name, route in local.kgateway_service_routes :
    "${name}-auth" => merge(route, {
      route_name      = "${name}-auth-kgateway"
      parent_gateways = local.edge_gateway_names
      parent_section  = "https"
      validate_jwt    = true
      internal        = false
    })
    if route.jwt_auth
  }

  anon_route_variants = {
    for name, route in local.kgateway_service_routes :
    "${name}-anon" => merge(route, {
      route_name      = "${name}-anon-kgateway"
      parent_gateways = local.edge_gateway_names
      parent_section  = "https"
      validate_jwt    = false
      internal        = false
    })
  }

  internal_route_variants = {
    for name, route in local.kgateway_service_routes :
    "${name}-internal" => merge(route, {
      route_name      = "${name}-internal-kgateway"
      parent_gateways = [local.internal_gateway_name]
      parent_section  = "http"
      hostnames       = []
      validate_jwt    = false
      internal        = true
    })
    if route.internal_eligible
  }

  kgateway_route_variants = merge(
    local.auth_route_variants,
    local.anon_route_variants,
    local.internal_route_variants,
  )
}

resource "kubectl_manifest" "service_route" {
  depends_on = [
    kubectl_manifest.kgateway_gateway,
    kubectl_manifest.kgateway_gateway_v2,
    kubectl_manifest.kgateway_internal_gateway,
  ]
  for_each = local.kgateway_route_variants

  yaml_body = yamlencode({
    apiVersion = "gateway.networking.k8s.io/v1"
    kind       = "HTTPRoute"
    metadata = {
      name      = each.value.route_name
      namespace = each.value.service_namespace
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
      rules = [
        {
          matches = [
            for p in each.value.paths : merge(
              { path = { type = "PathPrefix", value = p } },
              each.value.validate_jwt ? {
                headers = [
                  {
                    name  = local.jwt_sub_header
                    type  = "RegularExpression"
                    value = ".+"
                  }
                ]
              } : {}
            )
          ]
          filters = each.value.strip_path ? [
            {
              type = "URLRewrite"
              urlRewrite = {
                path = {
                  type               = "ReplacePrefixMatch"
                  replacePrefixMatch = "/"
                }
              }
            }
          ] : []
          backendRefs = [
            {
              name = each.value.service_name
              kind = "Service"
              port = each.value.service_port
            }
          ]
        }
      ]
    }
  })
}
