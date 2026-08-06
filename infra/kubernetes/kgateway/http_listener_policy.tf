resource "kubectl_manifest" "http_listener_policy" {
  depends_on = [kubectl_manifest.kgateway_gateway]

  yaml_body = yamlencode({
    apiVersion = "gateway.kgateway.dev/v1alpha1"
    kind       = "HTTPListenerPolicy"
    metadata = {
      name      = "http-listener-policy"
      namespace = local.kgateway_namespace
    }
    spec = {
      targetRefs = [
        {
          group = "gateway.networking.k8s.io"
          kind  = "Gateway"
          name  = local.gateway_name
        },
        {
          group = "gateway.networking.k8s.io"
          kind  = "Gateway"
          name  = local.internal_gateway_name
        }
      ]
      upgradeConfig = {
        // Envoy disables WebSockets by default. We need them enabled for e.g., NodeBB
        enabledUpgrades = ["websocket"]
      }
      accessLog = [
        {
          fileSink = {
            path = "/dev/stdout"
            jsonFormat = {
              authority                      = "%REQ(:AUTHORITY)%"
              backendCluster                 = "%UPSTREAM_CLUSTER%"
              backendHost                    = "%UPSTREAM_HOST%"
              bytes_received                 = "%BYTES_RECEIVED%"
              bytes_sent                     = "%BYTES_SENT%"
              connection_termination_details = "%CONNECTION_TERMINATION_DETAILS%"
              correlation_id                 = "%REQ(X-CORRELATION-ID)%"
              method                         = "%REQ(X-ENVOY-ORIGINAL-METHOD?:METHOD)%"
              path                           = "%REQ(X-ENVOY-ORIGINAL-PATH?:PATH)%"
              protocol                       = "%PROTOCOL%"
              req_x_forwarded_for            = "%REQ(X-FORWARDED-FOR)%"
              resp_backend_service_time      = "%RESP(X-ENVOY-UPSTREAM-SERVICE-TIME)%"
              response_code                  = "%RESPONSE_CODE%"
              response_code_details          = "%RESPONSE_CODE_DETAILS%"
              response_flags                 = "%RESPONSE_FLAGS_LONG%"
              start_time                     = "%START_TIME%"
              total_duration                 = "%DURATION%"
              user_agent                     = "%REQ(USER-AGENT)%"
            }
          }
        }
      ]
    }
  })
}