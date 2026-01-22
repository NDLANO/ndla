resource "kubectl_manifest" "hsts-header-global-plugin" {
  depends_on = [helm_release.kong-ingress-controller]
  yaml_body = yamlencode({
    apiVersion = "configuration.konghq.com/v1"
    kind       = "KongClusterPlugin"
    metadata = {
      name = "hsts-header-global"
      labels = {
        global = "true"
      }
      annotations = {
        "kubernetes.io/ingress.class" = "kong"
      }
    }
    config = {
      add = {
        headers : ["Strict-Transport-Security: max-age=31536000; includeSubDomains"]
      }
    }
    plugin = "response-transformer"
  })
}
