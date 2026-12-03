module "prod_dns" {
  source = "./prod_dns"
  count  = var.env_name == "prod" ? 1 : 0

  providers = {
    aws.virginia = aws.virginia
  }

  env_name            = var.env_name
  zone_id             = aws_route53_zone.env-ndla-no[0].zone_id
  ingress_domain_name = local.ingress_domain_name
  ingress_zone_id     = local.elb_route_53_zone_ids[local.aws_region]
}
