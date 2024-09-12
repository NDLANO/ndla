locals {
  retention_in_days = 365
  log_group_names = [
    "learningpath-frontend",
    "listing-frontend",
    "draft-api",
    "graphql-api",
    "article-api",
    "image-api",
    "search-api",
    "ndla-frontend",
    "article-converter",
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
    "kubernetes-rest",
    "chartmuseum",
    "elasticsearch"

  ]

  plaintext_log_groups = [
    "api-gateway",
    "proxy",
    "nodebb",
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


# TODO: Delete these `moved` blocks after the state has been applied
moved {
  from = aws_cloudwatch_log_group.learningpath_frontend_log_group
  to   = aws_cloudwatch_log_group.log_group["learningpath-frontend"]
}
moved {
  from = aws_cloudwatch_log_group.listing_frontend_log_group
  to   = aws_cloudwatch_log_group.log_group["listing-frontend"]
}
moved {
  from = aws_cloudwatch_log_group.draft_api_log_group
  to   = aws_cloudwatch_log_group.log_group["draft-api"]
}
moved {
  from = aws_cloudwatch_log_group.graphql_api_log_group
  to   = aws_cloudwatch_log_group.log_group["graphql-api"]
}
moved {
  from = aws_cloudwatch_log_group.article_api_log_group
  to   = aws_cloudwatch_log_group.log_group["article-api"]
}
moved {
  from = aws_cloudwatch_log_group.image_api_log_group
  to   = aws_cloudwatch_log_group.log_group["image-api"]
}
moved {
  from = aws_cloudwatch_log_group.search_api_log_group
  to   = aws_cloudwatch_log_group.log_group["search-api"]
}
moved {
  from = aws_cloudwatch_log_group.ndla_frontend_log_group
  to   = aws_cloudwatch_log_group.log_group["ndla-frontend"]
}
moved {
  from = aws_cloudwatch_log_group.article_converter_log_group
  to   = aws_cloudwatch_log_group.log_group["article-converter"]
}
moved {
  from = aws_cloudwatch_log_group.cronjob_sitemap_log_group
  to   = aws_cloudwatch_log_group.log_group["cronjob-sitemap"]
}
moved {
  from = aws_cloudwatch_log_group.frontpage_api_log_group
  to   = aws_cloudwatch_log_group.log_group["frontpage-api"]
}
moved {
  from = aws_cloudwatch_log_group.learningpath_api_log_group
  to   = aws_cloudwatch_log_group.log_group["learningpath-api"]
}
moved {
  from = aws_cloudwatch_log_group.editorial_frontend_log_group
  to   = aws_cloudwatch_log_group.log_group["editorial-frontend"]
}
moved {
  from = aws_cloudwatch_log_group.api_gateway_log_group
  to   = aws_cloudwatch_log_group.log_group["api-gateway"]
}
moved {
  from = aws_cloudwatch_log_group.ndla_ingress_log_group
  to   = aws_cloudwatch_log_group.log_group["ndla-ingress"]
}
moved {
  from = aws_cloudwatch_log_group.api_documentation_log_group
  to   = aws_cloudwatch_log_group.log_group["api-documentation"]
}
moved {
  from = aws_cloudwatch_log_group.audio_api_log_group
  to   = aws_cloudwatch_log_group.log_group["audio-api"]
}
moved {
  from = aws_cloudwatch_log_group.oembed_proxy_log_group
  to   = aws_cloudwatch_log_group.log_group["oembed-proxy"]
}
moved {
  from = aws_cloudwatch_log_group.proxy_log_group
  to   = aws_cloudwatch_log_group.log_group["proxy"]
}
moved {
  from = aws_cloudwatch_log_group.taxonomy_api_log_group
  to   = aws_cloudwatch_log_group.log_group["taxonomy-api"]
}
moved {
  from = aws_cloudwatch_log_group.concept_api_log_group
  to   = aws_cloudwatch_log_group.log_group["concept-api"]
}
moved {
  from = aws_cloudwatch_log_group.myndla_api_log_group
  to   = aws_cloudwatch_log_group.log_group["myndla-api"]
}
moved {
  from = aws_cloudwatch_log_group.nodebb_log_group
  to   = aws_cloudwatch_log_group.log_group["nodebb"]
}
moved {
  from = aws_cloudwatch_log_group.kubernetes_rest_log_group
  to   = aws_cloudwatch_log_group.log_group["kubernetes-rest"]
}

