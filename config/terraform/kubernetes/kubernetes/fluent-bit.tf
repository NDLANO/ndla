resource "helm_release" "fluentbit-cloudwatch" {

  chart      = "aws-for-fluent-bit"
  name       = "fluent-bit-cloudwatch"
  repository = local.helm_repositories.eks.url
  version    = "0.1.16"

  values = [
    file("${path.module}/fluent-bit-values.yaml")
  ]
}
