data "aws_eks_cluster" "cluster_new" {
  name = module.eks_cluster.cluster_name
}

data "aws_eks_cluster_auth" "cluster_new" {
  name = module.eks_cluster.cluster_name
}

/* data "aws_eks_cluster" "cluster" {
  name = module.eks.cluster_id
} */

/* data "aws_eks_cluster_auth" "cluster" {
  name = module.eks.cluster_id
} */

locals {
  aws_region          = var.aws_region
  cluster_name        = "${var.env_name}-eks-cluster"
  kubeconfig_filename = "kubeconfig-${var.env_name}"

  vpc_name            = "${var.env_name}-vpc"
  default_domain_name = "${var.env_name}.api.ndla.no"
  domain_name         = replace(var.domain_name, "_", "-")

  create_dns_records = var.ingress_domain_name != ""

  enable_linkerd = var.enable_linkerd

  user_data_path = "../../scripts/cloudinit_instance.sh"

  env_ndla_no_zone_id = var.env-zone-id-override != null ? var.env-zone-id-override : aws_route53_zone.env-ndla-no.0.zone_id

  // https://docs.aws.amazon.com/general/latest/gr/rande.html
  elb_route_53_zone_ids = {
    "eu-west-1" = "Z32O12XQLNTSW2"
  }

  # Additional IAM users to add to the k8s aws-auth configmap.
  map_users = [
    {
      userarn  = "arn:aws:iam::784120951859:user/jonnat"
      username = "jonnat"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/gv"
      username = "gv"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/travisci-release"
      username = "travisci-release"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/bartra"
      username = "bartra"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/hliodden"
      username = "hliodden"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/joncar"
      username = "joncar"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/katrinewist"
      username = "katrinewist"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/mapoken"
      username = "mapoken"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/evejoh"
      username = "evejoh"
      groups   = ["system:masters"]
    }

  ]

  kms_list = [
    "arn:aws:iam::784120951859:user/jonnat",
    "arn:aws:iam::784120951859:user/gv",
    "arn:aws:iam::784120951859:user/travisci-release",
    "arn:aws:iam::784120951859:user/bartra",
    "arn:aws:iam::784120951859:user/hliodden",
    "arn:aws:iam::784120951859:user/joncar",
    "arn:aws:iam::784120951859:user/katrinewist",
    "arn:aws:iam::784120951859:user/mapoken",
    "arn:aws:iam::784120951859:user/evejoh"
    ]

  # Additional AWS account numbers to add to the aws-auth configmap.
  map_accounts = [
    "784120951859",
  ]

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
  version = "3.18.1"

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

  enable_nat_gateway = true
  enable_vpn_gateway = false

  enable_dns_hostnames = true

  tags = {
    Terraform   = "true"
    Environment = var.env_name
    // See this for an explanation of why we need this tag
    // https://docs.aws.amazon.com/eks/latest/userguide/network_reqs.html
    "kubernetes.io/cluster/${local.cluster_name}" = "shared"
    "kubernetes.io/cluster/${local.cluster_name}-new" = "shared"
  }

  private_subnet_tags = {
    "kubernetes.io/role/internal-elb" = 1
  }
}

