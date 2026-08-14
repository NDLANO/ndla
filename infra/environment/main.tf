data "aws_caller_identity" "current" {}

data "aws_eks_cluster" "cluster_new" {
  name = module.eks_cluster.cluster_name
}

data "aws_eks_cluster_auth" "cluster_new" {
  name = module.eks_cluster.cluster_name
}

locals {
  aws_region   = var.aws_region
  cluster_name = "${var.env_name}-eks-cluster-new"
  // NOTE: When updating K8s, you should check compatibility with:
  // Karpenter: https://karpenter.sh/docs/upgrading/compatibility/
  // ECK: https://www.elastic.co/support/matrix#matrix_kubernetes
  // As well as the installed EKS addons.
  kubernetes_version  = "1.36"
  karpenter_namespace = "karpenter"

  vpc_name = "${var.env_name}-vpc"

  create_dns_records = var.ingress_domain_name != ""

  // https://docs.aws.amazon.com/general/latest/gr/elb.html
  elb_route_53_zone_ids = {
    "eu-west-1" = "Z2IFOLAFXWLO4F"
  }

  control_plane_private_subnets = [
    module.vpc.private_subnets[0],
    module.vpc.private_subnets[1],
    module.vpc.private_subnets[2]
  ]
  control_plane_public_subnets = [
    module.vpc.public_subnets[0],
    module.vpc.public_subnets[1],
    module.vpc.public_subnets[2]
  ]

  worker_private_subnets = [
    module.vpc.private_subnets[3],
    module.vpc.private_subnets[4],
    module.vpc.private_subnets[5]
  ]
}

// https://github.com/terraform-providers/terraform-provider-aws/issues/5218
resource "aws_iam_service_linked_role" "es" {
  aws_service_name = "es.amazonaws.com"
}

module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = local.module_versions.vpc

  name = local.vpc_name
  cidr = "10.1.0.0/16"

  azs = var.vpc_availability_zones
  private_subnets = [
    // CONTROL PLANE SUBNETS
    "10.1.1.0/24",
    "10.1.2.0/24",
    "10.1.3.0/24",

    // WORKER SUBNETS
    "10.1.16.0/20",
    "10.1.32.0/20",
    "10.1.48.0/20"
  ]

  public_subnets = [
    // CONTROL PLANE SUBNETS
    "10.1.101.0/24",
    "10.1.102.0/24",
    "10.1.103.0/24"
  ]

  enable_nat_gateway     = true
  one_nat_gateway_per_az = true
  single_nat_gateway     = contains(["test", "staging"], var.env_name)

  enable_dns_hostnames = true

  map_public_ip_on_launch = true

  tags = {
    // See this for an explanation of why we need this tag
    // https://docs.aws.amazon.com/eks/latest/userguide/network_reqs.html
    "kubernetes.io/cluster/${local.cluster_name}" = "shared"
  }

  private_subnet_tags = {
    "kubernetes.io/role/internal-elb" = 1
  }
}

module "vpc_endpoints" {
  source  = "terraform-aws-modules/vpc/aws//modules/vpc-endpoints"
  version = local.module_versions.vpc

  vpc_id = module.vpc.vpc_id

  endpoints = {
    s3 = {
      service      = "s3"
      service_type = "Gateway"
      route_table_ids = concat(
        module.vpc.private_route_table_ids,
        module.vpc.public_route_table_ids,
      )
    }
  }
}

module "eks_cluster" {
  // TODO: Change to upstream when they support `kube_scheduler_config`: https://github.com/terraform-aws-modules/terraform-aws-eks/pull/3741
  source = "github.com/amatho/terraform-aws-eks?ref=cd0e2c822471ce0182e8913c00e486d748fb25a5"
  // version = local.module_versions.eks

  kubernetes_version = local.kubernetes_version

  name       = local.cluster_name
  subnet_ids = concat(local.control_plane_private_subnets, local.control_plane_public_subnets)
  vpc_id     = module.vpc.vpc_id

  create_kms_key    = false
  encryption_config = null

  endpoint_public_access  = true
  endpoint_private_access = true

  additional_security_group_ids = [aws_security_group.node_group_sg.id]
  node_security_group_tags = {
    "karpenter.sh/discovery" = local.cluster_name
  }

  kube_scheduler_config = {
    node_resources_fit = {
      scoring_strategy = {
        type = "MostAllocated"
      }
    }
  }

