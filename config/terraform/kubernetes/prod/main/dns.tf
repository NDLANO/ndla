module "legacy_records" {
  source      = "./legacy_dns_records"
  env_name    = local.env_name
  tld_zone_id = aws_route53_zone.ndla-no.zone_id
}

resource "aws_route53_zone" "ndla-no" {
  name    = "ndla.no"
  comment = "ndla.no"
  tags = {
    Customer    = "NDLA"
    Environment = local.env_name
    Name        = "ndla.no"
  }
}

# Add NS to base zone
resource "aws_route53_record" "api-ndla-no-NS" {
  zone_id = aws_route53_zone.ndla-no.zone_id
  name    = module.prod.route53_zone_name
  type    = "NS"
  ttl     = "60"
  records = module.prod.route53_name_servers
}

resource "aws_route53_record" "ndla-no-A" {
  zone_id = aws_route53_zone.ndla-no.zone_id
  name    = "ndla.no"
  type    = "A"

  alias {
    name                   = local.ingress_domain_name
    zone_id                = module.prod.elb_route53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "liste-ndla-no-A" {
  zone_id = aws_route53_zone.ndla-no.zone_id
  name    = "liste.ndla.no"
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
    name                   = local.ingress_domain_name
    zone_id                = module.prod.elb_route53_zone_ids[local.aws_region]
    evaluate_target_health = true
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

resource "aws_route53_zone" "ff-ndla-no-zone" {
  name              = "ff.ndla.no"
  delegation_set_id = module.prod.route53_delegation_set_id
  comment           = "ff.ndla.no (for redirects)"
  tags = {
    Customer    = "NDLA"
    Environment = local.env_name
    Name        = "ff.ndla.no"
  }
}

resource "aws_route53_record" "ff-ndla-no-NS-records" {
  name    = "ff.ndla.no"
  type    = "NS"
  zone_id = aws_route53_zone.ndla-no.zone_id
  ttl     = 300

  records = [
    aws_route53_zone.ff-ndla-no-zone.name_servers[0],
    aws_route53_zone.ff-ndla-no-zone.name_servers[1],
    aws_route53_zone.ff-ndla-no-zone.name_servers[2],
    aws_route53_zone.ff-ndla-no-zone.name_servers[3],
  ]
}

# Domains for ff-environment redirect
resource "aws_route53_record" "ff-ndla-no-A" {
  zone_id = aws_route53_zone.ff-ndla-no-zone.zone_id
  name    = "ff.ndla.no"
  type    = "A"

  alias {
    name                   = local.ingress_domain_name
    zone_id                = module.prod.elb_route53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "stier-ff-ndla-no-A" {
  zone_id = aws_route53_zone.ff-ndla-no-zone.zone_id
  name    = "stier.ff.ndla.no"
  type    = "A"

  alias {
    name                   = local.ingress_domain_name
    zone_id                = module.prod.elb_route53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "liste-ff-ndla-no-A" {
  zone_id = aws_route53_zone.ff-ndla-no-zone.zone_id
  name    = "liste.ff.ndla.no"
  type    = "A"

  alias {
    name                   = local.ingress_domain_name
    zone_id                = module.prod.elb_route53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "ed-ff-ndla-no-A" {
  zone_id = aws_route53_zone.ff-ndla-no-zone.zone_id
  name    = "ed.ff.ndla.no"
  type    = "A"

  alias {
    name                   = local.ingress_domain_name
    zone_id                = module.prod.elb_route53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "ed-ff-api-ndla-no-A" {
  zone_id = module.prod.route53_zone_id
  name    = "ed.ff.api.ndla.no"
  type    = "A"

  alias {
    name                   = local.ingress_domain_name
    zone_id                = module.prod.elb_route53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

// S3 buckets for old urls
resource "aws_s3_bucket" "fyr-ndla-no" {
  bucket = "fyr.ndla.no"
}

resource "aws_s3_bucket_acl" "fyr-ndla-no" {
  bucket = aws_s3_bucket.fyr-ndla-no.id
  acl    = "public-read"
}

resource "aws_s3_bucket_website_configuration" "fyr-ndla-no" {
  bucket = aws_s3_bucket.fyr-ndla-no.id
  index_document {
    suffix = "index.html"
  }
  routing_rules = <<EOF
[
    {
        "Redirect": {
            "Protocol": "https",
            "HostName": "om.ndla.no",
            "ReplaceKeyWith": "deling-og-fyr"
        }
    }
]
EOF
}

module "cloudfront-distribution-fyr" {
  source = "../../../kubernetes/environment/cloudfront_distribution"

  providers = {
    aws.virginia = aws.virginia
  }

  domain_name     = "fyr.ndla.no"
  domain_endpoint = aws_s3_bucket_website_configuration.fyr-ndla-no.website_endpoint
  zone_id         = aws_route53_zone.ndla-no.zone_id
  env_name        = "prod"
}


resource "aws_s3_bucket" "deling-ndla-no" {
  bucket = "deling.ndla.no"
}

resource "aws_s3_bucket_acl" "deling-ndla-no" {
  bucket = aws_s3_bucket.deling-ndla-no.id
  acl    = "public-read"
}

resource "aws_s3_bucket_website_configuration" "deling-ndla-no" {
  bucket = aws_s3_bucket.deling-ndla-no.id
  index_document {
    suffix = "index.html"
  }
  routing_rules = <<EOF
[
    {
        "Redirect": {
            "Protocol": "https",
            "HostName": "om.ndla.no",
            "ReplaceKeyWith": "deling-og-fyr"
        }
    }
]
EOF
}

module "cloudfront-distribution-deling" {
  source = "../../../kubernetes/environment/cloudfront_distribution"

  providers = {
    aws.virginia = aws.virginia
  }

  domain_name     = "deling.ndla.no"
  domain_endpoint = aws_s3_bucket_website_configuration.deling-ndla-no.website_endpoint
  zone_id         = aws_route53_zone.ndla-no.zone_id
  env_name        = "prod"
}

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

  domain_name     = "i.ndla.no"
  domain_endpoint = aws_s3_bucket_website_configuration.intranett-ndla-no.website_endpoint
  zone_id         = aws_route53_zone.ndla-no.zone_id
  env_name        = "prod"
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
            "ReplaceKeyWith": "about/om-ndla"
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

  domain_name     = "om.ndla.no"
  domain_endpoint = aws_s3_bucket_website_configuration.om-ndla-no.website_endpoint
  zone_id         = aws_route53_zone.ndla-no.zone_id
  env_name        = "prod"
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

  domain_name     = "brukskvalitet.ndla.no"
  domain_endpoint = aws_s3_bucket_website_configuration.brukskvalitet-ndla-no.website_endpoint
  zone_id         = aws_route53_zone.ndla-no.zone_id
  env_name        = "prod"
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

  domain_name     = "brukskvalitetsplattform.ndla.no"
  domain_endpoint = aws_s3_bucket_website_configuration.brukskvalitetsplattform-ndla-no.website_endpoint
  zone_id         = aws_route53_zone.ndla-no.zone_id
  env_name        = "prod"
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
