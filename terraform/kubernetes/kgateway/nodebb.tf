resource "kubectl_manifest" "nodebb_sticky_sessions_policy" {
  depends_on = [kubectl_manifest.service_route]

  yaml_body = yamlencode({
    apiVersion = "gateway.kgateway.dev/v1alpha1"
    kind       = "BackendConfigPolicy"
    metadata = {
      name      = "nodebb-sticky-sessions"
      namespace = local.service_namespace
    }
    spec = {
      targetRefs = [
        {
          group = ""
          kind  = "Service"
          name  = "nodebb"
        }
      ]
      loadBalancer = {
        ringHash = {
          minimumRingSize = 65536
          hashPolicies = [
            {
              cookie = {
                name = "express.sid" // Use NodeBB's own session cookie for sticky sessions
                path = "/"
              }
              terminal = true
            }
          ]
        }
      }
    }
  })
}
