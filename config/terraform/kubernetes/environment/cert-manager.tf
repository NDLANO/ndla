

resource "helm_release" "cert-manager" {

  chart = ""
  name = "cert-manager"
  namespace = "cert-manager"
}
