locals {
  env_name = "prod"
  aws_region = "eu-west-1"
}

module "prod" {
  source = "../environment"
  env_name = "${local.env_name}"
  map_users = [
    {
      user_arn = "arn:aws:iam::784120951859:user/hennar"
      username = "hennar",
      group = "system:masters"
    },
    {
      user_arn = "arn:aws:iam::784120951859:user/jonnat"
      username = "jonnat",
      group = "system:masters"
    }
  ]

  map_accounts = [
    "784120951859"
  ]

  db_components = {
    article_api_instance_type = "db.t2.micro"
  }
  aws_region = "${local.aws_region}"
  domain_name = "api.ndla.no"

  generate_certificate = false
  certificate_arn = "${module.legacy_records.ndla-no_certificate_arn}"
}
