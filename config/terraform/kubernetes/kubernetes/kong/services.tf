locals {
  service_namespace = "default"
  # TODO: Finn ut hvordan vi løser lokalt setup?
  #       Kanskje vi bare genererer yaml-filer fra terraform og bruker gammelt oppsett?
  #       Alternativt lokal kubernetes?

  api_gateway_hosts = [
    var.host_helpers.api_gateway,
    "kong-gateway-proxy.kong.svc.cluster.local"
  ]

  api_services = {
    graphql-api-secured = {
      service_name = "graphql-api"
      secured      = true
      paths        = ["/graphql-api"]
    }

    article-api-secured = {
      service_name = "article-api"
      cache        = true
      paths        = ["/article-api"]
    }

    article-api-open = {
      service_name = "article-api"
      cache        = true
      paths        = ["/article-api/api-docs"]
    }

    concept-api-secured = {
      service_name = "concept-api"
      cache        = true
      paths        = ["/concept-api"]
    }

    concept-api-open = {
      service_name = "concept-api"
      cache        = true
      paths        = ["/concept-api/api-docs"]
    }

    draft-api-secured = {
      service_name = "draft-api"
      cache        = false
      paths        = ["/draft-api"]
    }

    draft-api-open = {
      service_name = "draft-api"
      cache        = true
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
      paths        = ["/audio-api/api-docs"]
    }

    image-api-secured = {
      service_name = "image-api"
      cache        = false
      secured      = true
      paths        = ["/image-api"]
    }

    image-api-open = {
      service_name = "image-api"
      cache        = false
      paths        = ["/image-api/api-docs"]
    }

    image-api-raw = {
      service_name  = "image-api"
      cache         = false
      secured       = true
      paths         = ["/image-api/raw"]
      extra_plugins = ["flag-download-query", "add-download-header"]
    }

    learningpath-api-secured = {
      service_name = "learningpath-api"
      cache        = false
      paths        = ["/learningpath-api"]
    }

    learningpath-api-open = {
      service_name = "learningpath-api"
      cache        = true
      paths        = ["/learningpath-api/api-docs"]
    }

    oembed-proxy-secured = {
      service_name = "oembed-proxy"
      cache        = true
      secured      = true
      paths        = ["/oembed"]
    }

    oembed-proxy-open = {
      service_name = "oembed-proxy"
      cache        = true
      paths        = ["/oembed/api-docs"]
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
      paths        = ["/myndla-api/api-docs"]
    }

    taxonomy-api-secured = {
      service_name = "taxonomy-api"
      cache        = "long"
      secured      = true
      strip_path   = true
      paths        = ["/taxonomy"]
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
      cache        = true
      paths        = ["/"]
      secured      = false
      hosts        = [var.host_helpers.tld, var.host_helpers.ndlafrontend]
    }

    ndla-frontend-nocache = {
      service_name = "ndla-frontend"
      cache        = false
      paths        = ["/minndla", "/login", "/logout"]
      regex_paths  = ["/[a-z]+/minndla", "/[a-z]+/login", "/[a-z]+/logout"]
      secured      = false
      hosts        = [var.host_helpers.tld, var.host_helpers.ndlafrontend]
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
      hosts         = [var.host_helpers.tld, var.host_helpers.ndlafrontend]
      extra_plugins = ["om-ndla-xml-rewrite"]
    }

    learningpath-frontend = {
      service_name = "learningpath-frontend"
      cache        = true
      secured      = false
      hosts        = [var.host_helpers.learningpathfrontend]
      paths        = ["/"]
    }

    learningpath-frontend-nocache = {
      service_name = "learningpath-frontend"
      cache        = true
      hosts        = [var.host_helpers.learningpathfrontend]
      paths        = ["/minside", "/learningpaths/new", "/pinterest-proxy/", "/login/silent-callback"]
      regex_paths = [
        "/lti/[0-9a-zA-Z]+/step/[0-9a-zA-Z]+",
        "/lti/[0-9a-zA-Z]+/step/new",
        "/learningpaths/[0-9a-zA-Z]+/edit",
        "/learningpaths/[0-9a-zA-Z]+/step/[0-9a-zA-Z]+/edit",
        "/learningpaths/[0-9a-zA-Z]+/step/new",
        "/learningpaths/[0-9a-zA-Z]+/step/sort"
      ]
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

  service_data = {
    for name, config in local.api_services : name => {
      apiVersion = "gateway.networking.k8s.io/v1"
      kind       = "HTTPRoute"
      metadata = {
        name      = "${name}-${try(config.secured, false) == true ? "secured" : "open"}-route"
        namespace = try(config.service_namespace, local.service_namespace)
        annotations = merge({
          "konghq.com/plugins" = join(", ", compact(concat([
            try(config.correlation_id, true) == false ? null : "correlation-id",
            try(config.cors, true) == false ? null : "cors",
            try(config.cache, false) != false ? (config.cache == "long" ? "cache-15m" : "cache-5m") : null,
            try(config.secured, false) ? "jwt" : null
          ], try(config.extra_plugins, [])))),
          "konghq.com/strip-path" = tostring(try(config.strip_path, false)),
        }, try(config.annotations, {}))
      }
      spec = {
        parentRefs = [
          {
            name        = local.gateway_name
            namespace   = local.kong_namespace
            sectionName = "https"
          }
        ]
        hostnames = try(config.hosts, null) != null ? config.hosts : local.api_gateway_hosts
        rules = [{
          matches = concat(
            try([for p in config.paths : {
              path = {
                type  = "PathPrefix"
                value = p
              }
            }], []),
            try([for rp in config.regex_paths : {
              path = {
                type  = "RegularExpression"
                value = rp
              }
            }], [])
          )
          filters = try(config.filters, [])
          backendRefs = [{
            name      = config.service_name
            namespace = try(config.service_namespace, local.service_namespace)
            port      = try(config.service_port, 80)
            kind      = "Service"
          }]
        }]
      }
    } if try(config.enabled, true) != false
  }
}

resource "kubectl_manifest" "api-services" {
  for_each  = local.service_data
  yaml_body = yamlencode(each.value)
}
