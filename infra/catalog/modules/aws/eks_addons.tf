resource "aws_eks_addon" "kube-proxy-addon-new" {
  cluster_name                = module.eks_cluster.cluster_name
  addon_name                  = "kube-proxy"
  resolve_conflicts_on_update = "OVERWRITE"
  addon_version               = "v1.37.0-eksbuild.49"
}

resource "aws_eks_addon" "coredns-addon-new" {
  cluster_name                = module.eks_cluster.cluster_name
  addon_name                  = "coredns"
  resolve_conflicts_on_update = "OVERWRITE"
  addon_version               = "v1.14.3-eksbuild.3"
}

resource "aws_eks_addon" "vpc-cni-addon-new" {
  cluster_name = module.eks_cluster.cluster_name
  addon_name   = "vpc-cni"
  // NOTE: Only update one minor version at a time!
  // See: https://docs.aws.amazon.com/eks/latest/userguide/workloads-add-ons-available-eks.html#add-ons-vpc-cni
  addon_version               = "v1.22.2-eksbuild.1"
  resolve_conflicts_on_update = "OVERWRITE"

  pod_identity_association {
    role_arn        = module.vpc_cni_pod_identity.iam_role_arn
    service_account = "aws-node"
  }
}

module "vpc_cni_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = local.module_versions.eks_pod_identity

  name                      = "vpc-cni"
  attach_aws_vpc_cni_policy = true
  aws_vpc_cni_enable_ipv4   = true
}

resource "aws_eks_addon" "eks-pod-identity-agent" {
  cluster_name = module.eks_cluster.cluster_name
  addon_name   = "eks-pod-identity-agent"
  // NOTE: Only update one minor version at a time!
  // See: https://docs.aws.amazon.com/eks/latest/userguide/workloads-add-ons-available-eks.html#add-ons-pod-id
  addon_version               = "v1.3.10-eksbuild.3"
  resolve_conflicts_on_update = "OVERWRITE"
}

resource "aws_eks_addon" "ebs-csi-driver-addon-new" {
  cluster_name                = module.eks_cluster.cluster_name
  addon_name                  = "aws-ebs-csi-driver"
  addon_version               = "v1.62.0-eksbuild.1"
  resolve_conflicts_on_update = "OVERWRITE"

  pod_identity_association {
    role_arn        = module.ebs_csi_driver_pod_identity.iam_role_arn
    service_account = "ebs-csi-controller-sa"
  }
}

module "ebs_csi_driver_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = local.module_versions.eks_pod_identity

  name                      = "aws-ebs-csi-driver"
  attach_aws_ebs_csi_policy = true
}

resource "aws_eks_addon" "efs_csi_driver" {
  cluster_name                = module.eks_cluster.cluster_name
  addon_name                  = "aws-efs-csi-driver"
  addon_version               = "v3.3.0-eksbuild.1"
  resolve_conflicts_on_update = "OVERWRITE"

  pod_identity_association {
    role_arn        = module.efs_csi_controller_pod_identity.iam_role_arn
    service_account = "efs-csi-controller-sa"
  }

  pod_identity_association {
    role_arn        = module.efs_csi_node_pod_identity.iam_role_arn
    service_account = "efs-csi-node-sa"
  }
}

// Use managed policies from https://github.com/kubernetes-sigs/aws-efs-csi-driver/blob/fd3cfcb2f57aad70d0d593990a493254534c5c08/docs/iam-policy-create.md,
// since the eks-pod-identity module's policies are outdated.
module "efs_csi_controller_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = local.module_versions.eks_pod_identity

  name = "aws-efs-csi-controller"
  additional_policy_arns = {
    efsDriver     = "arn:aws:iam::aws:policy/service-role/AmazonEFSCSIDriverPolicy"
    s3FilesDriver = "arn:aws:iam::aws:policy/service-role/AmazonS3FilesCSIDriverPolicy"
    s3FilesClient = "arn:aws:iam::aws:policy/AmazonS3FilesClientFullAccess"
  }
}

module "aws_load_balancer_controller_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = local.module_versions.eks_pod_identity

  name                            = "aws-load-balancer-controller"
  attach_aws_lb_controller_policy = true

  // Required by aws-load-balancer-controller v3, but not yet included in the module's policy
  attach_custom_policy = true
  policy_statements = [
    {
      actions   = ["ec2:ValidateSecurityGroupQuotasForInterface"]
      resources = ["*"]
      effect    = "Allow"
    }
  ]

  associations = {
    this = {
      cluster_name    = module.eks_cluster.cluster_name
      namespace       = "kube-system"
      service_account = "aws-load-balancer-controller"
    }
  }
}

module "efs_csi_node_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = local.module_versions.eks_pod_identity

  name = "aws-efs-csi-node"
  additional_policy_arns = {
    s3FilesClient = "arn:aws:iam::aws:policy/AmazonS3FilesClientFullAccess"
    s3ReadOnly    = "arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess"
    efsUtils      = "arn:aws:iam::aws:policy/AmazonElasticFileSystemsUtils"
  }
}
