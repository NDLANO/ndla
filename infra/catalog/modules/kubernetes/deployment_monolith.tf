locals {
  monolith_component = "monolith"

  # The ports the apis listen on in the monolith (`MonolithApp` in backend/monolith). The apis' Services point at these
  # when the monolith is enabled.
  monolith_ports = {
    (local.component_names.article_api)      = 30002
    (local.component_names.audio_api)        = 30014
    (local.component_names.concept_api)      = 30018
    (local.component_names.draft_api)        = 30022
    (local.component_names.frontpage_api)    = 30025
    (local.component_names.image_api)        = 30001
    (local.component_names.learningpath_api) = 30008
    (local.component_names.myndla_api)       = 30026
    (local.component_names.oembed_proxy)     = 30009
    (local.component_names.search_api)       = 30021
    (local.component_names.taxonomy_api)     = 5000
  }
  monolith_taxonomy_management_port = 5001
  monolith_gateway_port             = 30080

  # The monolith isn't released to ECR yet: build it with `ndla deploy k3d-ndlalocal monolith`.
  monolith_image = "ndla/monolith:SNAPSHOT"

  # Each api's own config maps and secrets, prefixed with its scope (`ARTICLE_API__`) so the apis don't read each
  # other's. Config that all apis share is mounted without a prefix below.
  monolith_scoped_env = {
    (local.component_names.article_api)      = { config_maps = ["article-api-config"], secrets = ["article-api-database", "article-api-secrets"] }
    (local.component_names.audio_api)        = { config_maps = ["audio-api-config"], secrets = ["audio-api-secrets", "audio-api-database"] }
    (local.component_names.concept_api)      = { config_maps = ["concept-api-config"], secrets = ["concept-api-database"] }
    (local.component_names.draft_api)        = { config_maps = ["draft-api-config"], secrets = ["draft-api-database", "draft-api-secrets"] }
    (local.component_names.frontpage_api)    = { config_maps = [], secrets = ["frontpage-api-database", "frontpage-api-matomo-secrets"] }
    (local.component_names.image_api)        = { config_maps = ["image-api-config"], secrets = ["image-api-secrets", "image-api-database"] }
    (local.component_names.learningpath_api) = { config_maps = [], secrets = ["learningpath-api-secrets", "learningpath-api-database"] }
    (local.component_names.myndla_api)       = { config_maps = [], secrets = ["myndla-api-database"] }
    (local.component_names.oembed_proxy)     = { config_maps = ["oembed-proxy-config"], secrets = [] }
    (local.component_names.search_api)       = { config_maps = [kubernetes_config_map.search_api_config.metadata[0].name], secrets = ["search-api-secrets"] }
  }

  monolith_env_from_prefixed = flatten([
    for name, sources in local.monolith_scoped_env : concat(
      [for config_map in sources.config_maps : { prefix = "${upper(replace(name, "-", "_"))}__", config_map = config_map, secret = null }],
      [for secret in sources.secrets : { prefix = "${upper(replace(name, "-", "_"))}__", config_map = null, secret = secret }],
    )
  ])

  monolith_resources = var.env_name == "local" ? {
    limits   = { memory = "6Gi" }
    requests = null
    } : {
    limits   = { memory = "16Gi" }
    requests = { cpu = "500m", memory = "16Gi" }
  }
}

module "deployment_monolith" {
  source                 = "./deployment"
  count                  = var.enable_monolith ? local.deployment_count : 0
  env_name               = var.env_name
  instrumentation_inject = "java"

  name      = local.monolith_component
  component = local.monolith_component
  image     = local.monolith_image
  resources = local.monolith_resources

  # The first port is the one the probes use: the gateway's readiness covers every api.
  ports = concat(
    [{ name = "gateway", container_port = local.monolith_gateway_port }],
    [for name, port in local.monolith_ports : { name = substr(replace(name, "-api", ""), 0, 15), container_port = port }],
    [{ name = "taxonomy-mgmt", container_port = local.monolith_taxonomy_management_port }],
  )

  env_from_config_maps = [
    "common",
    kubernetes_config_map_v1.common_java_opts.metadata[0].name,
    "shared-search",
    "backend-valkey-config",
    kubernetes_config_map.taxonomy-api-config-map.metadata[0].name,
  ]

  env_from_secrets = [
    "common-video-secrets",
    "taxonomy-api-secrets",
  ]

  env_from_prefixed = local.monolith_env_from_prefixed

  # taxonomy-api reads Spring's own keys, which no other api uses. Its database coordinates are scoped like the other
  # apis' so they don't become every api's default.
  # Locally the AWS credentials come from the apis' config maps, but the AWS SDK only reads them unprefixed.
  env = concat([
    {
      name  = "SPRING_PROFILES_ACTIVE"
      value = "auth"
    },
    {
      name              = "SPRING_DATASOURCE_USERNAME"
      value_from_secret = { name = "taxonomy-api-database", key = "META_USER_NAME" }
    },
    {
      name              = "SPRING_DATASOURCE_PASSWORD"
      value_from_secret = { name = "taxonomy-api-database", key = "META_PASSWORD" }
    },
    {
      name              = "SPRING_DATASOURCE_HIKARI_SCHEMA"
      value_from_secret = { name = "taxonomy-api-database", key = "META_SCHEMA" }
    },
    {
      name              = "TAXONOMY_API__META_SERVER"
      value_from_secret = { name = "taxonomy-api-database", key = "META_SERVER" }
    },
    {
      name              = "TAXONOMY_API__META_PORT"
      value_from_secret = { name = "taxonomy-api-database", key = "META_PORT" }
    },
    {
      name              = "TAXONOMY_API__META_RESOURCE"
      value_from_secret = { name = "taxonomy-api-database", key = "META_RESOURCE" }
    },
    {
      name  = "SPRING_DATASOURCE_URL"
      value = "jdbc:postgresql://$(TAXONOMY_API__META_SERVER):$(TAXONOMY_API__META_PORT)/$(TAXONOMY_API__META_RESOURCE)"
    },
  ], [for name, value in local.s3_aws_credentials_object : { name = name, value = value }])

  # Every api migrates its database before the monolith reports ready.
  startup_probe = {
    path              = "/health/liveness"
    failure_threshold = 240
  }
}

output "monolith_ports" {
  description = "The port each api listens on in the monolith, when it's enabled"
  value       = var.enable_monolith ? local.monolith_ports : {}
}