/* module "eks" {
  source  = "terraform-aws-modules/eks/aws"
  version = "17.18.0"

  cluster_version = "1.22"

  cluster_name    = local.cluster_name
  kubeconfig_name = var.env_name
  subnets         = concat(local.control_plane_private_subnets, local.control_plane_public_subnets)
  tags = {
    Environment                                       = var.env_name
    "k8s.io/cluster-autoscaler/enabled"               = "true"
    "k8s.io/cluster-autoscaler/${local.cluster_name}" = "enabled"
  }
  vpc_id = module.vpc.vpc_id

  map_users    = local.map_users
  map_accounts = local.map_accounts

  worker_groups = [
    {
      // On demand group in case spot group is too expensive
      name                  = "ondemandscalinggroup"
      instance_type         = var.instance_type_list[0]
      asg_desired_capacity  = var.min_worker_instances
      asg_max_size          = var.max_worker_instances
      asg_min_size          = 0
      autoscaling_enabled   = true
      protect_from_scale_in = true
      enable_monitoring     = false
      root_volume_size      = "20"
      key_name              = aws_key_pair.worker_node_key_pair.key_name
      subnets               = local.worker_private_subnets
      kubelet_extra_args = join(" ", [
        "--node-labels=node.kubernetes.io/worker=true",
        "--register-with-taints=node.kubernetes.io/worker=true:PreferNoSchedule,custom/worker-ready=true",
        var.additional_kubelet_extra_args
      ])
    }
  ]

  worker_groups_launch_template = [
    {
      // Spot group, this should hopefully be the one that is used
      name                    = "spotscalinggroup"
      override_instance_types = var.instance_type_list
      asg_desired_capacity    = var.min_worker_instances
      asg_max_size            = var.max_worker_instances
      asg_min_size            = var.min_worker_instances
      autoscaling_enabled     = true
      protect_from_scale_in   = true
      enable_monitoring       = false
      root_volume_size        = "20"
      key_name                = aws_key_pair.worker_node_key_pair.key_name
      max_spot_price          = var.spot_price
      subnets                 = local.worker_private_subnets
      kubelet_extra_args = join(" ", [
        "--node-labels=node.kubernetes.io/lifecycle=spot,node.kubernetes.io/spot-worker=true,custom/worker-ready=true",
        var.additional_kubelet_extra_args
      ])
    }
  ]
} */

 module "eks_cluster" {
  source  = "terraform-aws-modules/eks/aws"
  version = "19.5.1"

  cluster_version = "1.22"

  cluster_name    = "${local.cluster_name}-new"
  subnet_ids      = concat(local.control_plane_private_subnets, local.control_plane_public_subnets)
  tags = {
    Environment                                           = var.env_name
    "k8s.io/cluster-autoscaler/enabled"                   = "true"
    "k8s.io/cluster-autoscaler/${local.cluster_name}-new" = "enabled"
  }
  vpc_id = module.vpc.vpc_id

  #kms_key_owners = local.kms_list

  create_kms_key = false
  cluster_encryption_config = {}

  cluster_endpoint_public_access = true
  cluster_endpoint_private_access = true

  cluster_additional_security_group_ids = [aws_security_group.node_group_sg.id]

  self_managed_node_group_defaults = {
    instance_type         = var.instance_type_list[0]
    autoscaling_enabled   = true
    protect_from_scale_in = true
    enable_monitoring     = false
    root_volume_size      = "20"
    key_name              = aws_key_pair.worker_node_key_pair.key_name
    subnet_ids            = local.worker_private_subnets
    vpc_security_group_ids = [aws_security_group.worker_group_sg.id]
    iam_role_additional_policies = {
        additional = aws_iam_policy.k8s_worker_policy.arn
      }
    metadata_options = {
      http_tokens = "optional", # To enable IMDSv1 
    }
  }

  self_managed_node_groups = {
    on_demand = {
      name = "ondemandscalinggroup-new"
      iam_role_name = "ondemandscalinggroup-new-node-role"
      iam_role_use_name_prefix = false
      desired_size          = 0
      max_size              = var.max_worker_instances
      min_size              = 0
      bootstrap_extra_args  = join(" ", [
        "--kubelet_extra_args '",
        "--node-labels=node.kubernetes.io/worker=true",
        "--register-with-taints=node.kubernetes.io/worker=true:PreferNoSchedule,custom/worker-ready=true",
        var.additional_kubelet_extra_args,
        "'"
      ])
    },
    spot_group = {
      name = "spotscalinggroup-new"
      iam_role_name = "spotscalinggroup-new-node-role"
      iam_role_use_name_prefix = false
      desired_size          = var.min_worker_instances
      max_size              = var.max_worker_instances
      min_size              = var.min_worker_instances
      max_spot_price        = var.spot_price
      bootstrap_extra_args  = join(" ", [
        "--kubelet_extra_args '",
        "--node-labels=node.kubernetes.io/lifecycle=spot,node.kubernetes.io/spot-worker=true,custom/worker-ready=true",
        var.additional_kubelet_extra_args,
        "'"
      ])
    }
  }

}

