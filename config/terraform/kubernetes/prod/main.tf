locals {
  env_name = "prod"
  aws_region = "eu-west-1"

  domain_name = "api.ndla.no"

  instance_type = "c5.xlarge"
  max_worker_instances = 40
}

module "prod" {
  source = "../environment"
  env_name = "${local.env_name}"
  aws_region = "${local.aws_region}"

  db_components = {
    article_api_instance_type = "db.t3.micro"
  }

  domain_name = "${local.domain_name}"
  # ingress_domain_name = "${local.ingress_domain_name}"

  instance_type = "${local.instance_type}"
  max_worker_instances = "${local.max_worker_instances}"

}
