locals {
  # Kubernetes probes and Prometheus scrapes (taxonomy-api serves them under `/actuator`).
  otel_untraced_paths = "^/(health(/.*)?|metrics/?|actuator/(health(/.*)?|prometheus))$"

  otel_collector_values = {
    mode         = "deployment"
    replicaCount = local.is_aws ? 2 : 1
    image = {
      repository = "otel/opentelemetry-collector-k8s"
    }
    resources = {
      requests = {
        cpu    = "100m"
        memory = "256Mi"
      }
      limits = {
        # `memory_limiter` starts refusing spans at 55% of this.
        memory = "1536Mi"
      }
    }
    podDisruptionBudget = {
      enabled        = true
      maxUnavailable = 1
    }
    topologySpreadConstraints = [
      for topology_key, when_unsatisfiable in {
        "kubernetes.io/hostname"      = "DoNotSchedule"
        "topology.kubernetes.io/zone" = "ScheduleAnyway"
        } : {
        maxSkew           = 1
        topologyKey       = topology_key
        whenUnsatisfiable = when_unsatisfiable
        labelSelector = {
          matchLabels = {
            "app.kubernetes.io/name"     = "opentelemetry-collector"
            "app.kubernetes.io/instance" = "opentelemetry-collector"
          }
        }
        matchLabelKeys = ["pod-template-hash"]
      }
    ]
    # Keeps receiving spans until clients have stopped being routed to the terminating pod.
    lifecycleHooks = {
      preStop = {
        sleep = {
          seconds = 10
        }
      }
    }
    config = {
      exporters = {
        otlp = {
          endpoint = "tempo.monitoring.svc.cluster.local:4317"
          tls = {
            insecure = true
          }
        }
      }
      processors = {
        // NOTE: Each replica samples independently, so a trace that spans several services can be split between them.
        // That is fine as long as we only drop health and metrics requests, since those stay within one process, which
        // exports over one connection. Policies that need the whole trace require a load balancing tier in front.
        // See: https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/117c83022ff71c8dd75acc0ee6804d1c0b2dc17b/processor/tailsamplingprocessor#scaling-collectors-with-the-tail-sampling-processor
        tail_sampling = {
          decision_wait = "10s"
          policies = [
            {
              name = "drop-health-and-metrics"
              type = "drop"
              drop = {
                drop_sub_policy = [
                  {
                    name = "health-and-metrics-root-span"
                    type = "ottl_condition"
                    ottl_condition = {
                      error_mode = "ignore"
                      # The Scala backend's Tapir spans only have `http.route`, and the Node apps use either
                      # `url.path` or `http.target` depending on which HTTP semantic conventions are emitted.
                      span = [
                        for attribute in ["url.path", "http.target", "http.route"] :
                        "span.kind == SPAN_KIND_SERVER and IsRootSpan() and IsMatch(span.attributes[\"${attribute}\"], \"${local.otel_untraced_paths}\")"
                      ]
                    }
                  }
                ]
              }
            },
            {
              name = "keep-everything-else"
              type = "always_sample"
            },
          ]
        }
      }
      receivers = {
        jaeger     = null
        prometheus = null
        zipkin     = null
      }
      service = {
        pipelines = {
          traces = {
            exporters  = ["otlp"]
            processors = ["memory_limiter", "tail_sampling", "batch"]
            receivers  = ["otlp"]
          }
          metrics = null
          logs    = null
        }
      }
    }
  }
}

resource "helm_release" "opentelemetry-collector" {
  chart      = "opentelemetry-collector"
  name       = "opentelemetry-collector"
  repository = "https://open-telemetry.github.io/opentelemetry-helm-charts"
  version    = "0.158.1"
  namespace  = kubernetes_namespace.monitoring-namespace.metadata.0.name
  values     = [yamlencode(local.otel_collector_values)]

  depends_on = [helm_release.tempo]
}
