resource "kubernetes_storage_class" "gp3-base-storage-class" {
  count               = local.aws_count
  storage_provisioner = "ebs.csi.aws.com"
  metadata {
    name = "gp3"
  }
  parameters = {
    type = "gp3"
  }
  reclaim_policy = "Delete"
}

resource "kubernetes_storage_class" "gp3-default-storage-class" {
  count               = local.aws_count
  storage_provisioner = "ebs.csi.aws.com"
  metadata {
    name = "gp3-default"
    annotations = {
      "storageclass.kubernetes.io/is-default-class" = "true"
    }
  }
  volume_binding_mode = "WaitForFirstConsumer"
  parameters = {
    type = "gp3"
  }
  reclaim_policy = "Delete"
}

resource "kubernetes_storage_class" "gp2" {
  count               = local.aws_count
  storage_provisioner = "kubernetes.io/aws-ebs"
  metadata {
    name = "gp2"
  }
  parameters = {
    fsType = "ext4"
    type   = "gp2"
  }
  allow_volume_expansion = false
  volume_binding_mode    = "WaitForFirstConsumer"
  reclaim_policy         = "Delete"

}

# This resource is used to remove the default storage class annotation from the gp2 storage class
resource "kubernetes_annotations" "default-storageclass" {
  count       = local.aws_count
  api_version = "storage.k8s.io/v1"
  kind        = "StorageClass"
  force       = "true"

  metadata {
    name = "gp2"
  }
  annotations = {
    "storageclass.kubernetes.io/is-default-class" = "false"
  }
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
