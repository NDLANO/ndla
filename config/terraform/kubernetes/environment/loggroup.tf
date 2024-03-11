locals {
  retention_in_days = 365
}

resource "aws_cloudwatch_log_group" "learningpath_frontend_log_group" {
  name              = "${var.env_name}-learningpath-frontend"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "listing_frontend_log_group" {
  name              = "${var.env_name}-listing-frontend"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "draft_api_log_group" {
  name              = "${var.env_name}-draft-api"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "article_import_log_group" {
  name              = "${var.env_name}-article-import"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "graphql_api_log_group" {
  name              = "${var.env_name}-graphql-api"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "article_api_log_group" {
  name              = "${var.env_name}-article-api"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "image_api_log_group" {
  name              = "${var.env_name}-image-api"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "ndla_chartmuseum_log_group" {
  name              = "${var.env_name}-ndla-chartmuseum"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "kube_slack_log_group" {
  name              = "${var.env_name}-kube-slack"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "kubernetes_dashboard_log_group" {
  name              = "${var.env_name}-kubernetes-dashboard"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "search_api_log_group" {
  name              = "${var.env_name}-search-api"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "ndla_frontend_log_group" {
  name              = "${var.env_name}-ndla-frontend"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "article_converter_log_group" {
  name              = "${var.env_name}-article-converter"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "cronjob_sitemap_log_group" {
  name              = "${var.env_name}-cronjob-sitemap"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "frontpage_api_log_group" {
  name              = "${var.env_name}-frontpage-api"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "learningpath_api_log_group" {
  name              = "${var.env_name}-learningpath-api"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "editorial_frontend_log_group" {
  name              = "${var.env_name}-editorial-frontend"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "api_gateway_log_group" {
  name              = "${var.env_name}-api-gateway"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "fluentd_cloudwatch_log_group" {
  name              = "${var.env_name}-fluentd-cloudwatch"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "ndla_ingress_log_group" {
  name              = "${var.env_name}-ndla-ingress"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "ndla_cert_manager_log_group" {
  name              = "${var.env_name}-ndla-cert-manager"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "api_documentation_log_group" {
  name              = "${var.env_name}-api-documentation"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "audio_api_log_group" {
  name              = "${var.env_name}-audio-api"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "oembed_proxy_log_group" {
  name              = "${var.env_name}-oembed-proxy"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "proxy_log_group" {
  name              = "${var.env_name}-proxy"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "taxonomy_api_log_group" {
  name              = "${var.env_name}-taxonomy-api"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "concept_api_log_group" {
  name              = "${var.env_name}-concept-api"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "myndla_api_log_group" {
  name              = "${var.env_name}-myndla-api"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "nodebb_log_group" {
  name              = "${var.env_name}-nodebb"
  retention_in_days = local.retention_in_days
}

resource "aws_cloudwatch_log_group" "kubernetes_rest_log_group" {
  name              = "${var.env_name}-kubernetes-rest"
  retention_in_days = local.retention_in_days
}

