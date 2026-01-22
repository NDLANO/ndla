resource "aws_eks_addon" "kube-proxy-addon-new" {
  cluster_name                = module.eks_cluster.cluster_name
  addon_name                  = "kube-proxy"
  resolve_conflicts_on_update = "OVERWRITE"
  addon_version               = "v1.34.1-eksbuild.2"
}

resource "aws_eks_addon" "coredns-addon-new" {
  cluster_name                = module.eks_cluster.cluster_name
  addon_name                  = "coredns"
  resolve_conflicts_on_update = "OVERWRITE"
  addon_version               = "v1.12.4-eksbuild.1"
}

resource "aws_eks_addon" "vpc-cni-addon-new" {
  cluster_name = module.eks_cluster.cluster_name
  addon_name   = "vpc-cni"
  // NOTE: Only update one minor version at a time!
  // See: https://docs.aws.amazon.com/eks/latest/userguide/workloads-add-ons-available-eks.html#add-ons-vpc-cni
  addon_version               = "v1.21.1-eksbuild.1"
  resolve_conflicts_on_update = "OVERWRITE"

  pod_identity_association {
    role_arn        = module.vpc_cni_pod_identity.iam_role_arn
    service_account = "aws-node"
  }
}

module "vpc_cni_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = "2.7.0"

  name                      = "vpc-cni"
  attach_aws_vpc_cni_policy = true
  aws_vpc_cni_enable_ipv4   = true
}

resource "aws_eks_addon" "eks-pod-identity-agent" {
  cluster_name = module.eks_cluster.cluster_name
  addon_name   = "eks-pod-identity-agent"
  // NOTE: Only update one minor version at a time!
  // See: https://docs.aws.amazon.com/eks/latest/userguide/workloads-add-ons-available-eks.html#add-ons-pod-id
  addon_version               = "v1.3.10-eksbuild.2"
  resolve_conflicts_on_update = "OVERWRITE"
}

resource "aws_eks_addon" "ebs-csi-driver-addon-new" {
  cluster_name                = module.eks_cluster.cluster_name
  addon_name                  = "aws-ebs-csi-driver"
  addon_version               = "v1.54.0-eksbuild.1"
  resolve_conflicts_on_update = "OVERWRITE"

  pod_identity_association {
    role_arn        = module.ebs_csi_driver_pod_identity.iam_role_arn
    service_account = "ebs-csi-controller-sa"
  }
}

module "ebs_csi_driver_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = "2.7.0"

  name                      = "aws-ebs-csi-driver"
  attach_aws_ebs_csi_policy = true
}

resource "aws_eks_addon" "efs_csi_driver" {
  cluster_name                = module.eks_cluster.cluster_name
  addon_name                  = "aws-efs-csi-driver"
  addon_version               = "v2.2.0-eksbuild.1"
  resolve_conflicts_on_update = "OVERWRITE"

  pod_identity_association {
    role_arn        = module.efs_csi_driver_pod_identity.iam_role_arn
    service_account = "efs-csi-controller-sa"
  }
}

module "efs_csi_driver_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = "2.7.0"

  name                      = "aws-efs-csi-driver"
  attach_aws_efs_csi_policy = true
}
