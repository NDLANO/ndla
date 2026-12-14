resource "kubernetes_namespace" "elasticsearch-ns" {
  metadata {
    name = "elasticsearch"
  }
}

resource "kubernetes_config_map_v1" "elasticsearch_hyph" {
  metadata {
    name      = "elasticsearch-hyph"
    namespace = kubernetes_namespace.elasticsearch-ns.metadata[0].name
  }
  binary_data = {
    for f in fileset("${path.module}/elasticsearch-multi/files/hyph", "*") :
    f => filebase64("${path.module}/elasticsearch-multi/files/hyph/${f}")
    if !startswith(f, ".")
  }
}

resource "kubernetes_config_map_v1" "elasticsearch_compound_words" {
  metadata {
    name      = "elasticsearch-compound-words"
    namespace = kubernetes_namespace.elasticsearch-ns.metadata[0].name
  }
  data = {
    "compound-words-norwegian-wordlist.txt" = file(
      "${path.module}/elasticsearch-multi/files/compound-words-norwegian-wordlist.txt"
    )
  }
}

output "elasticsearch-ns-name" {
  value = kubernetes_namespace.elasticsearch-ns.metadata.0.name
}
