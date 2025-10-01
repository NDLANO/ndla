resource "kubectl_manifest" "nodebb-sticky-sessions-policy" {
  yaml_body = yamlencode({
    apiVersion = "configuration.konghq.com/v1beta1"
    kind       = "KongUpstreamPolicy"
    metadata = {
      name      = "nodebb-sticky-sessions"
      namespace = local.service_namespace
    }
    spec = {
      algorithm = "consistent-hashing"
      hashOn = {
        cookie     = "session_id"
        cookiePath = "/"
      }
    }
  })
}
