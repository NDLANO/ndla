locals {
  retention_in_days = 365
  log_group_map = {
    draft-api          = { json = true }
    graphql-api        = { json = true }
    article-api        = { json = true }
    image-api          = { json = true }
    search-api         = { json = true }
    ndla-frontend      = { json = true }
    cronjob-sitemap    = { json = true }
    frontpage-api      = { json = true }
    learningpath-api   = { json = true }
    editorial-frontend = { json = true }
    api-documentation  = { json = true }
    audio-api          = { json = true }
    oembed-proxy       = { json = true }
    taxonomy-api       = { json = true }
    concept-api        = { json = true }
    myndla-api         = { json = true }
    mcp-server         = { json = true }
    kong               = { json = true } // TODO: Remove when log group is not needed anymore
    karpenter          = { json = true }
    kgateway           = { json = true }
    elastic-operator   = { json = true, component_label = "app.kubernetes.io/name" }
    elasticsearch      = { json = true, component_label = "elasticsearch.k8s.elastic.co/cluster-name" }

    api-gateway         = { json = false }
    kgateway-edge       = { json = false }
    kgateway-internal   = { json = false }
    ndla-ingress        = { json = false }
    nodebb              = { json = false }
    matomo              = { json = false }
    edlib-hub           = { json = false }
    edlib-contentauthor = { json = false }
    kubernetes-rest     = { json = false }
  }

  json_log_groups = { for k, v in local.log_group_map : k => v if v.json }
}

resource "aws_cloudwatch_log_group" "log_group" {
  for_each          = local.log_group_map
  name              = "${var.env_name}-${each.key}"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_metric_filter" "warn_metric_filter" {
  for_each       = local.json_log_groups
  log_group_name = aws_cloudwatch_log_group.log_group[each.key].name
  name           = "warn_log_count"
  pattern        = "{ $.data.level = \"warn\" || $.data.level = \"WARN\" }"
  metric_transformation {
    name      = "warn_log_level_count"
    namespace = "log_level"
    value     = "1"
    dimensions = {
      component = "$.kubernetes.labels.${try(each.value.component_label, "component")}"
    }
  }
}

resource "aws_cloudwatch_log_metric_filter" "error_metric_filter" {
  for_each       = local.json_log_groups
  log_group_name = aws_cloudwatch_log_group.log_group[each.key].name
  name           = "error_log_count"
  pattern        = "{ $.data.level = \"error\" || $.data.level = \"ERROR\" }"
  metric_transformation {
    name      = "error_log_level_count"
    namespace = "log_level"
    value     = "1"
    dimensions = {
      component = "$.kubernetes.labels.${try(each.value.component_label, "component")}"
    }
  }
}
