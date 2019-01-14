module "frontpage-api-postgres" {
  source = "./database"

  name = "frontpage-api"
  env_name = "${var.env_name}"

  subnet_ids = ["${module.vpc.private_subnets}"]
  security_group_id = "${module.eks.worker_security_group_id}"

  instance_class = "${lookup(var.db_components, "frontpage_api_instance_type", "db.t2.micro")}"
}
