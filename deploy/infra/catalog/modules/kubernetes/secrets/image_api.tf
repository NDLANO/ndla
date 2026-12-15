resource "kubernetes_secret" "image-api-secret" {
  metadata {
    name = "image-api-secrets"
  }

  data = {}
}
