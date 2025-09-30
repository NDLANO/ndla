resource "kubectl_manifest" "remove-auth-header-plugin" {
  yaml_body = <<-YAML
apiVersion: configuration.konghq.com/v1
kind: KongPlugin
metadata:
  name: remove-auth-header
  namespace: ${local.service_namespace}
  annotations:
    kubernetes.io/ingress.class: kong
plugin: request-transformer
config:
  remove:
    headers:
    - Authorization
YAML
}
