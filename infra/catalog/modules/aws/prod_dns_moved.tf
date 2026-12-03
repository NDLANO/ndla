moved {
  from = module.legacy_records
  to   = module.prod_dns[0].module.legacy_records
}

moved {
  from = aws_route53_record.blogg-ndla-no-A
  to   = module.prod_dns[0].aws_route53_record.blogg-ndla-no-A
}

moved {
  from = aws_s3_bucket.intranett-ndla-no
  to   = module.prod_dns[0].aws_s3_bucket.intranett-ndla-no
}

moved {
  from = aws_s3_bucket_acl.intranett-ndla-no
  to   = module.prod_dns[0].aws_s3_bucket_acl.intranett-ndla-no
}

moved {
  from = aws_s3_bucket_website_configuration.intranett-ndla-no
  to   = module.prod_dns[0].aws_s3_bucket_website_configuration.intranett-ndla-no
}

moved {
  from = module.cloudfront-distribution-intranett
  to   = module.prod_dns[0].module.cloudfront-distribution-intranett
}

moved {
  from = aws_route53_record.i-ndla-no-A
  to   = module.prod_dns[0].aws_route53_record.i-ndla-no-A
}

moved {
  from = aws_s3_bucket.om-ndla-no
  to   = module.prod_dns[0].aws_s3_bucket.om-ndla-no
}

moved {
  from = aws_s3_bucket_acl.om-ndla-no
  to   = module.prod_dns[0].aws_s3_bucket_acl.om-ndla-no
}

moved {
  from = aws_s3_bucket_website_configuration.om-ndla-no
  to   = module.prod_dns[0].aws_s3_bucket_website_configuration.om-ndla-no
}

moved {
  from = module.cloudfront-distribution-om
  to   = module.prod_dns[0].module.cloudfront-distribution-om
}

moved {
  from = aws_route53_record.om-ndla-no-A
  to   = module.prod_dns[0].aws_route53_record.om-ndla-no-A
}

moved {
  from = aws_s3_bucket.brukskvalitet-ndla-no
  to   = module.prod_dns[0].aws_s3_bucket.brukskvalitet-ndla-no
}

moved {
  from = aws_s3_bucket_acl.brukskvalitet-ndla-no
  to   = module.prod_dns[0].aws_s3_bucket_acl.brukskvalitet-ndla-no
}

moved {
  from = aws_s3_bucket_website_configuration.brukskvalitet-ndla-no
  to   = module.prod_dns[0].aws_s3_bucket_website_configuration.brukskvalitet-ndla-no
}

moved {
  from = module.cloudfront-distribution-brukskvalitet
  to   = module.prod_dns[0].module.cloudfront-distribution-brukskvalitet
}

moved {
  from = aws_route53_record.brukskvalitet-ndla-no-A
  to   = module.prod_dns[0].aws_route53_record.brukskvalitet-ndla-no-A
}

moved {
  from = aws_s3_bucket.brukskvalitetsplattform-ndla-no
  to   = module.prod_dns[0].aws_s3_bucket.brukskvalitetsplattform-ndla-no
}

moved {
  from = aws_s3_bucket_acl.brukskvalitetsplattform-ndla-no
  to   = module.prod_dns[0].aws_s3_bucket_acl.brukskvalitetsplattform-ndla-no
}

moved {
  from = aws_s3_bucket_website_configuration.brukskvalitetsplattform-ndla-no
  to   = module.prod_dns[0].aws_s3_bucket_website_configuration.brukskvalitetsplattform-ndla-no
}

moved {
  from = module.cloudfront-distribution-brukskvalitetsplattform
  to   = module.prod_dns[0].module.cloudfront-distribution-brukskvalitetsplattform
}

moved {
  from = aws_route53_record.brukskvalitetsplattform-ndla-no-A
  to   = module.prod_dns[0].aws_route53_record.brukskvalitetsplattform-ndla-no-A
}

moved {
  from = aws_s3_bucket.ai-ndla-no
  to   = module.prod_dns[0].aws_s3_bucket.ai-ndla-no
}

moved {
  from = aws_s3_bucket_website_configuration.ai-ndla-no
  to   = module.prod_dns[0].aws_s3_bucket_website_configuration.ai-ndla-no
}

moved {
  from = module.cloudfront-distribution-ai
  to   = module.prod_dns[0].module.cloudfront-distribution-ai
}

moved {
  from = aws_route53_record.ai-ndla-no-A
  to   = module.prod_dns[0].aws_route53_record.ai-ndla-no-A
}
