
locals {
  cors_plugin_name = "cors"
}

resource "kubectl_manifest" "cors" {
  depends_on = [helm_release.kong-ingress-controller]
  yaml_body  = <<-YAML
apiVersion: configuration.konghq.com/v1
kind: KongPlugin
metadata:
  name: ${local.cors_plugin_name}
  namespace: ${local.service_namespace}
plugin: cors
config:
  credentials: true
  exposed_headers: ["*"]
  methods: ["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD"]
  origins: ["*"]
  preflight_continue: false
  headers:
    - DNT
    - X-CustomHeader
    - Keep-Alive
    - User-Agent
    - X-Requested-With
    - If-Modified-Since
    - Cache-Control
    - Content-Type
    - Authorization
    - FeideAuthorization
    - VersionHash
    - Ndla-Bypass-Cache
YAML
}
