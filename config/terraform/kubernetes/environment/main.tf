provider "aws" {
  version = "2.70.0"
  region  = "eu-west-1"
}

data "aws_eks_cluster" "cluster" {
  name = module.eks.cluster_id
}

data "aws_eks_cluster_auth" "cluster" {
  name = module.eks.cluster_id
}

provider "helm" {
  version = "1.3.0"
  kubernetes {
    config_context         = var.env_name
    config_path            = "kubeconfig_${var.env_name}-eks-cluster"
    host                   = data.aws_eks_cluster.cluster.endpoint
    cluster_ca_certificate = base64decode(data.aws_eks_cluster.cluster.certificate_authority.0.data)
    token                  = data.aws_eks_cluster_auth.cluster.token
    load_config_file       = false
  }
}


provider "kubernetes" {
  version                = "2.0.2"
  config_path            = "kubeconfig_${var.env_name}-eks-cluster"
  config_context         = var.env_name
  host                   = data.aws_eks_cluster.cluster.endpoint
  cluster_ca_certificate = base64decode(data.aws_eks_cluster.cluster.certificate_authority.0.data)
  token                  = data.aws_eks_cluster_auth.cluster.token
}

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
      userarn  = "arn:aws:iam::784120951859:user/torgeha"
      username = "torgeha"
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
      userarn  = "arn:aws:iam::784120951859:user/brd"
      username = "brd"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/hakon"
      username = "hakon"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/eleand"
      username = "eleand"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/ingeborgsteel"
      username = "ingeborgsteel"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/mapoken"
      username = "mapoken"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/aod"
      username = "aod"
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
      userarn  = "arn:aws:iam::784120951859:user/marhaa"
      username = "marhaa"
      groups   = ["system:masters"]
    },
    {
      userarn  = "arn:aws:iam::784120951859:user/signum"
      username = "signum"
      groups   = ["system:masters"]
    }
  ]

  # Additional AWS account numbers to add to the aws-auth configmap.
  map_accounts = [
    "784120951859",
  ]
}

// https://github.com/terraform-providers/terraform-provider-aws/issues/5218
resource "aws_iam_service_linked_role" "es" {
  aws_service_name = "es.amazonaws.com"
}

module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "2.51.0"

  name = local.vpc_name
  cidr = "10.1.0.0/16"

  azs = var.vpc_availabilitie_zones
  private_subnets = [
    "10.1.1.0/24",
    "10.1.2.0/24",
    "10.1.3.0/24",
  ]
  public_subnets = [
    "10.1.101.0/24",
    "10.1.102.0/24",
    "10.1.103.0/24",
  ]

  enable_nat_gateway = true
  enable_vpn_gateway = false

  enable_dns_hostnames = true

  tags = {
    Terraform   = "true"
    Environment = var.env_name
    // See this for an explaination of why we need this tag
    // https://docs.aws.amazon.com/eks/latest/userguide/network_reqs.html
    "kubernetes.io/cluster/${local.cluster_name}" = "shared"
  }

  private_subnet_tags = {
    "kubernetes.io/role/internal-elb" = 1
  }
}

module "eks" {
  source  = "terraform-aws-modules/eks/aws"
  version = "12.2.0"

  cluster_version = "1.17"

  cluster_name    = local.cluster_name
  kubeconfig_name = var.env_name
  subnets         = concat(module.vpc.private_subnets, module.vpc.public_subnets)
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
      key_name              = aws_key_pair.worker_node_key_pair.key_name
      subnets               = module.vpc.private_subnets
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
      key_name                = aws_key_pair.worker_node_key_pair.key_name
      max_spot_price          = var.spot_price
      subnets                 = module.vpc.private_subnets
      kubelet_extra_args = join(" ", [
        "--node-labels=node.kubernetes.io/lifecycle=spot,node.kubernetes.io/spot-worker=true,custom/worker-ready=true",
        var.additional_kubelet_extra_args
      ])
    }
  ]
}



