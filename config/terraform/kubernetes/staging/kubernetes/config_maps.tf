locals {
  directory_config = "${path.cwd}/Kong"
  files_in_order = [
    "globals.yml",
    "services.yml",
    "consumers.yml",
    "plugins.yml",
  ]
}

resource "kubernetes_config_map" "article-api-config-map" {
  metadata {
    name = "article-api-config"
  }

  data = {
    ALLOW_HTML_IN_TITLE = "true"
  }
}

resource "kubernetes_config_map" "concept-api-config-map" {
  metadata {
    name = "concept-api-config"
  }

  data = {
    ALLOW_HTML = "true"
  }
}

resource "kubernetes_config_map" "draft-api-config-map" {
  metadata {
    name = "draft-api-config"
  }

  data = {
    ALLOW_HTML_IN_TITLE = "true"
  }
}

resource "kubernetes_config_map" "editorial-frontend-config-map" {
  metadata {
    name = "editorial-frontend-config"
  }

  data = {
    H5PMETA_ENABLED            = "false"
    QUALITY_EVALUATION_ENABLED = "false"
  }
}

resource "kubernetes_config_map" "ndla-frontend-config-map" {
  metadata {
    name = "ndla-frontend-config"
  }

  data = {
    FEIDE_ENABLED   = "true"
    ENABLE_NODEBB   = "true"
    FOLDER_REDESIGN = "false"
  }
}

resource "kubernetes_config_map" "api-gatway-config" {
  metadata {
    name = "api-gateway-config"
  }

  data = {
    "kong.yml" = join("\n", [for f in local.files_in_order : file("${local.directory_config}/${f}")])
  }
}

resource "kubernetes_config_map" "taxonomy-api-config-map" {
  metadata {
    name = "taxonomy-api-config"
  }

  data = {
    NEW_URL_SEPARATOR = "false"
  }
}
