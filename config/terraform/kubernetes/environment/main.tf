data "aws_eks_cluster" "cluster_new" {
  name = module.eks_cluster.cluster_name
}

data "aws_eks_cluster_auth" "cluster_new" {
  name = module.eks_cluster.cluster_name
}

locals {
  aws_region          = var.aws_region
  cluster_name        = "${var.env_name}-eks-cluster"
  kubeconfig_filename = "kubeconfig-${var.env_name}"

  vpc_name            = "${var.env_name}-vpc"
  default_domain_name = "${var.env_name}.api.ndla.no"
  domain_name         = replace(var.domain_name, "_", "-")

  create_dns_records = var.ingress_domain_name != ""

  env_ndla_no_zone_id = var.env-zone-id-override != null ? var.env-zone-id-override : aws_route53_zone.env-ndla-no.0.zone_id

  // https://docs.aws.amazon.com/general/latest/gr/rande.html
  elb_route_53_zone_ids = {
    "eu-west-1" = "Z32O12XQLNTSW2"
  }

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
  version = "5.19.0"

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

  map_public_ip_on_launch = true

  tags = {
    Terraform   = "true"
    Environment = var.env_name
    // See this for an explanation of why we need this tag
    // https://docs.aws.amazon.com/eks/latest/userguide/network_reqs.html
    "kubernetes.io/cluster/${local.cluster_name}"     = "shared"
    "kubernetes.io/cluster/${local.cluster_name}-new" = "shared"
  }

  private_subnet_tags = {
    "kubernetes.io/role/internal-elb" = 1
  }
}

module "eks_cluster" {
  source  = "terraform-aws-modules/eks/aws"
  version = "20.34.0"

  cluster_version = "1.33" # UPDATE CLUSTER-AUTOSCALING WHEN UPGRADING VERSION https://github.com/kubernetes/autoscaler/tree/master/cluster-autoscaler#releases

  cluster_name = "${local.cluster_name}-new"
  subnet_ids   = concat(local.control_plane_private_subnets, local.control_plane_public_subnets)
  tags = {
    Environment = var.env_name
  }
  vpc_id = module.vpc.vpc_id

  create_kms_key            = false
  cluster_encryption_config = {}

  cluster_endpoint_public_access  = true
  cluster_endpoint_private_access = true

  cluster_additional_security_group_ids = [aws_security_group.node_group_sg.id]

  self_managed_node_group_defaults = {
    ami_type              = "AL2023_x86_64_STANDARD"
    instance_type         = var.instance_type_list[0]
    autoscaling_enabled   = true
    protect_from_scale_in = true
    enable_monitoring     = false
    block_device_mappings = {
      xvda = {
        device_name = "/dev/xvda"
        ebs = {
          delete_on_termination = true
          encrypted             = false
          volume_size           = 50
          volume_type           = "gp3"
        }

      }
    }
    key_name               = aws_key_pair.worker_node_key_pair.key_name
    subnet_ids             = local.worker_private_subnets
    vpc_security_group_ids = [aws_security_group.worker_group_sg.id]
    iam_role_additional_policies = {
      additional = aws_iam_policy.k8s_worker_policy.arn
    }
    metadata_options = {
      http_tokens = "optional", # To enable IMDSv1
    }
  }

  self_managed_node_groups = {
    main_group = {
      name = "main_scaling_group-${var.env_name}"

      min_size     = var.min_worker_instances
      max_size     = var.max_worker_instances
      desired_size = var.min_worker_instances

      iam_role_name            = "main-group-worker-role-${var.env_name}"
      iam_role_use_name_prefix = false

      autoscaling_group_tags = {
        "k8s.io/cluster-autoscaler/enabled"                   = "true"
        "k8s.io/cluster-autoscaler/${local.cluster_name}-new" = "enabled"
      }

      use_mixed_instances_policy = true
      mixed_instances_policy = {
        instances_distribution = {
          on_demand_base_capacity                  = 0
          on_demand_percentage_above_base_capacity = 0
          spot_allocation_strategy                 = "lowest-price"
          spot_instance_pools                      = 10 // As recommended with `lowest-price` https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-mixed-instances-groups.html#spot-best-practices
        }

        override = [
          for it in var.instance_type_list : {
            instance_type = it
          }
        ]
      }

    }
  }

