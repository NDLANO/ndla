resource "kubernetes_manifest" "efs_storage_class" {
  count = local.aws_count
  manifest = {
    "apiVersion" = "storage.k8s.io/v1"
    "kind"       = "StorageClass"
    "metadata" = {
      "name" = "efs-sc"
    }
    "provisioner" = "efs.csi.aws.com"
  }
}
