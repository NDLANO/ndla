resource "aws_cloudwatch_log_group" "learningpath_frontend_log_group" {
  name = "${var.env_name}-learningpath-frontend"
}

resource "aws_cloudwatch_log_group" "draft_api_log_group" {
  name = "${var.env_name}-draft-api"
}

resource "aws_cloudwatch_log_group" "article_import_log_group" {
  name = "${var.env_name}-article-import"
}

resource "aws_cloudwatch_log_group" "graphql_api_log_group" {
  name = "${var.env_name}-graphql-api"
}

resource "aws_cloudwatch_log_group" "article_api_log_group" {
  name = "${var.env_name}-article-api"
}

resource "aws_cloudwatch_log_group" "image_api_log_group" {
  name = "${var.env_name}-image-api"
}

resource "aws_cloudwatch_log_group" "ndla_chartmuseum_log_group" {
  name = "${var.env_name}-ndla-chartmuseum"
}

resource "aws_cloudwatch_log_group" "kube_slack_log_group" {
  name = "${var.env_name}-kube-slack"
}

resource "aws_cloudwatch_log_group" "kubernetes_dashboard_log_group" {
  name = "${var.env_name}-kubernetes-dashboard"
}

resource "aws_cloudwatch_log_group" "search_api_log_group" {
  name = "${var.env_name}-search-api"
}

resource "aws_cloudwatch_log_group" "ndla_frontend_log_group" {
  name = "${var.env_name}-ndla-frontend"
}

resource "aws_cloudwatch_log_group" "article_converter_log_group" {
  name = "${var.env_name}-article-converter"
}

resource "aws_cloudwatch_log_group" "cronjob_sitemap_log_group" {
  name = "${var.env_name}-cronjob-sitemap"
}

resource "aws_cloudwatch_log_group" "frontpage_api_log_group" {
  name = "${var.env_name}-frontpage-api"
}

resource "aws_cloudwatch_log_group" "learningpath_api_log_group" {
  name = "${var.env_name}-learningpath-api"
}

resource "aws_cloudwatch_log_group" "editorial_frontend_log_group" {
  name = "${var.env_name}-editorial-frontend"
}

resource "aws_cloudwatch_log_group" "api_gateway_log_group" {
  name = "${var.env_name}-api-gateway"
}

resource "aws_cloudwatch_log_group" "fluentd_cloudwatch_log_group" {
  name = "${var.env_name}-fluentd-cloudwatch"
}

resource "aws_cloudwatch_log_group" "ndla_ingress_log_group" {
  name = "${var.env_name}-ndla-ingress"
}

resource "aws_cloudwatch_log_group" "ndla_cert_manager_log_group" {
  name = "${var.env_name}-ndla-cert-manager"
}

resource "aws_cloudwatch_log_group" "api_documentation_log_group" {
  name = "${var.env_name}-api-documentation"
}

resource "aws_cloudwatch_log_group" "audio_api_log_group" {
  name = "${var.env_name}-audio-api"
}

resource "aws_cloudwatch_log_group" "oembed_proxy_log_group" {
  name = "${var.env_name}-oembed-proxy"
}

resource "aws_cloudwatch_log_group" "proxy_log_group" {
  name = "${var.env_name}-proxy"
}

resource "aws_cloudwatch_log_group" "taxonomy_api_log_group" {
  name = "${var.env_name}-taxonomy-api"
}

resource "aws_cloudwatch_log_group" "concept_api_log_group" {
  name = "${var.env_name}-concept-api"
}

resource "aws_cloudwatch_log_group" "myndla_api_log_group" {
  name = "${var.env_name}-myndla-api"
}

resource "aws_cloudwatch_log_group" "kubernetes_rest_log_group" {
  name = "${var.env_name}-kubernetes-rest"
}