  fargate_profiles = {
    karpenter = {
      subnet_ids = local.control_plane_private_subnets
      selectors = [
        {
          namespace = local.karpenter_namespace
        }
      ]
      iam_role_policy_statements = [
        {
          sid    = "AllowCloudWatchLogs"
          effect = "Allow"
          actions = [
            "logs:CreateLogStream",
            "logs:CreateLogGroup",
            "logs:DescribeLogStreams",
            "logs:PutLogEvents",
            "logs:PutRetentionPolicy"
          ]
          resources = ["*"]
        }
      ]
    }
  }
}

// Policy for allowing IRSA with Karpenter Service Account
data "aws_iam_policy_document" "karpenter_controller_assume_role_policy" {
  statement {
    effect = "Allow"

    principals {
      type        = "Federated"
      identifiers = [module.eks_cluster.oidc_provider_arn]
    }

    condition {
      test     = "StringEquals"
      variable = "${module.eks_cluster.oidc_provider}:sub"
      values   = ["system:serviceaccount:${local.karpenter_namespace}:karpenter"]
    }

    # https://aws.amazon.com/premiumsupport/knowledge-center/eks-troubleshoot-oidc-and-irsa/?nc1=h_ls
    condition {
      test     = "StringEquals"
      variable = "${module.eks_cluster.oidc_provider}:aud"
      values   = ["sts.amazonaws.com"]
    }

    actions = ["sts:AssumeRoleWithWebIdentity"]
  }
}

module "karpenter" {
  source  = "terraform-aws-modules/eks/aws//modules/karpenter"
  version = local.module_versions.eks

  cluster_name = module.eks_cluster.cluster_name

  enable_inline_policy = true // Avoids hitting policy size limit

  // Fargate does not support Pod Identity, so we need to use IRSA. This policy allows this.
  iam_role_source_assume_policy_documents = [
    data.aws_iam_policy_document.karpenter_controller_assume_role_policy.json
  ]

  node_iam_role_use_name_prefix = false
  node_iam_role_name            = "karpenter-node-role-${var.env_name}"

  create_pod_identity_association = false // No need to create this as long as we use Fargate
  namespace                       = local.karpenter_namespace
  create_access_entry             = false
}

resource "aws_security_group" "worker_group_sg" {
  vpc_id = module.vpc.vpc_id
  tags = {
    "karpenter.sh/discovery" = local.cluster_name
  }
}

resource "aws_vpc_security_group_ingress_rule" "worker_group_ingress_rule" {
  security_group_id            = aws_security_group.worker_group_sg.id
  ip_protocol                  = -1
  description                  = "Allow all traffic within the worker group"
  referenced_security_group_id = aws_security_group.worker_group_sg.id
}

resource "aws_vpc_security_group_egress_rule" "worker_group_egress_rule" {
  security_group_id = aws_security_group.worker_group_sg.id
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = -1
}

resource "aws_security_group" "node_group_sg" {
  vpc_id = module.vpc.vpc_id
}

resource "aws_vpc_security_group_egress_rule" "node_group_egress_rule" {
  security_group_id = aws_security_group.node_group_sg.id
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = -1
}

resource "aws_vpc_security_group_ingress_rule" "cluster_control_plane_worker_ingress_rule" {
  security_group_id            = aws_security_group.worker_group_sg.id
  from_port                    = 0
  ip_protocol                  = "TCP"
  to_port                      = 65535
  description                  = "Allow all traffic from control plane to the worker nodes"
  referenced_security_group_id = aws_security_group.node_group_sg.id
}

resource "aws_vpc_security_group_ingress_rule" "worker_node_ingress_rule" {
  security_group_id            = aws_security_group.worker_group_sg.id
  from_port                    = 443
  ip_protocol                  = "TCP"
  to_port                      = 443
  referenced_security_group_id = aws_security_group.node_group_sg.id
}

resource "aws_vpc_security_group_ingress_rule" "node_worker_ingress_rule" {
  security_group_id            = aws_security_group.node_group_sg.id
  from_port                    = 443
  ip_protocol                  = "TCP"
  to_port                      = 443
  referenced_security_group_id = aws_security_group.worker_group_sg.id
}

resource "aws_vpc_security_group_ingress_rule" "worker_cluster_control_plane_rule" {
  security_group_id            = aws_security_group.node_group_sg.id
  from_port                    = 1025
  ip_protocol                  = "TCP"
  to_port                      = 65535
  referenced_security_group_id = aws_security_group.worker_group_sg.id
}
