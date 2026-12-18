resource "kubectl_manifest" "gateway_policy" {
  depends_on = [kubectl_manifest.kgateway_edge_gateway, kubectl_manifest.jwt_extension]

  yaml_body = yamlencode({
    apiVersion = "gateway.kgateway.dev/v1alpha1"
    kind       = "TrafficPolicy"
    metadata = {
      name      = "kgateway"
      namespace = local.kgateway_namespace
    }
    spec = {
      targetRefs = [
        {
          group = "gateway.networking.k8s.io"
          kind  = "Gateway"
          name  = local.gateway_name
        }
      ]
      jwtAuth = {
        extensionRef = {
          name      = local.jwt_extension_name
          namespace = local.kgateway_namespace
        }
      }
      timeouts = {
        request = "2m" // Match the max timeout of CloudFront
      }
      cors = {
        allowOrigins = ["*"]
        allowMethods = ["*"]
        allowHeaders = [
          "DNT",
          "X-CustomHeader",
          "Keep-Alive",
          "User-Agent",
          "X-Requested-With",
          "If-Modified-Since",
          "Cache-Control",
          "Content-Type",
          "Authorization",
          "FeideAuthorization",
          "VersionHash",
          "Ndla-Bypass-Cache",
          "Mcp-Protocol-Version",
          "Mcp-Session-Id",
          "Last-Event-ID",
        ]
        exposeHeaders = ["*"]
      }
      headerModifiers = {
        response = {
          set = [
            {
              name  = "Strict-Transport-Security"
              value = "max-age=31536000; includeSubDomains"
            }
          ]
        }
      }
      transformation = {
        request = {
          set = [
            {
              name = "X-Correlation-Id"
              // Re-use existing correlation ID if present, otherwise fall back to kgateway request ID
              value = <<-EOT
              {%- if request_header("x-correlation-id") != "" -%}
                {{ request_header("x-correlation-id") }}
              {%- else -%}
                {{ request_header("x-request-id") }}
              {%- endif -%}
              EOT
            }
          ]
          body = {
            // NOTE: This is needed to disable request body buffering, which would otherwise hit the per-connection
            // buffer limit (default 1MiB) for large payloads.
            parseAs = "None"
          }
        }
        response = {
          set = [
            {
              name  = "Cache-Control"
              value = <<-EOT
              {%- if request_header("Ndla-Bypass-Cache") != "" -%}
                no-cache, no-store, must-revalidate
              {%- else -%}
                {{ header("Cache-Control") }}
              {%- endif -%}
              EOT
            }
          ]
          body = {
            // NOTE: This is needed to disable response body buffering, which would otherwise hit the per-connection
            // buffer limit (default 1MiB) for large payloads.
            parseAs = "None"
          }
        }
      }
    }
  })
}

resource "kubectl_manifest" "internal_gateway_policy" {
  depends_on = [kubectl_manifest.kgateway_internal_gateway]

  yaml_body = yamlencode({
    apiVersion = "gateway.kgateway.dev/v1alpha1"
    kind       = "TrafficPolicy"
    metadata = {
      name      = local.internal_gateway_name
      namespace = local.kgateway_namespace
    }
    spec = {
      targetRefs = [
        {
          group = "gateway.networking.k8s.io"
          kind  = "Gateway"
          name  = local.internal_gateway_name
        }
      ]
      timeouts = {
        request = "1h"
      }
    }
  })
}
