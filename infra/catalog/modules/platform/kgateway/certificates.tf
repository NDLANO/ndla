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
        var.tld,
        "*.${var.tld}",
        "ca.h5p.${var.tld}",
        "hub.h5p.${var.tld}",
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
