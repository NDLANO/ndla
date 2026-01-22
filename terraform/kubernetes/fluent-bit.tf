resource "helm_release" "fluentbit-cloudwatch" {
  count      = local.aws_count
  chart      = "aws-for-fluent-bit"
  name       = "fluent-bit-cloudwatch"
  repository = local.helm_repositories.eks.url
  version    = "0.1.35"

  values = [
    file("${path.module}/fluent-bit-values.yaml")
  ]
}

# TODO: Consider setting up fluentbit without cloudwatch for local environment to make config testable
