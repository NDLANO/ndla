module "article-db" {
  source = "./database"

  name = "article-api"
  env_name = "${var.env_name}"

  subnet_ids = ["${module.vpc.private_subnets}"]
  security_group_id = "${module.vpc.default_security_group_id}"

  instance_class = "${lookup(var.db_components, "article_api_instance_type", "db.t2.micro")}"
}