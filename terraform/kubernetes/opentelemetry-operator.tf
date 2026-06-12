data "local_file" "opentelemetry-operator-version" {
  filename = "${path.module}/opentelemetry-operator-version.txt"
}

resource "kubernetes_namespace" "opentelemetry-operator-namespace" {
  metadata {
    name = "opentelemetry-operator-system"
  }
}

locals {
  # Apps send OTLP to the collector, which forwards to Tempo. The operator injects
  # this endpoint (and OTEL_SERVICE_NAME / resource attributes) into annotated pods,
  # replacing the per-app SDK setup and the OTEL_* vars in the common config map.
  otel_exporter_endpoint = "http://opentelemetry-collector.monitoring.svc.cluster.local:4318"

  opentelemetry_operator_values = {
    # Use the cluster's existing cert-manager to issue the webhook certificates.
    admissionWebhooks = {
      certManager = {
        enabled = true
      }
    }
    manager = {
      # We only use auto-instrumentation, not the OpenTelemetryCollector CRD.
      collectorImage = {}
    }
  }
}

resource "helm_release" "opentelemetry-operator" {
  chart      = "opentelemetry-operator"
  name       = "opentelemetry-operator"
  repository = local.helm_repositories.opentelemetry.url
  version    = trimspace(data.local_file.opentelemetry-operator-version.content)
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
      ]
      java = {
        image = "ghcr.io/open-telemetry/opentelemetry-operator/autoinstrumentation-java:2.27.0"
        env = [
          # Tapir SERVER spans are created by hand in NdlaTracing; let the agent
          # instrument everything except raw Netty so we don't get duplicate spans.
          {
            name  = "OTEL_INSTRUMENTATION_NETTY_ENABLED"
            value = "false"
          },
          {
            name  = "OTEL_INSTRUMENTATION_NETTY_4_1_ENABLED"
            value = "false"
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
