resource "helm_release" "index-cron-job" {
  chart               = "cronjob-index-api"
  name                = "index-${var.component_name}-job"
  repository          = var.repositories.ndla-charts.url
  repository_username = var.repositories.ndla-charts.username
  repository_password = var.repositories.ndla-charts.password
  version             = "0.0.4"
  set = [{
    name  = "ApiHostVariable"
    value = var.api_host_variable
    }, {
    name  = "ComponentName"
    value = var.component_name
  }]
}
