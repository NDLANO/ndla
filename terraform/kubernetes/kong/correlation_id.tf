locals {
  correlation_id_plugin_name = "correlation-id"
}

resource "kubectl_manifest" "correlation-id" {
  depends_on = [helm_release.kong-ingress-controller]
  yaml_body  = <<-YAML
apiVersion: configuration.konghq.com/v1
kind: KongPlugin
metadata:
  name: ${local.correlation_id_plugin_name}
  namespace: ${local.service_namespace}
  annotations:
    kubernetes.io/ingress.class: kong
plugin: correlation-id
config:
    header_name: "X-Correlation-ID"
    generator: "uuid"
    echo_downstream: false
YAML
}
