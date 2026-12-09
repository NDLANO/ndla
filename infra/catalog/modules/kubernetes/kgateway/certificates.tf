resource "kubectl_manifest" "gateway-certificate" {
  depends_on = [helm_release.kgateway]

  yaml_body = yamlencode({
    apiVersion = "cert-manager.io/v1"
    kind       = "Certificate"
    metadata = {
      name      = local.gateway_certificate_name
      namespace = local.kgateway_namespace
    }
    spec = {
      secretName = local.gateway_certificate_name
      dnsNames = [
        var.host_helpers.tld,
        "*.${var.host_helpers.tld}",
        "ca.h5p.${var.host_helpers.tld}",
        "hub.h5p.${var.host_helpers.tld}",
      ]
      privateKey = {
        algorithm = "ECDSA"
        size      = 384
      }
      issuerRef = {
        name = var.cluster_issuer_name
        kind = "ClusterIssuer"
      }
    }
  })
}
