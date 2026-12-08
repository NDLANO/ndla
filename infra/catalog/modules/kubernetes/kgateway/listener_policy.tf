resource "kubectl_manifest" "otel_collector_reference_grant" {
  yaml_body = yamlencode({
    apiVersion = "gateway.networking.k8s.io/v1beta1"
    kind       = "ReferenceGrant"
    metadata = {
      name      = "kgateway-listener-policy-otel-collector"
      namespace = var.monitoring_namespace
    }
    spec = {
      from = [
        {
          group     = "gateway.kgateway.dev"
          kind      = "ListenerPolicy"
          namespace = local.kgateway_namespace
        }
      ]
      to = [
        {
          group = ""
          kind  = "Service"
          name  = "opentelemetry-collector"
        }
      ]
    }
  })
}

resource "kubectl_manifest" "listener_policy" {
  # Use one policy for each Gateway to avoid the OTel tracing service name leaking between them
  for_each = toset([local.gateway_name, local.internal_gateway_name])

  depends_on = [
    kubectl_manifest.kgateway_edge_gateway,
    kubectl_manifest.kgateway_internal_gateway,
    kubectl_manifest.otel_collector_reference_grant,
  ]

  yaml_body = yamlencode({
    apiVersion = "gateway.kgateway.dev/v1alpha1"
    kind       = "ListenerPolicy"
    metadata = {
      name      = "listener-policy-${each.key}"
      namespace = local.kgateway_namespace
    }
    spec = {
      targetRefs = [
        {
          group = "gateway.networking.k8s.io"
          kind  = "Gateway"
          name  = each.key
        }
      ]

      default = {
        httpSettings = {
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
                  origin                         = "%REQ(ORIGIN)%"
                  path                           = "%REQ(X-ENVOY-ORIGINAL-PATH?:PATH)%"
                  protocol                       = "%PROTOCOL%"
                  req_x_forwarded_for            = "%REQ(X-FORWARDED-FOR)%"
                  resp_backend_service_time      = "%RESP(X-ENVOY-UPSTREAM-SERVICE-TIME)%"
                  response_code                  = "%RESPONSE_CODE%"
                  response_code_details          = "%RESPONSE_CODE_DETAILS%"
                  response_flags                 = "%RESPONSE_FLAGS_LONG%"
                  start_time                     = "%START_TIME%"
                  tls_group                      = "%DOWNSTREAM_TLS_GROUP%"
                  total_duration                 = "%DURATION%"
                  user_agent                     = "%REQ(USER-AGENT)%"
                }
              }
            }
          ]
          tracing = {
            clientSampling  = 100
            randomSampling  = 100
            overallSampling = 100
            provider = {
              openTelemetry = {
                serviceName = each.key
                grpcService = {
                  backendRef = {
                    name      = "opentelemetry-collector"
                    namespace = var.monitoring_namespace
                    port      = 4317
                  }
                }
              }
            }
          }
        }
      }
    }
  })
}
