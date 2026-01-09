locals {
  service_namespace = "default"

  internal_gateway_hosts = [
    "kong-gateway-proxy.kong.svc.cluster.local",
    "internal-kong-proxy.kong.svc.cluster.local"
  ]

  api_gateway_hosts = concat([
    var.host_helpers.api_gateway,
  ], local.internal_gateway_hosts)

  api_services = {
    graphql-api-secured = {
      service_name = "graphql-api"
      secured      = true
      paths        = ["/graphql-api"]
    }

    article-api-secured = {
      service_name = "article-api"
      cache        = true
      secured      = true
      paths        = ["/article-api"]
    }

    article-api-open = {
      service_name = "article-api"
      cache        = true
      openapi      = true
      paths        = ["/article-api/api-docs"]
    }

    concept-api-secured = {
      service_name = "concept-api"
      secured      = true
      cache        = true
      paths        = ["/concept-api"]
    }

    concept-api-open = {
      service_name = "concept-api"
      cache        = true
      openapi      = true
      paths        = ["/concept-api/api-docs"]
    }

    draft-api-secured = {
      service_name = "draft-api"
      cache        = false
      secured      = true
      paths        = ["/draft-api"]
    }

    draft-api-open = {
      service_name = "draft-api"
      cache        = true
      openapi      = true
      paths        = ["/draft-api/api-docs"]
    }

    audio-api-secured = {
      service_name = "audio-api"
      cache        = true
      secured      = true
      paths        = ["/audio-api"]
    }

    audio-api-open = {
      service_name = "audio-api"
      cache        = true
      openapi      = true
      paths        = ["/audio-api/api-docs"]
    }

    image-api-secured = {
      service_name = "image-api"
      cache        = true
      secured      = true
      paths        = ["/image-api"]
    }

    image-api-open = {
      service_name = "image-api"
      cache        = false
      openapi      = true
      paths        = ["/image-api/api-docs"]
    }

    image-api-raw-id = {
      service_name = "image-api-raw"
      cache        = false
      secured      = false
      matches = concat([
        {
          path = {
            type  = "PathPrefix"
            value = "/image-api/raw/id/"
          }
        }
      ])
      extra_plugins = ["flag-download-query", "add-download-header"]
    }

    image-api-raw = {
      service_name = "image-api-raw"
      cache        = false
      secured      = false
      matches = [
        {
          path = {
            type  = "PathPrefix"
            value = "/image-api/raw"
          }
          headers = [
            # NOTE: This is a semi-hacky way to only match requests with queries to image-api
            #       Requests that has query-parameters will match the `image-api-raw-s3` service in `external_services.tf`
            #       This header is being set by the "mark-queries-with-header" plugin defined in `add_query_header.tf`
            {
              name  = "X-Has-Query"
              value = "true"
            }
          ]
        }
      ]
      extra_plugins = ["flag-download-query", "add-download-header"]
    }

    learningpath-api-secured = {
      service_name = "learningpath-api"
      cache        = false
      secured      = true
      paths        = ["/learningpath-api"]
    }

    learningpath-api-open = {
      service_name = "learningpath-api"
      cache        = true
      openapi      = true
      paths        = ["/learningpath-api/api-docs"]
    }

    oembed-proxy-secured = {
      service_name = "oembed-proxy"
      cache        = true
      secured      = true
      paths        = ["/oembed-proxy"]
    }

    oembed-proxy-open = {
      service_name = "oembed-proxy"
      cache        = true
      openapi      = true
      paths        = ["/oembed-proxy/api-docs"]
    }

    search-api-secured = {
      service_name = "search-api"
      cache        = false
      secured      = true
      paths        = ["/search-api"]
    }

    search-api-open = {
      service_name = "search-api"
      cache        = true
      openapi      = true
      paths        = ["/search-api/api-docs"]
    }

    frontpage-api-secured = {
      service_name = "frontpage-api"
      cache        = false
      secured      = true
      paths        = ["/frontpage-api"]
    }

    frontpage-api-open = {
      service_name = "frontpage-api"
      cache        = true
      openapi      = true
      paths        = ["/frontpage-api/api-docs"]
    }

    myndla-api-secured = {
      service_name = "myndla-api"
      cache        = true
      secured      = true
      paths        = ["/myndla-api"]
    }

    myndla-api-open = {
      service_name = "myndla-api"
      cache        = true
      openapi      = true
      paths        = ["/myndla-api/api-docs"]
    }

    taxonomy-api-secured = {
      service_name = "taxonomy-api"
      cache        = "15m"
      secured      = true
      strip_path   = true
      paths        = ["/taxonomy"]
    }

    taxonomy-api-open = {
      service_name  = "taxonomy-api"
      cache         = true
      openapi       = true
      paths         = ["/taxonomy/api-docs"]
      extra_plugins = ["taxonomy-api-api-docs-strip-path"]
    }

    api-documentation = {
      service_name = "api-documentation"
      cache        = true
      paths        = ["/"]
    }

    robots-txt = {
      # Dummy service, not used since the request is terminated by the kong-plugin
      service_name  = "api-documentation"
      cache         = true
      paths         = ["/robots.txt"]
      extra_plugins = ["robots-txt-termination"]
    }

    ndla-frontend = {
      service_name = "ndla-frontend"
      cache        = false
      paths        = ["/"]
      secured      = false
      hosts        = [var.host_helpers.tld]
    }

    ndla-frontend-nocache = {
      service_name = "ndla-frontend"
      cache        = false
      paths        = ["/minndla", "/login", "/logout"]
      regex_paths  = ["/[a-z]+/minndla", "/[a-z]+/login", "/[a-z]+/logout"]
      secured      = false
      hosts        = [var.host_helpers.tld]
    }

    editorial-frontend = {
      service_name = "editorial-frontend"
      cache        = false
      paths        = ["/"]
      secured      = false
      hosts        = [var.host_helpers.editorialfrontend]
    }

    om-rss-xml = {
      service_name  = "article-api"
      cache         = true
      regex_paths   = ["/om/(.*)/rss.xml"]
      hosts         = [var.host_helpers.tld]
      extra_plugins = ["om-ndla-xml-rewrite"]
    }

    grafana = {
      service_name      = "monitoring-stack-grafana"
      service_namespace = "monitoring"
      cache             = false
      cors              = false
      correlation_id    = false
      paths             = ["/"]
      hosts             = [var.host_helpers.grafana]
    }

    nodebb = {
      service_name   = "nodebb"
      cache          = false
      cors           = false
      correlation_id = false
      paths          = ["/"]
      hosts          = [var.host_helpers.arena]
    }

    airbyte = {
      enabled           = var.enable_matomo
      service_name      = "airbyte-v2-airbyte-server-svc"
      service_port      = 8001
      service_namespace = local.airbyte_namespace
      cache             = false
      cors              = false
      correlation_id    = false
      paths             = ["/"]
      hosts             = [var.host_helpers.airbyte]
      extra_plugins     = ["airbyte-basic-auth"]
    }

    airbyte-connector = {
      enabled           = var.enable_matomo
      service_name      = "airbyte-v2-airbyte-connector-builder-server-svc"
      service_port      = 80
      service_namespace = local.airbyte_namespace
      cache             = false
      cors              = false
      correlation_id    = false
      paths             = ["/api/v1/connector_builder/"]
      hosts             = [var.host_helpers.airbyte]
      extra_plugins     = ["airbyte-basic-auth"]
    }

    bookstack = {
      service_name   = "bookstack"
      cache          = false
      cors           = false
      correlation_id = false
      paths          = ["/"]
      hosts          = [var.host_helpers.bookstack_kvalitet]
    }

    matomo = {
      enabled        = var.enable_matomo
      cache          = false
      cors           = false
      correlation_id = false
      paths          = ["/"]
      service_name   = "matomo"
      hosts          = [var.host_helpers.matomo_domain]
    }

    metabase = {
      enabled        = var.enable_matomo
      cache          = false
      cors           = false
      correlation_id = false
      paths          = ["/"]
      service_name   = "metabase"
      hosts          = [var.host_helpers.metabase_domain]
    }

    chartmuseum = {
      enabled      = var.env_name == "test"
      cache        = false
      cors         = false
      paths        = ["/"]
      service_name = "ndla-chartmuseum"
      service_port = 8080
      hosts        = [var.host_helpers.chartrepo]
    }
  }

  // NOTE: Intermediate data structure to expand api_services into internal and external routes
  api_routes = flatten([
    for name, config in local.api_services : (
      try(config.enabled, true) == false ? [] :
      try(config.hosts, null) == null ? [
        // NOTE: No custom hosts defined, create both internal and external routes
        {
          service_name      = name
          config            = config
          name_suffix       = "external"
          hostnames         = [var.host_helpers.api_gateway]
          extra_annotations = {}
        },
        {
          service_name = name
          config       = config
          name_suffix  = "internal"
          hostnames    = local.internal_gateway_hosts
          extra_annotations = {
            "konghq.com/protocols" = "http,https"
          }
        }
        ] : [
        // NOTE: Custom hosts explicitly defined, create only one route with those hosts
        {
          service_name      = name
          config            = config
          name_suffix       = ""
          hostnames         = config.hosts
          extra_annotations = {}
        }
      ]
    )
  ])

  service_data = {
    for route in local.api_routes : format(
      "%s-%s%s-route",
      route.service_name,
      try(route.config.secured, false) == true ? "secured" : "open",
      length(route.name_suffix) > 0 ? "-${route.name_suffix}" : ""
      ) => {
      apiVersion = "gateway.networking.k8s.io/v1"
      kind       = "HTTPRoute"
      metadata = {
        name = format(
          "%s-%s%s-route",
          route.service_name,
          try(route.config.secured, false) == true ? "secured" : "open",
          length(route.name_suffix) > 0 ? "-${route.name_suffix}" : ""
        )
        namespace = try(route.config.service_namespace, local.service_namespace)
        annotations = merge({
          "konghq.com/plugins" = join(", ", compact(concat([
            try(route.config.correlation_id, true) == false ? null : "correlation-id",
            try(route.config.cors, true) == false ? null : "cors",
            try(route.config.secured, false) ? "jwt" : null
            ],
            try(route.config.extra_plugins, []),
            try(lookup(local.cache_configs, try(route.config.cache, false) == true ? "5m" : try(route.config.cache, false), { plugins = [] }).plugins)
          ))),
          "konghq.com/protocols"                  = "https",
          "konghq.com/https-redirect-status-code" = "301",
          "konghq.com/strip-path"                 = tostring(try(route.config.strip_path, false)),
        }, route.extra_annotations, try(route.config.annotations, {}))
      }
      spec = {
        parentRefs = [
          {
            name        = local.gateway_name
            namespace   = local.kong_namespace
            sectionName = "https"
          }
        ]
        hostnames = route.hostnames
        rules = [{
          matches = concat(
            try([for p in route.config.paths : {
              path = {
                type  = "PathPrefix"
                value = p
              }
            }], []),
            try([for rp in route.config.regex_paths : {
              path = {
                type  = "RegularExpression"
                value = rp
              }
            }], []),
            try(route.config.matches, [])
          )
          filters = try(route.config.filters, [])
          backendRefs = [{
            name      = route.config.service_name
            namespace = try(route.config.service_namespace, local.service_namespace)
            port      = try(route.config.service_port, 80)
            kind      = "Service"
          }]
        }]
      }
    }
  }
}

resource "kubectl_manifest" "api-services" {
  for_each   = local.service_data
  yaml_body  = yamlencode(each.value)
  depends_on = [helm_release.kong-ingress-controller]
}
