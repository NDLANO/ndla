resource "kubernetes_storage_class" "gp3-base-storage-class" {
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
  storage_provisioner = "ebs.csi.aws.com"
  metadata {
    name = "gp3-default"
    annotations = {
      "storageclass.kubernetes.io/is-default-class" = "false"
    }
  }
  volume_binding_mode = "WaitForFirstConsumer"
  parameters = {
    type = "gp3"
  }
  reclaim_policy = "Delete"
}

resource "kubernetes_storage_class" "gp2" {
  storage_provisioner = "kubernetes.io/aws-ebs"
  metadata {
    name = "gp2"
    annotations = {
      "storageclass.kubernetes.io/is-default-class" = "true"
    }
  }
  parameters = {
    type = "gp2"
  }
  volume_binding_mode = "WaitForFirstConsumer"
  allow_volume_expansion = false
  reclaim_policy = "Delete"
  
}

# This resource is used to remove the default storage class annotation from the gp2 storage class
resource "kubernetes_annotations" "default-storageclass" {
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
