module "local-elasticsearch" {
  depends_on              = [module.kubernetes.eck-operator-name]
  source                  = "../../kubernetes/elasticsearch-multi"
  component_name          = "local"
  elasticsearch_namespace = module.kubernetes.elasticsearch-ns-name
  env_name                = "local"
  single_node             = true
  eck_status              = true
  es-java-opts            = "-Xmx1g -Xms1g"
  resources               = {}

  image     = "ndla/search-engine"
  image-tag = "SNAPSHOT"
}

locals {
  apis_with_elasticsearch = [
    "article-api",
    "audio-api",
    "concept-api",
    "draft-api",
    "image-api",
    "learningpath-api",
    "search-api"
  ]
}

resource "kubernetes_config_map_v1" "local-api-search-secrets" {
  for_each = toset(local.apis_with_elasticsearch)
  metadata {
    name      = "${each.key}-search"
    namespace = "default"
  }

  data = {
    SEARCH_SERVER                   = "http://${module.local-elasticsearch.endpoint}"
    RUN_WITH_SIGNED_SEARCH_REQUESTS = "false"
    ARTICLE_SEARCH_INDEX_NAME       = "articles-search"
    DRAFT_SEARCH_INDEX_NAME         = "drafts-search"
    LEARNINGPATH_SEARCH_INDEX_NAME  = "learningpaths-search"
  }
}
