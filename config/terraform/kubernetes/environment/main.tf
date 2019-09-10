provider "aws" {
  region = "eu-west-1"
}

provider "helm" {
  kubernetes {
    config_path = "${path.root}/kubeconfig_${var.env_name}-eks-cluster"
  }
}

locals {
  aws_region          = var.aws_region
  cluster_name        = "${var.env_name}-eks-cluster"
  kubeconfig_filename = "kubeconfig-${var.env_name}"

  vpc_name            = "${var.env_name}-vpc"
  default_domain_name = "${var.env_name}.api.ndla.no"
  domain_name         = replace(var.domain_name, "_", "-")

  create_dns_records           = var.ingress_domain_name != ""
  create_dashboard_dns_records = var.dashboard_ingress_domain_name != ""

  user_data_path = "../../scripts/cloudinit_instance.sh"

  // https://docs.aws.amazon.com/general/latest/gr/rande.html
  elb_route_53_zone_ids = {
    "eu-west-1" = "Z32O12XQLNTSW2"
  }

  # Additional IAM users to add to the k8s aws-auth configmap.
  map_users = [
    {
      user_arn = "arn:aws:iam::784120951859:user/jonnat"
      username = "jonnat"
      group    = "system:masters"
    },
    {
      user_arn = "arn:aws:iam::784120951859:user/christian.peter"
      username = "christian.peter"
      group    = "system:masters"
    },
    {
      user_arn = "arn:aws:iam::784120951859:user/gv"
      username = "gv"
      group    = "system:masters"
    },
    {
      user_arn = "arn:aws:iam::784120951859:user/tale"
      username = "tale"
      group    = "system:masters"
    },
    {
      user_arn = "arn:aws:iam::784120951859:user/torgeha"
      username = "torgeha"
      group    = "system:masters"
    },
    {
      user_arn = "arn:aws:iam::784120951859:user/sebjar"
      username = "sebjar"
      group    = "system:masters"
    },
    {
      user_arn = "arn:aws:iam::784120951859:user/ali"
      username = "ali"
      group    = "system:masters"
    },
    {
      user_arn = "arn:aws:iam::784120951859:user/bartek"
      username = "bartek"
      group    = "system:masters"
    },
    {
      user_arn = "arn:aws:iam::784120951859:user/katrinewi"
      username = "katrinewi"
      group    = "system:masters"
    },
    {
      user_arn = "arn:aws:iam::784120951859:user/travisci-release"
      username = "travisci-release"
      group    = "system:masters"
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
  version = "2.7.0"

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

  assign_generated_ipv6_cidr_block = true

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

// This attempts to reschedule pods from on-demand instances to spot instances if possible
resource "helm_release" "spot-rescheduler" {
  name = "spot-rescheduler"
  repository = data.helm_repository.stable.metadata.0.name
  chart = "k8s-spot-rescheduler"
  namespace = "kube-system"
  version = "0.4.2"
}

// Gracefully drain nodes when workers recieve spot termination warnings
resource "helm_release" "spot-termination-handler" {
  name = "spot-termination-handler"
  repository = data.helm_repository.stable.metadata.0.name
  chart = "k8s-spot-termination-handler"
  namespace = "kube-system"
  version = "1.4.3"
}

// Scale cluster nodes automatically
resource "helm_release" "cluster-autoscaler" {
  name = "cluster-autoscaler"
  repository = data.helm_repository.stable.metadata.0.name
  chart = "cluster-autoscaler"
  namespace = "kube-system"
  version = "0.11.2"

  values = [
    file("${path.module}/cluster-autoscaler-values.yaml")
  ]

  set {
    name = "autoDiscovery.clusterName"
    value = local.cluster_name
  }
}

module "eks" {
  source  = "terraform-aws-modules/eks/aws"
  version = "5.0.0"

  cluster_version = "1.11"

  cluster_name    = local.cluster_name
  kubeconfig_name = var.env_name
  subnets         = concat(module.vpc.private_subnets, module.vpc.public_subnets)
  tags = {
    Environment = var.env_name
  }
  vpc_id = module.vpc.vpc_id

  map_users    = local.map_users
  map_accounts = local.map_accounts

  worker_groups = [
    {
      // On demand group in case spot group is too expensive
      instance_type         = var.instance_type
      asg_desired_capacity  = var.min_worker_instances
      asg_max_size          = var.max_worker_instances
      asg_min_size          = 0
      autoscaling_enabled   = true
      protect_from_scale_in = true
      key_name              = aws_key_pair.worker_node_key_pair.key_name
      kubelet_extra_args    = "--node-labels=\"node-role.kubernetes.io/worker=true\" ${var.additional_kubelet_extra_args}"
    },
    {
      // Spot group, this should hopefully be the one that is used
      instance_type         = var.instance_type
      asg_desired_capacity  = var.min_worker_instances
      asg_max_size          = var.max_worker_instances
      asg_min_size          = var.min_worker_instances
      autoscaling_enabled   = true
      protect_from_scale_in = true
      key_name              = aws_key_pair.worker_node_key_pair.key_name
      spot_price            = var.spot_price
      kubelet_extra_args    = "--node-labels=\"kubernetes.io/lifecycle=spot,node-role.kubernetes.io/spot-worker=true\" ${var.additional_kubelet_extra_args}"
    }
  ]
}



