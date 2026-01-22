resource "kubernetes_secret" "learningpath-api-secret" {
  metadata {
    name = "learningpath-api-secrets"
  }

  data = {}
}
