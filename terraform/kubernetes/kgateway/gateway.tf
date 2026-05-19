locals {
  gateway_name             = "kgateway-edge"
  gateway_certificate_name = "kgateway-certificate"
  gateway_parameters_name  = "kgateway-edge-aws"
}

resource "kubectl_manifest" "kgateway_gateway" {
  depends_on = [helm_release.kgateway, kubectl_manifest.gateway-certificate, kubectl_manifest.kgateway_gateway_parameters]

  yaml_body = yamlencode({
    apiVersion = "gateway.networking.k8s.io/v1"
    kind       = "Gateway"
    metadata = {
      // NOTE: 'name' and 'namespace' must not both be 'kgateway' and 'kgateway-system', as this conflicts with
      // kgateway's controller deployment
      name      = local.gateway_name
      namespace = local.kgateway_namespace
    }
    spec = {
      gatewayClassName = "kgateway"
      listeners = [
        {
          name     = "https"
          port     = 443
          protocol = "HTTPS"
          allowedRoutes = {
            namespaces = {
              from = "All"
            }
          }
          tls = {
            mode = "Terminate"
            certificateRefs = [
              {
                kind = "Secret"
                name = local.gateway_certificate_name
              }
            ]
          }
        },
        {
          name     = "http"
          port     = 80
          protocol = "HTTP"
          allowedRoutes = {
            namespaces = {
              from = "Same"
            }
          }
        }
      ]
      infrastructure = var.aws_count == 1 ? {
        parametersRef = {
          group = "gateway.kgateway.dev"
          kind  = "GatewayParameters"
          name  = local.gateway_parameters_name
        }
      } : null
    }
  })
}

resource "kubectl_manifest" "kgateway_gateway_parameters" {
  count      = var.aws_count
  depends_on = [helm_release.kgateway]

  yaml_body = yamlencode({
    apiVersion = "gateway.kgateway.dev/v1alpha1"
    kind       = "GatewayParameters"
    metadata = {
      name      = local.gateway_parameters_name
      namespace = local.kgateway_namespace
    }
    spec = {
      kube = {
        deployment = {
          replicas = {
            test    = 2
            staging = 2
            prod    = 6
          }[local.lookup_env]
        }
        service = {
          externalTrafficPolicy = "Local"
          extraAnnotations = {
            "service.beta.kubernetes.io/aws-load-balancer-type" = "nlb"
          }
        }
      }
    }
  })
}

resource "kubernetes_pod_disruption_budget_v1" "kgateway_edge" {
  depends_on = [kubectl_manifest.kgateway_gateway]

  metadata {
    name      = local.gateway_name
    namespace = local.kgateway_namespace
  }
  spec {
    min_available = 1
    selector {
      match_labels = {
        "gateway.networking.k8s.io/gateway-name" = local.gateway_name
      }
    }
  }
}
