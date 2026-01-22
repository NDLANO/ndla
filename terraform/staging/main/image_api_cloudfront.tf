module "cloudfront-distribution-images" {
  source = "../../environment/cloudfront_distribution"

  providers = {
    aws.virginia = aws.virginia
  }

  domain_name            = "images.${local.env_name}.ndla.no"
  domain_endpoint        = "api.${local.env_name}.ndla.no"
  zone_id                = module.staging.route53_env_zone_id
  env_name               = local.env_name
  origin_path            = "/image-api/raw"
  forward_query_string   = true
  origin_protocol_policy = "https-only"
}

resource "aws_route53_record" "images-ndla-no-A" {
  zone_id = module.staging.route53_env_zone_id
  name    = "images.${local.env_name}.ndla.no."
  type    = "A"
  alias {
    evaluate_target_health = false
    name                   = module.cloudfront-distribution-images.cloudfront_domain_name
    zone_id                = module.cloudfront-distribution-images.cloudfront_hosted_zone_id
  }
}
