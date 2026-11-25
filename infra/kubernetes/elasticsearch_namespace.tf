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

output "eck-operator-name" {
  value = helm_release.elastic-eck.name
}

# https://www.elastic.co/guide/en/cloud-on-k8s/current/index.html
resource "helm_release" "elastic-eck" {
  chart            = "eck-operator"
  version          = "3.4.0"
  namespace        = "elastic-system"
  create_namespace = true
  repository       = "https://helm.elastic.co"
  name             = "elastic-operator"
}

# We need a storage-class that has `WaitForFirstConsumer`
# Might as well use gp3 since that is faster and cheaper than gp2 in most cases
resource "kubernetes_storage_class" "gp3-storage-class" {
  count               = local.aws_count
  storage_provisioner = "ebs.csi.aws.com"
  metadata {
    name = "gp3-elasticsearch-sc"
  }
  parameters = {
    type = "gp3"
  }
  reclaim_policy      = "Delete"
  volume_binding_mode = "WaitForFirstConsumer"
}

