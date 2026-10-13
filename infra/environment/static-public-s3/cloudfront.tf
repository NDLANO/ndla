terraform {
  required_providers {
    aws = {
      source                = "hashicorp/aws"
      configuration_aliases = [aws.virginia]
    }
  }
}

module "cloudfront" {
  source = "../cloudfront_distribution"

  providers = {
    aws.virginia = aws.virginia
  }

  env_name           = var.env_name
  domain_name        = local.domain_name
  origin_domain_name = aws_s3_bucket_website_configuration.static-bucket-website-configuration.website_endpoint
  zone_id            = var.zone_id
  origin_type        = "s3_website"
  allowed_methods    = ["GET", "HEAD", "OPTIONS"]
  price_class        = "PriceClass_All"

  cache_key_headers = ["Origin", "Access-Control-Request-Headers", "Access-Control-Request-Method"]
}
