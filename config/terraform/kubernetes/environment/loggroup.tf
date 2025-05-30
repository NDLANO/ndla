locals {
  retention_in_days = 365
  log_group_names = [
    "learningpath-frontend",
    "draft-api",
    "graphql-api",
    "article-api",
    "image-api",
    "search-api",
    "ndla-frontend",
    "cronjob-sitemap",
    "frontpage-api",
    "learningpath-api",
    "editorial-frontend",
    "api-gateway",
    "ndla-ingress",
    "api-documentation",
    "audio-api",
    "oembed-proxy",
    "proxy",
    "taxonomy-api",
    "concept-api",
    "myndla-api",
    "nodebb",
    "matomo",
    "kubernetes-rest",
    "chartmuseum",
    "elasticsearch"
  ]
  # remove proxy in september 25, equals to 1 year retention
  plaintext_log_groups = [
    "api-gateway",
    "proxy",
    "nodebb",
    "matomo",
    "kubernetes-rest",
    "ndla-ingress",
    "chartmuseum",
    "elasticsearch"
  ]

  json_log_groups = setsubtract(local.log_group_names, local.plaintext_log_groups)
}

resource "aws_cloudwatch_log_group" "log_group" {
  for_each          = toset(local.log_group_names)
  name              = "${var.env_name}-${each.value}"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_metric_filter" "warn_metric_filter" {
  for_each       = local.json_log_groups
  log_group_name = "${var.env_name}-${each.value}"
  name           = "warn_log_count"
  pattern        = "{ $.data.level = \"warn\" || $.data.level = \"WARN\" }"
  metric_transformation {
    name      = "warn_log_level_count"
    namespace = "log_level"
    value     = "1"
    dimensions = {
      component = "$.kubernetes.labels.component"
    }
  }
}

resource "aws_cloudwatch_log_metric_filter" "error_metric_filter" {
  for_each       = local.json_log_groups
  log_group_name = "${var.env_name}-${each.value}"
  name           = "error_log_count"
  pattern        = "{ $.data.level = \"error\" || $.data.level = \"ERROR\" }"
  metric_transformation {
    name      = "error_log_level_count"
    namespace = "log_level"
    value     = "1"
    dimensions = {
      component = "$.kubernetes.labels.component"
    }
  }
}
