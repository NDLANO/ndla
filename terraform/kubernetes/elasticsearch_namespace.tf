resource "kubernetes_namespace" "elasticsearch-ns" {
  metadata {
    name = "elasticsearch"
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
  repository       = local.helm_repositories.elastic.url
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

