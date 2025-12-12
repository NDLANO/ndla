module "legacy_records" {
  source      = "./legacy_dns_records"
  env_name    = local.env_name
  tld_zone_id = aws_route53_zone.ndla-no.zone_id
}

data "terraform_remote_state" "auth0" {
  backend = "s3"

  config = {
    bucket = "terraform-state-files.ndla"
    key    = "kubernetes/${local.env_name}-auth0.tfstate"
    region = "eu-central-1"
  }
}

resource "aws_route53_zone" "ndla-no" {
  name    = "ndla.no"
  comment = "ndla.no"
  tags = {
    Customer = "NDLA"
    Name     = "ndla.no"
  }
}

locals {
  frontend_route53_alias = module.prod.frontend_cloudfront != null ? {
    name                   = module.prod.frontend_cloudfront.domain_name
    zone_id                = module.prod.frontend_cloudfront.hosted_zone_id
    evaluate_target_health = false
    } : {
    name                   = local.ingress_domain_name
    zone_id                = module.prod.elb_route53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

# Pretty urls
resource "aws_route53_record" "ndla-no-A" {
  zone_id = aws_route53_zone.ndla-no.zone_id
  name    = "ndla.no"
  type    = "A"

  alias {
    name                   = local.frontend_route53_alias.name
    zone_id                = local.frontend_route53_alias.zone_id
    evaluate_target_health = local.frontend_route53_alias.evaluate_target_health
  }
}

resource "aws_route53_record" "api-ndla-no-A" {
  zone_id = aws_route53_zone.ndla-no.zone_id
  name    = "api.ndla.no"
  type    = "A"

  alias {
    name                   = local.ingress_domain_name
    zone_id                = module.prod.elb_route53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "ed-ndla-no-A" {
  zone_id = aws_route53_zone.ndla-no.zone_id
  name    = "ed.ndla.no"
  type    = "A"

  alias {
    name                   = local.ingress_domain_name
    zone_id                = module.prod.elb_route53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "stier-ndla-no-A" {
  zone_id = aws_route53_zone.ndla-no.zone_id
  name    = "stier.ndla.no"
  type    = "A"

  alias {
    name                   = local.frontend_route53_alias.name
    zone_id                = local.frontend_route53_alias.zone_id
    evaluate_target_health = local.frontend_route53_alias.evaluate_target_health
  }
}

resource "aws_route53_record" "tall-ndla-no-A" {
  zone_id = aws_route53_zone.ndla-no.zone_id
  name    = "tall.ndla.no"
  type    = "A"

  alias {
    name                   = local.ingress_domain_name
    zone_id                = module.prod.elb_route53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

// Temp 410 to blogg
resource "aws_route53_record" "blogg-ndla-no-A" {
  zone_id = aws_route53_zone.ndla-no.zone_id
  name    = "blogg.ndla.no"
  type    = "A"

  alias {
    name                   = local.ingress_domain_name
    zone_id                = module.prod.elb_route53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

// S3 buckets with redirects
resource "aws_s3_bucket" "intranett-ndla-no" {
  bucket = "i.ndla.no"
}

resource "aws_s3_bucket_acl" "intranett-ndla-no" {
  bucket = aws_s3_bucket.intranett-ndla-no.id
  acl    = "public-read"
}

resource "aws_s3_bucket_website_configuration" "intranett-ndla-no" {
  bucket = aws_s3_bucket.intranett-ndla-no.id
  index_document {
    suffix = "index.html"
  }
  routing_rules = <<EOF
[
    {
        "Redirect": {
            "Protocol": "https",
            "HostName": "sites.google.com",
            "ReplaceKeyWith": "ndla.no/intranett/"
        }
    }
]
EOF
}

module "cloudfront-distribution-intranett" {
  source = "../../../kubernetes/environment/cloudfront_distribution"

  providers = {
    aws.virginia = aws.virginia
  }

  domain_name            = "i.ndla.no"
  domain_endpoint        = aws_s3_bucket_website_configuration.intranett-ndla-no.website_endpoint
  zone_id                = aws_route53_zone.ndla-no.zone_id
  env_name               = "prod"
  origin_path            = ""
  forward_query_string   = false
  origin_protocol_policy = "http-only"
}

resource "aws_route53_record" "i-ndla-no-A" {
  zone_id = aws_route53_zone.ndla-no.zone_id
  name    = "i.ndla.no."
  type    = "A"
  alias {
    evaluate_target_health = false
    name                   = module.cloudfront-distribution-intranett.cloudfront_domain_name
    zone_id                = module.cloudfront-distribution-intranett.cloudfront_hosted_zone_id
  }
}

resource "aws_s3_bucket" "om-ndla-no" {
  bucket = "om.ndla.no"
}

resource "aws_s3_bucket_acl" "om-ndla-no" {
  bucket = aws_s3_bucket.om-ndla-no.id
  acl    = "public-read"
}

resource "aws_s3_bucket_website_configuration" "om-ndla-no" {
  bucket = aws_s3_bucket.om-ndla-no.id
  index_document {
    suffix = "index.html"
  }
  routing_rules = <<EOF
[
    {
        "Redirect": {
            "Protocol": "https",
            "HostName": "ndla.no",
            "ReplaceKeyWith": "om/om-ndla"
        }
    }
]
EOF
}

module "cloudfront-distribution-om" {
  source = "../../../kubernetes/environment/cloudfront_distribution"

  providers = {
    aws.virginia = aws.virginia
  }

  domain_name            = "om.ndla.no"
  domain_endpoint        = aws_s3_bucket_website_configuration.om-ndla-no.website_endpoint
  zone_id                = aws_route53_zone.ndla-no.zone_id
  env_name               = "prod"
  origin_path            = ""
  forward_query_string   = false
  origin_protocol_policy = "http-only"
}

resource "aws_route53_record" "om-ndla-no-A" {
  zone_id = aws_route53_zone.ndla-no.zone_id
  name    = "om.ndla.no."
  type    = "A"
  alias {
    evaluate_target_health = false
    name                   = module.cloudfront-distribution-om.cloudfront_domain_name
    zone_id                = module.cloudfront-distribution-om.cloudfront_hosted_zone_id
  }
}

resource "aws_s3_bucket" "brukskvalitet-ndla-no" {
  bucket = "brukskvalitet.ndla.no"
}

resource "aws_s3_bucket_acl" "brukskvalitet-ndla-no" {
  bucket = aws_s3_bucket.brukskvalitet-ndla-no.id
  acl    = "public-read"
}

resource "aws_s3_bucket_website_configuration" "brukskvalitet-ndla-no" {
  bucket = aws_s3_bucket.brukskvalitet-ndla-no.id
  index_document {
    suffix = "index.html"
  }
  routing_rules = <<EOF
[
    {
        "Redirect": {
            "Protocol": "https",
            "HostName": "kvalitet.ndla.no",
            "HttpRedirectCode": "308"
        }
    }
]
EOF
}

module "cloudfront-distribution-brukskvalitet" {
  source = "../../../kubernetes/environment/cloudfront_distribution"

  providers = {
    aws.virginia = aws.virginia
  }

  domain_name            = "brukskvalitet.ndla.no"
  domain_endpoint        = aws_s3_bucket_website_configuration.brukskvalitet-ndla-no.website_endpoint
  zone_id                = aws_route53_zone.ndla-no.zone_id
  env_name               = "prod"
  origin_path            = ""
  forward_query_string   = false
  origin_protocol_policy = "http-only"
}

resource "aws_route53_record" "brukskvalitet-ndla-no-A" {
  zone_id = aws_route53_zone.ndla-no.zone_id
  name    = "brukskvalitet.ndla.no."
  type    = "A"
  alias {
    evaluate_target_health = false
    name                   = module.cloudfront-distribution-brukskvalitet.cloudfront_domain_name
    zone_id                = module.cloudfront-distribution-brukskvalitet.cloudfront_hosted_zone_id
  }
}

resource "aws_route53_record" "grafana-ndla-no-A" {
  zone_id = aws_route53_zone.ndla-no.zone_id
  name    = "grafana.ndla.no"
  type    = "A"

  alias {
    name                   = local.ingress_domain_name
    zone_id                = module.prod.elb_route53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "auth0_login_domain" {
  zone_id = aws_route53_zone.ndla-no.zone_id
  name    = "login"
  type    = "CNAME"
  ttl     = "300"
  records = [data.terraform_remote_state.auth0.outputs.auth0_custom_domain_record]
}

resource "aws_s3_bucket" "brukskvalitetsplattform-ndla-no" {
  bucket = "brukskvalitetsplattform.ndla.no"
}

resource "aws_s3_bucket_acl" "brukskvalitetsplattform-ndla-no" {
  bucket = aws_s3_bucket.brukskvalitetsplattform-ndla-no.id
  acl    = "public-read"
}

resource "aws_s3_bucket_website_configuration" "brukskvalitetsplattform-ndla-no" {
  bucket = aws_s3_bucket.brukskvalitetsplattform-ndla-no.id
  index_document {
    suffix = "index.html"
  }
  routing_rules = <<EOF
[
    {
        "Redirect": {
            "Protocol": "https",
            "HostName": "kvalitet.ndla.no",
            "HttpRedirectCode": "308"
        }
    }
]
EOF
}

module "cloudfront-distribution-brukskvalitetsplattform" {
  source = "../../../kubernetes/environment/cloudfront_distribution"

  providers = {
    aws.virginia = aws.virginia
  }

  domain_name            = "brukskvalitetsplattform.ndla.no"
  domain_endpoint        = aws_s3_bucket_website_configuration.brukskvalitetsplattform-ndla-no.website_endpoint
  zone_id                = aws_route53_zone.ndla-no.zone_id
  env_name               = "prod"
  origin_path            = ""
  forward_query_string   = false
  origin_protocol_policy = "http-only"
}

resource "aws_route53_record" "brukskvalitetsplattform-ndla-no-A" {
  zone_id = aws_route53_zone.ndla-no.zone_id
  name    = "brukskvalitetsplattform.ndla.no."
  type    = "A"
  alias {
    evaluate_target_health = false
    name                   = module.cloudfront-distribution-brukskvalitetsplattform.cloudfront_domain_name
    zone_id                = module.cloudfront-distribution-brukskvalitetsplattform.cloudfront_hosted_zone_id
  }
}

resource "aws_s3_bucket" "ai-ndla-no" {
  bucket = "ai.ndla.no"
}

resource "aws_s3_bucket_website_configuration" "ai-ndla-no" {
  bucket = aws_s3_bucket.ai-ndla-no.id
  index_document {
    suffix = "index.html"
  }
  routing_rules = <<EOF
[
    {
        "Redirect": {
            "Protocol": "https",
            "HostName": "ndla-ki.no",
            "ReplaceKeyWith": ""
        }
    }
]
EOF
}

module "cloudfront-distribution-ai" {
  source = "../../../kubernetes/environment/cloudfront_distribution"

  providers = {
    aws.virginia = aws.virginia
  }

  domain_name            = "ai.ndla.no"
  domain_endpoint        = aws_s3_bucket_website_configuration.ai-ndla-no.website_endpoint
  zone_id                = aws_route53_zone.ndla-no.zone_id
  env_name               = "prod"
  origin_path            = ""
  forward_query_string   = false
  origin_protocol_policy = "http-only"
}

resource "aws_route53_record" "ai-ndla-no-A" {
  zone_id = aws_route53_zone.ndla-no.zone_id
  name    = "ai.ndla.no."
  type    = "A"
  alias {
    evaluate_target_health = false
    name                   = module.cloudfront-distribution-ai.cloudfront_domain_name
    zone_id                = module.cloudfront-distribution-ai.cloudfront_hosted_zone_id
  }
}
