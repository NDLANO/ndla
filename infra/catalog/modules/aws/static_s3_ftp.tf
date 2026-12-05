module "static-host-with-ftp" {
  source             = "./static-public-s3"
  env_name           = var.env_name
  zone_id            = data.aws_route53_zone.env-ndla-no.zone_id
  create_dns_records = local.create_dns_records

  providers = {
    aws.virginia = aws.virginia
  }
}
