locals {
  gateway_certificate_name = "kic-certificate"
  gateway_certificate = {
    apiVersion = "cert-manager.io/v1"
    kind       = "Certificate"
    metadata = {
      name      = "kic-gateway-certificate"
      namespace = var.kong_namespace
    }
    spec = {
      secretName = local.gateway_certificate_name
      dnsNames = [
        var.host_helpers.api_gateway,
        var.host_helpers.tld,
        var.host_helpers.editorialfrontend,
        var.host_helpers.ndlafrontend,
        var.host_helpers.learningpathfrontend,
        var.host_helpers.grafana,
        var.host_helpers.arena,
        var.host_helpers.matomo_domain,
        var.host_helpers.bookstack_kvalitet,
        var.host_helpers.airbyte,
        var.host_helpers.metabase_domain,
        var.host_helpers.chartrepo
      ]
      issuerRef = {
        name = var.cluster_issuer_name
        kind = "ClusterIssuer"
      }
    }
  }
}

resource "kubectl_manifest" "gateway-certificate" {
  depends_on = [var.cert-manager, helm_release.kong-ingress-controller]
  yaml_body  = yamlencode(local.gateway_certificate)
}
