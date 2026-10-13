resource "kubernetes_namespace" "opentelemetry-operator-namespace" {
  metadata {
    name = "opentelemetry-operator-system"
  }
}

locals {
  otel_exporter_endpoint = "http://opentelemetry-collector.monitoring.svc.cluster.local:4318"

  # renovate: datasource=docker depName=ghcr.io/open-telemetry/opentelemetry-operator/autoinstrumentation-java
  otel_java_agent_version = "2.27.0"

  opentelemetry_operator_values = {
    replicaCount = local.is_aws ? 2 : 1
    admissionWebhooks = {
      certManager = {
        enabled = true
      }
    }
  }
}

resource "helm_release" "opentelemetry-operator" {
  chart      = "opentelemetry-operator"
  name       = "opentelemetry-operator"
  repository = "https://open-telemetry.github.io/opentelemetry-helm-charts"
  version    = "0.90.4"
  namespace  = kubernetes_namespace.opentelemetry-operator-namespace.metadata[0].name
  values     = [yamlencode(local.opentelemetry_operator_values)]

  # The webhook needs cert-manager CRDs/issuer available before it can start.
  depends_on = [helm_release.cert-manager]
}

# Auto-instrumentation config resolved by the operator's pod-mutating webhook for any
# pod in `default` annotated with instrumentation.opentelemetry.io/inject-{java,nodejs}.
resource "kubectl_manifest" "ndla-instrumentation" {
  depends_on = [helm_release.opentelemetry-operator]
  yaml_body = yamlencode({
    apiVersion = "opentelemetry.io/v1alpha1"
    kind       = "Instrumentation"
    metadata = {
      name      = "ndla"
      namespace = "default"
    }
    spec = {
      exporter = {
        endpoint = local.otel_exporter_endpoint
      }
      propagators = ["tracecontext", "baggage"]
      sampler = {
        type = "parentbased_always_on"
      }
      resource = {
        resourceAttributes = {
          "deployment.environment" = var.env_name
        }
      }
      env = [
        {
          name  = "OTEL_EXPORTER_OTLP_PROTOCOL"
          value = "http/protobuf"
        },
        {
          name  = "OTEL_METRICS_EXPORTER"
          value = "none"
        },
        {
          name  = "OTEL_LOGS_EXPORTER"
          value = "none"
        },
      ]
      java = {
        # TODO: Remove explicit image pinning when operator changes default version.
        #       The operator still defaults Java auto-instrumentation to the last 1.x
        #       agent (1.33.6 in operator 0.126.0), so pin the 2.x agent explicitly since we utilize a 2.x netty toggle.
        image = "ghcr.io/open-telemetry/opentelemetry-operator/autoinstrumentation-java:${local.otel_java_agent_version}"
        env = [
          # NOTE: Tapir SERVER spans are created by hand in NdlaTracing in backend.
          # Let the agent instrument everything except raw Netty so we don't get duplicate spans.
          {
            name  = "OTEL_INSTRUMENTATION_NETTY_ENABLED"
            value = "false"
          },
          {
            name  = "OTEL_INSTRUMENTATION_NETTY_4_1_ENABLED"
            value = "false"
          },
          {
            name  = "OTEL_JAVAAGENT_LOGGING"
            value = "application"
          },
        ]
      }
      nodejs = {
        env = [
          {
            name  = "OTEL_NODE_DISABLED_INSTRUMENTATIONS"
            value = "fs"
          },
        ]
      }
    }
  })
}
