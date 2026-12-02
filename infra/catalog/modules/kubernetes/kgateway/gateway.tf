locals {
  // Named -v2 since it replaced the original kgateway-edge gateway. Renaming it would replace its NLB.
  gateway_name             = "kgateway-edge-v2"
  gateway_certificate_name = "kgateway-certificate"
  gateway_parameters_name  = "kgateway-edge-v2-aws"
  gateway_drain_seconds    = 60
  gateway_pod_selector = {
    "gateway.networking.k8s.io/gateway-name" = local.gateway_name
  }
}

resource "kubectl_manifest" "kgateway_edge_gateway" {
  depends_on = [helm_release.kgateway, kubectl_manifest.gateway-certificate, kubectl_manifest.kgateway_edge_gateway_parameters]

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

resource "kubectl_manifest" "kgateway_edge_gateway_parameters" {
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
        // The controller deregisters a pod from the NLB as soon as it starts terminating. kgateway's default
        // preStop keeps Envoy serving while that propagates.
        podTemplate = {
          terminationGracePeriodSeconds = local.gateway_drain_seconds + 30
          gracefulShutdown = {
            enabled          = true
            sleepTimeSeconds = local.gateway_drain_seconds
          }
          topologySpreadConstraints = [
            {
              maxSkew           = 1
              topologyKey       = "topology.kubernetes.io/zone"
              whenUnsatisfiable = "DoNotSchedule"
              labelSelector     = { matchLabels = local.gateway_pod_selector }
              matchLabelKeys    = ["pod-template-hash"]
            },
            {
              maxSkew           = 1
              topologyKey       = "kubernetes.io/hostname"
              whenUnsatisfiable = "ScheduleAnyway"
              labelSelector     = { matchLabels = local.gateway_pod_selector }
              matchLabelKeys    = ["pod-template-hash"]
            }
          ]
        }
        envoyContainer = {
          resources = {
            requests = {
              cpu    = "100m"
              memory = "256Mi"
            }
            limits = {
              memory = "512Mi"
            }
          }
        }
        service = {
          extraAnnotations = {
            "service.beta.kubernetes.io/aws-load-balancer-type"            = "external"
            "service.beta.kubernetes.io/aws-load-balancer-nlb-target-type" = "ip"
            "service.beta.kubernetes.io/aws-load-balancer-scheme"          = "internet-facing"
            "service.beta.kubernetes.io/aws-load-balancer-attributes"      = "load_balancing.cross_zone.enabled=true"
            // Envoy (and e.g. Matomo behind it) should see the real client IP
            "service.beta.kubernetes.io/aws-load-balancer-target-group-attributes" = "preserve_client_ip.enabled=true,deregistration_delay.timeout_seconds=${local.gateway_drain_seconds}"
            // Envoy's readiness endpoint, which also fails once the preStop hook has started
            "service.beta.kubernetes.io/aws-load-balancer-healthcheck-protocol"            = "http"
            "service.beta.kubernetes.io/aws-load-balancer-healthcheck-port"                = "8082"
            "service.beta.kubernetes.io/aws-load-balancer-healthcheck-path"                = "/ready"
            "service.beta.kubernetes.io/aws-load-balancer-healthcheck-interval"            = "10"
            "service.beta.kubernetes.io/aws-load-balancer-healthcheck-healthy-threshold"   = "2"
            "service.beta.kubernetes.io/aws-load-balancer-healthcheck-unhealthy-threshold" = "2"
          }
        }
      }
    }
  })
}

resource "kubernetes_pod_disruption_budget_v1" "kgateway_edge_gateway" {
  depends_on = [kubectl_manifest.kgateway_edge_gateway]

  metadata {
    name      = local.gateway_name
    namespace = local.kgateway_namespace
  }
  spec {
    max_unavailable = 1
    selector {
      match_labels = local.gateway_pod_selector
    }
  }
}

moved {
  from = kubectl_manifest.kgateway_gateway_v2[0]
  to   = kubectl_manifest.kgateway_edge_gateway
}

moved {
  from = kubectl_manifest.kgateway_gateway_v2_parameters
  to   = kubectl_manifest.kgateway_edge_gateway_parameters
}

moved {
  from = kubernetes_pod_disruption_budget_v1.kgateway_edge_v2[0]
  to   = kubernetes_pod_disruption_budget_v1.kgateway_edge_gateway
}
