locals {
  gateway_name             = "kgateway-edge"
  gateway_certificate_name = "kgateway-certificate"
  gateway_parameters_name  = "kgateway-edge-aws"
  gateway_drain_seconds    = 120
  gateway_pod_selector = {
    "gateway.networking.k8s.io/gateway-name" = local.gateway_name
  }

  // Parallel edge gateway behind an NLB managed by the AWS Load Balancer Controller, with pod IPs as targets.
  // Routes and policies attach to every gateway in edge_gateway_names until DNS has moved over to it.
  nlb_gateway_name            = "kgateway-edge-v2"
  nlb_gateway_parameters_name = "kgateway-edge-v2-aws"
  nlb_gateway_drain_seconds   = 60
  nlb_gateway_pod_selector = {
    "gateway.networking.k8s.io/gateway-name" = local.nlb_gateway_name
  }
  edge_gateway_names = concat([local.gateway_name], var.aws_count == 1 ? [local.nlb_gateway_name] : [])

  edge_gateway_listeners = [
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

  edge_gateway_replicas = {
    test    = 2
    staging = 2
    prod    = 6
  }[local.lookup_env]

  edge_gateway_envoy_resources = {
    requests = {
      cpu    = "100m"
      memory = "256Mi"
    }
    limits = {
      memory = "512Mi"
    }
  }

  edge_gateway_topology_spread = {
    for name, selector in {
      (local.gateway_name)     = local.gateway_pod_selector
      (local.nlb_gateway_name) = local.nlb_gateway_pod_selector
      } : name => [
      {
        maxSkew           = 1
        topologyKey       = "topology.kubernetes.io/zone"
        whenUnsatisfiable = "DoNotSchedule"
        labelSelector     = { matchLabels = selector }
        matchLabelKeys    = ["pod-template-hash"]
      },
      {
        maxSkew           = 1
        topologyKey       = "kubernetes.io/hostname"
        whenUnsatisfiable = "ScheduleAnyway"
        labelSelector     = { matchLabels = selector }
        matchLabelKeys    = ["pod-template-hash"]
      }
    ]
  }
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
      listeners        = local.edge_gateway_listeners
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
          replicas = local.edge_gateway_replicas
        }
        // kgateway's default preStop fails Envoy's readiness, which makes kube-proxy stop forwarding to the
        // terminating pod while the NLB keeps sending new connections to the node until its health checks
        // fail (~100s observed). Keep Envoy ready and sleep until the NLB has marked the node unhealthy instead.
        deploymentOverlay = {
          spec = {
            template = {
              spec = {
                containers = [
                  {
                    name = "kgateway-proxy"
                    lifecycle = {
                      preStop = {
                        sleep = {
                          seconds = local.gateway_drain_seconds
                        }
                      }
                    }
                  }
                ]
              }
            }
          }
        }
        podTemplate = {
          terminationGracePeriodSeconds = local.gateway_drain_seconds + 30
          gracefulShutdown = {
            enabled = false
          }
          topologySpreadConstraints = local.edge_gateway_topology_spread[local.gateway_name]
        }
        envoyContainer = {
          resources = local.edge_gateway_envoy_resources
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
    max_unavailable = 1
    selector {
      match_labels = local.gateway_pod_selector
    }
  }
}

resource "kubectl_manifest" "kgateway_gateway_v2" {
  count      = var.aws_count
  depends_on = [helm_release.kgateway, kubectl_manifest.gateway-certificate, kubectl_manifest.kgateway_gateway_v2_parameters]

  yaml_body = yamlencode({
    apiVersion = "gateway.networking.k8s.io/v1"
    kind       = "Gateway"
    metadata = {
      name      = local.nlb_gateway_name
      namespace = local.kgateway_namespace
    }
    spec = {
      gatewayClassName = "kgateway"
      listeners        = local.edge_gateway_listeners
      infrastructure = {
        parametersRef = {
          group = "gateway.kgateway.dev"
          kind  = "GatewayParameters"
          name  = local.nlb_gateway_parameters_name
        }
      }
    }
  })
}

resource "kubectl_manifest" "kgateway_gateway_v2_parameters" {
  count      = var.aws_count
  depends_on = [helm_release.kgateway]

  yaml_body = yamlencode({
    apiVersion = "gateway.kgateway.dev/v1alpha1"
    kind       = "GatewayParameters"
    metadata = {
      name      = local.nlb_gateway_parameters_name
      namespace = local.kgateway_namespace
    }
    spec = {
      kube = {
        deployment = {
          replicas = local.edge_gateway_replicas
        }
        // The controller deregisters a pod from the NLB as soon as it starts terminating. kgateway's default
        // preStop keeps Envoy serving while that propagates.
        podTemplate = {
          terminationGracePeriodSeconds = local.nlb_gateway_drain_seconds + 30
          gracefulShutdown = {
            enabled          = true
            sleepTimeSeconds = local.nlb_gateway_drain_seconds
          }
          topologySpreadConstraints = local.edge_gateway_topology_spread[local.nlb_gateway_name]
        }
        envoyContainer = {
          resources = local.edge_gateway_envoy_resources
        }
        service = {
          extraAnnotations = {
            "service.beta.kubernetes.io/aws-load-balancer-type"            = "external"
            "service.beta.kubernetes.io/aws-load-balancer-nlb-target-type" = "ip"
            "service.beta.kubernetes.io/aws-load-balancer-scheme"          = "internet-facing"
            "service.beta.kubernetes.io/aws-load-balancer-attributes"      = "load_balancing.cross_zone.enabled=true"
            // Envoy (and e.g. Matomo behind it) should see the real client IP, as with the instance targets today
            "service.beta.kubernetes.io/aws-load-balancer-target-group-attributes" = "preserve_client_ip.enabled=true,deregistration_delay.timeout_seconds=${local.nlb_gateway_drain_seconds}"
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

resource "kubernetes_pod_disruption_budget_v1" "kgateway_edge_v2" {
  count      = var.aws_count
  depends_on = [kubectl_manifest.kgateway_gateway_v2]

  metadata {
    name      = local.nlb_gateway_name
    namespace = local.kgateway_namespace
  }
  spec {
    max_unavailable = 1
    selector {
      match_labels = local.nlb_gateway_pod_selector
    }
  }
}
