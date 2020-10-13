resource "helm_release" "fluentd-cloudwatch" {

  chart      = "fluentd-cloudwatch"
  name       = "fluentd-cloudwatch"
  repository = local.helm_repositories.incubator.url
  version    = "0.13.0"

  set {
    name  = "awsRegion"
    value = local.aws_region
  }

  values = [
    file("${path.module}/fluentd-values.yaml")
  ]
}
