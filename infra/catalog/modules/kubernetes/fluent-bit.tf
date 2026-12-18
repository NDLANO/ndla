resource "helm_release" "fluentbit-cloudwatch" {
  count      = local.aws_count
  chart      = "aws-for-fluent-bit"
  name       = "fluent-bit-cloudwatch"
  repository = "https://aws.github.io/eks-charts/"
  version    = "0.2.1"

  values = [
    file("${path.module}/fluent-bit-values.yaml")
  ]
}

# TODO: Consider setting up fluentbit without cloudwatch for local environment to make config testable
