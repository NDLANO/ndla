resource "helm_release" "efs_csi_driver" {
  name       = "aws-efs-csi-driver"
  repository = "https://kubernetes-sigs.github.io/aws-efs-csi-driver"
  chart      = "aws-efs-csi-driver"
  namespace  = "kube-system"

  set = [{
    name  = "controller.serviceAccount.create"
    value = "true"
    }, {
    name  = "controller.serviceAccount.name"
    value = "efs-csi-controller-sa"
  }]
}

resource "kubernetes_manifest" "efs_storage_class" {
  manifest = {
    "apiVersion" = "storage.k8s.io/v1"
    "kind"       = "StorageClass"
    "metadata" = {
      "name" = "efs-sc"
    }
    "provisioner" = "efs.csi.aws.com"
  }
}
