module "cert_manager_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = local.module_versions.eks_pod_identity

  name                          = "cert-manager"
  attach_cert_manager_policy    = true
  cert_manager_hosted_zone_arns = ["arn:aws:route53:::hostedzone/*"]

  associations = {
    this = {
      cluster_name    = module.eks_cluster.cluster_name
      namespace       = "cert-manager"
      service_account = "cert-manager"
    }
  }
}
