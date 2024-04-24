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
