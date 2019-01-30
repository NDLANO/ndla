module "listing-api-postgres" {
  source = "./database"

  name = "listing-api"
  env_name = "${var.env_name}"

  subnet_ids = ["${module.vpc.private_subnets}"]
  security_group_id = "${module.eks.worker_security_group_id}"

  instance_class = "${lookup(var.db_components, "listing_api_instance_type", "db.t2.micro")}"
}

module "listing-api-elasticsearch" {
  source = "./elasticsearch"

  env_name = "${var.env_name}"
  component_name = "listing-api"
  subnet_id = ["${module.vpc.private_subnets[0]}"]
  security_group_ids = ["${module.eks.worker_security_group_id}"]
  aws_region = "${local.aws_region}"
}