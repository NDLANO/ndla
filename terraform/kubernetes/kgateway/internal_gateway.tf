locals {
  internal_gateway_name = "kgateway-internal"
}

resource "kubectl_manifest" "kgateway_internal_gateway" {
  depends_on = [
    helm_release.kgateway,
    kubectl_manifest.kgateway_internal_gateway_parameters,
  ]

  yaml_body = yamlencode({
    apiVersion = "gateway.networking.k8s.io/v1"
    kind       = "Gateway"
    metadata = {
      name      = local.internal_gateway_name
      namespace = local.kgateway_namespace
    }
    spec = {
      gatewayClassName = "kgateway"
      listeners = [
        {
          name     = "http"
          port     = 80
          protocol = "HTTP"
          allowedRoutes = {
            namespaces = {
              from = "All"
            }
          }
        }
      ]
      infrastructure = {
        parametersRef = {
          group = "gateway.kgateway.dev"
          kind  = "GatewayParameters"
          name  = local.internal_gateway_name
        }
      }
    }
  })
}

resource "kubectl_manifest" "kgateway_internal_gateway_parameters" {
  depends_on = [helm_release.kgateway]

  yaml_body = yamlencode({
    apiVersion = "gateway.kgateway.dev/v1alpha1"
    kind       = "GatewayParameters"
    metadata = {
      name      = local.internal_gateway_name
      namespace = local.kgateway_namespace
    }
    spec = {
      kube = {
        deployment = {
          replicas = {
            test    = 2
            staging = 2
            prod    = 3
          }[local.lookup_env]
        }
        service = {
          type = "ClusterIP"
        }
      }
    }
  })
}

resource "kubernetes_pod_disruption_budget_v1" "kgateway_internal" {
  depends_on = [kubectl_manifest.kgateway_internal_gateway]

  metadata {
    name      = local.internal_gateway_name
    namespace = local.kgateway_namespace
  }
  spec {
    min_available = 1
    selector {
      match_labels = {
        "gateway.networking.k8s.io/gateway-name" = local.internal_gateway_name
      }
    }
  }
}
