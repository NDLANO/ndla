resource "kubernetes_config_map" "article-api-config-map" {
  metadata {
    name = "article-api-config"
  }

  data = {
    ALLOW_HTML_IN_TITLE = "false"
  }
}

resource "kubernetes_config_map" "concept-api-config-map" {
  metadata {
    name = "concept-api-config"
  }

  data = {
    ALLOW_HTML = "false"
  }
}

resource "kubernetes_config_map" "draft-api-config-map" {
  metadata {
    name = "draft-api-config"
  }

  data = {
    ALLOW_HTML_IN_TITLE = "false"
  }
}

resource "kubernetes_config_map" "editorial-frontend-config-map" {
  metadata {
    name = "editorial-frontend-config"
  }

  data = {
    H5PMETA_ENABLED = "false"
  }
}

resource "kubernetes_config_map" "ndla-frontend-config-map" {
  metadata {
    name = "ndla-frontend-config"
  }

  data = {
    FEIDE_ENABLED = "true"
    ENABLE_NODEBB = "true"
  }
}
