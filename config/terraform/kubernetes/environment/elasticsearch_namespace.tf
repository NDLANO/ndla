resource "kubernetes_namespace" "elasticsearch-ns" {
  metadata {
    name = "elasticsearch"
  }
}
