resource "helm_release" "metrics-server" {
  count      = local.aws_count
  name       = "metrics-server"
  repository = "https://kubernetes-sigs.github.io/metrics-server/"
  chart      = "metrics-server"
  version    = "3.11.0"

  set = [{
    name  = "replicas"
    value = "2"
    }, {
    name  = "args"
    value = "{--kubelet-preferred-address-types=InternalIP}" #  Wrapped in {} for making array
  }]
}
