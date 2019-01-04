module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "1.49.0"

  name = "${var.env_name}-vpc"
  cidr = "10.0.0.0/16"

  azs             = "${var.vpc_availabilitie_zones}"
  private_subnets = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
  public_subnets  = ["10.0.101.0/24", "10.0.102.0/24", "10.0.103.0/24"]

  assign_generated_ipv6_cidr_block = true

  enable_nat_gateway = true
  enable_vpn_gateway = false

  tags = {
    Terraform = "true"
    Environment = "${var.env_name}"
  }
}

module "eks" {
  source       = "terraform-aws-modules/eks/aws"
  version      = "2.0"

  cluster_name = "${var.env_name}-eks-cluster"
  subnets      = "${module.vpc.private_subnets}"
  tags         = {Environment = "${var.env_name}"}
  vpc_id       = "${module.vpc.vpc_id}"

  map_users    = "${var.map_users}"
  map_users_count = "${length(var.map_users)}"

  map_accounts = "${var.map_accounts}"
  map_accounts_count = "${length(var.map_accounts)}"
}
