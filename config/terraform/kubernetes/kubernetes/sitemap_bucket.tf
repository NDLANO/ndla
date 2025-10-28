resource "helm_release" "sitemap-cronjob" {
  chart               = "cronjob-sitemap"
  name                = "sitemap-cronjob"
  repository          = local.helm_repositories.ndla-charts.url
  repository_username = local.helm_repositories.ndla-charts.username
  repository_password = local.helm_repositories.ndla-charts.password
  version             = "0.0.45"

  set = [{
    name  = "env"
    value = var.env_name
  }]
}
