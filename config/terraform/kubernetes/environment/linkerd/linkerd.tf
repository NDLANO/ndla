data "helm_repository" "linkerd-stable" {
  name = "linkerd"
  url  = "https://helm.linkerd.io/stable"
}

resource "helm_release" "linkerd-install" {
  name = "linkerd"
  chart = "linkerd2"
  repository = data.helm_repository.linkerd-stable.metadata.0.name
  version = "2.7.1"

  set {
    name = "identity.issuer.crtExpiry"
    value = "2120-01-01T00:00:00Z"
  }

  set_sensitive {
    name = "global.identityTrustAnchorsPEM"
    value = file("${path.module}/certificate/ca.crt")
  }

  set_sensitive {
    name = "identity.issuer.tls.crtPEM"
    value = file("${path.module}/certificate/issuer.crt")
  }

  set_sensitive {
    name = "identity.issuer.tls.keyPEM"
    value = file("${path.module}/certificate/issuer.key")
  }

  values = [
    file("${path.module}/values-ha.yaml")
  ]
}