  eks_managed_node_groups = {
    static_nodes = {
      name = "static-nodes-${var.env_name}"

      ami_type = "AL2023_x86_64_STANDARD"
      instance_types = [
        "t3a.2xlarge",
        "t3.2xlarge",
        "m5a.2xlarge",
        "m5.2xlarge",
        "r5a.2xlarge",
        "r5.2xlarge"
      ]
      capacity_type = "SPOT"

      min_size     = 1
      max_size     = var.min_worker_instances
      desired_size = 1

      key_name               = aws_key_pair.worker_node_key_pair.key_name
      subnet_ids             = local.worker_private_subnets
      vpc_security_group_ids = [aws_security_group.worker_group_sg.id]

      iam_role_use_name_prefix = false
      iam_role_name            = "cluster-node-role-${var.env_name}"
      iam_role_additional_policies = {
        additional = aws_iam_policy.k8s_worker_policy.arn
      }

      metadata_options = {
        http_put_response_hop_limit = 2 // Enable IMDSv2 within pods
      }

      block_device_mappings = {
        xvda = {
          device_name = "/dev/xvda"
          ebs = {
            delete_on_termination = true
            encrypted             = false
            volume_size           = 50
            volume_type           = "gp3"
          }
        }
      }

      labels = {
        "karpenter.sh/controller" = "true"
      }
    }
  }
}

module "karpenter" {
  source  = "terraform-aws-modules/eks/aws//modules/karpenter"
  version = "20.34.0"

  cluster_name = module.eks_cluster.cluster_name

  create_node_iam_role            = false
  node_iam_role_arn               = module.eks_cluster.eks_managed_node_groups["static_nodes"].iam_role_arn
  create_pod_identity_association = true
  create_access_entry             = false

  tags = {
    Environment = var.env_name
    Terraform   = "true"
  }
}

resource "aws_eks_addon" "kube-proxy-addon-new" {
  cluster_name                = module.eks_cluster.cluster_name
  addon_name                  = "kube-proxy"
  resolve_conflicts_on_update = "OVERWRITE"
  addon_version               = "v1.33.0-eksbuild.2"
}

resource "aws_eks_addon" "coredns-addon-new" {
  cluster_name                = module.eks_cluster.cluster_name
  addon_name                  = "coredns"
  resolve_conflicts_on_update = "OVERWRITE"
  addon_version               = "v1.12.2-eksbuild.4"
}

resource "aws_eks_addon" "vpc-cni-addon-new" {
  cluster_name                = module.eks_cluster.cluster_name
  addon_name                  = "vpc-cni"
  addon_version               = "v1.19.6-eksbuild.1"
  resolve_conflicts_on_update = "OVERWRITE"
}

resource "aws_eks_addon" "ebs-csi-driver-addon-new" {
  cluster_name                = module.eks_cluster.cluster_name
  addon_name                  = "aws-ebs-csi-driver"
  addon_version               = "v1.45.0-eksbuild.2"
  resolve_conflicts_on_update = "OVERWRITE"
}

resource "aws_eks_addon" "eks-pod-identity-agent" {
  cluster_name                = module.eks_cluster.cluster_name
  addon_name                  = "eks-pod-identity-agent"
  addon_version               = "v1.3.8-eksbuild.2"
  resolve_conflicts_on_update = "OVERWRITE"
}

resource "aws_security_group" "worker_group_sg" {
  vpc_id = module.vpc.vpc_id
  tags = {
    "karpenter.sh/discovery" = "${local.cluster_name}-new"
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