resource "aws_eks_addon" "kube-proxy-addon" {
  cluster_name  = local.cluster_name
  addon_name    = "kube-proxy"
  addon_version = "v1.21.14-eksbuild.2"
}

resource "aws_eks_addon" "coredns-addon" {
  cluster_name      = local.cluster_name
  addon_name        = "coredns"
  resolve_conflicts = "OVERWRITE"
  addon_version     = "v1.8.4-eksbuild.1"
}

resource "aws_eks_addon" "vpc-cni-addon" {
  cluster_name      = local.cluster_name
  addon_name        = "vpc-cni"
  addon_version     = "v1.11.2-eksbuild.1"
  resolve_conflicts = "OVERWRITE"
}

resource "aws_eks_addon" "ebs-csi-driver-addon" {
  cluster_name      = local.cluster_name
  addon_name        = "aws-ebs-csi-driver"
  addon_version     = "v1.13.0-eksbuild.2"
  resolve_conflicts = "OVERWRITE"
}

resource "aws_eks_addon" "kube-proxy-addon-new" {
  cluster_name  = "${local.cluster_name}-new"
  addon_name    = "kube-proxy"
  addon_version = "v1.21.14-eksbuild.2"
}

resource "aws_eks_addon" "coredns-addon-new" {
  cluster_name      = "${local.cluster_name}-new"
  addon_name        = "coredns"
  resolve_conflicts = "OVERWRITE"
  addon_version     = "v1.8.4-eksbuild.1"
}

resource "aws_eks_addon" "vpc-cni-addon-new" {
  cluster_name      = "${local.cluster_name}-new"
  addon_name        = "vpc-cni"
  addon_version     = "v1.11.2-eksbuild.1"
  resolve_conflicts = "OVERWRITE"
}

resource "aws_eks_addon" "ebs-csi-driver-addon-new" {
  cluster_name      = "${local.cluster_name}-new"
  addon_name        = "aws-ebs-csi-driver"
  addon_version     = "v1.13.0-eksbuild.2"
  resolve_conflicts = "OVERWRITE"
}

resource "aws_security_group" "worker_group_sg" {
  vpc_id      = module.vpc.vpc_id
  
  // TODO: If cluster cant connect to LB we might need this rule connected to ELB SG
  /*ingress {
    from_port = 0
    to_port   = 0
    protocol  = -1
    security_groups = ELB sg
  }   */
  ingress {
    from_port = 0
    to_port   = 0
    protocol  = -1
    self = true
  }
  egress {
    from_port = 0
    to_port   = 0
    protocol  = -1
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_security_group_rule" "worker_node_rule" {
  type      = "ingress"
  from_port = 443
  to_port   = 443
  protocol  = "TCP"
  source_security_group_id =  aws_security_group.node_group_sg.id
  security_group_id = aws_security_group.worker_group_sg.id
}

resource "aws_security_group" "node_group_sg" {
  vpc_id      = module.vpc.vpc_id

  egress {
    from_port = 0
    to_port   = 0
    protocol  = -1
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_security_group_rule" "node_worker_rule" {
  type      = "ingress"
  from_port = 443
  to_port   = 443
  protocol  = "TCP"
  security_group_id =  aws_security_group.node_group_sg.id
  source_security_group_id = aws_security_group.worker_group_sg.id
}

resource "aws_security_group_rule" "worker_cluster_control_plane_rule" { 
  type      = "ingress"
  from_port = 1025
  to_port   = 65535
  protocol  = "TCP"
  security_group_id =  aws_security_group.node_group_sg.id
  source_security_group_id = aws_security_group.worker_group_sg.id
} 