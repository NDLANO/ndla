locals {
  only_in_prod = var.env_name == "prod" ? toset(["prod"]) : toset([])

  imported_zone_id = {
    prod    = "Z2AZQPZN5IMWJA"
    staging = "Z2FDMK4R4R7LSJ"
    test    = "Z3UE229H5VQZ8U"
  }[var.env_name]
}

import {
  for_each = { for env, id in { staging = "NWYMP933NLNKL", test = "N7UQPTUAIHB0R" } : env => id if env == var.env_name }
  to       = aws_route53_delegation_set.main[0]
  id       = each.value
}

import {
  to = aws_kms_key.hosted_zone_kms_key
  id = {
    prod    = "2d1897ef-f397-44e0-a446-f54c7030c390"
    staging = "a8cd7d2d-dda5-48af-9851-4a5e32ae0b5e"
    test    = "a9364988-4911-48a2-8316-73eefadc62dd"
  }[var.env_name]
}

import {
  to = aws_route53_zone.env-ndla-no
  id = local.imported_zone_id
}

import {
  to = aws_route53_key_signing_key.hosted_zone_key_signing_key
  id = "${local.imported_zone_id},${var.dns_root_domain}-signing-key"
}

import {
  to = aws_route53_hosted_zone_dnssec.hosted_zone_dnssec
  id = local.imported_zone_id
}

import {
  to = aws_route53_record.grafana-env-ndla-no[0]
  id = "${local.imported_zone_id}_grafana.${var.dns_root_domain}_A"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_route53_record.ai-ndla-no-A
  id       = "Z2AZQPZN5IMWJA_ai.ndla.no._A"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_route53_record.blogg-ndla-no-A
  id       = "Z2AZQPZN5IMWJA_blogg.ndla.no_A"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_route53_record.brukskvalitet-ndla-no-A
  id       = "Z2AZQPZN5IMWJA_brukskvalitet.ndla.no._A"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_route53_record.brukskvalitetsplattform-ndla-no-A
  id       = "Z2AZQPZN5IMWJA_brukskvalitetsplattform.ndla.no._A"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_route53_record.i-ndla-no-A
  id       = "Z2AZQPZN5IMWJA_i.ndla.no._A"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_route53_record.om-ndla-no-A
  id       = "Z2AZQPZN5IMWJA_om.ndla.no._A"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_s3_bucket.ai-ndla-no
  id       = "ai.ndla.no"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_s3_bucket.brukskvalitet-ndla-no
  id       = "brukskvalitet.ndla.no"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_s3_bucket.brukskvalitetsplattform-ndla-no
  id       = "brukskvalitetsplattform.ndla.no"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_s3_bucket.intranett-ndla-no
  id       = "i.ndla.no"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_s3_bucket.om-ndla-no
  id       = "om.ndla.no"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_s3_bucket_acl.brukskvalitet-ndla-no
  id       = "brukskvalitet.ndla.no,public-read"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_s3_bucket_acl.brukskvalitetsplattform-ndla-no
  id       = "brukskvalitetsplattform.ndla.no,public-read"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_s3_bucket_acl.intranett-ndla-no
  id       = "i.ndla.no,public-read"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_s3_bucket_acl.om-ndla-no
  id       = "om.ndla.no,public-read"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_s3_bucket_website_configuration.ai-ndla-no
  id       = "ai.ndla.no"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_s3_bucket_website_configuration.brukskvalitet-ndla-no
  id       = "brukskvalitet.ndla.no"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_s3_bucket_website_configuration.brukskvalitetsplattform-ndla-no
  id       = "brukskvalitetsplattform.ndla.no"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_s3_bucket_website_configuration.intranett-ndla-no
  id       = "i.ndla.no"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].aws_s3_bucket_website_configuration.om-ndla-no
  id       = "om.ndla.no"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-ai.aws_acm_certificate.cloudfront_cert
  id       = "arn:aws:acm:us-east-1:950645517739:certificate/ee98857b-0cfe-49c0-801a-b3719ec74172"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-ai.aws_cloudfront_cache_policy.this
  id       = "3982349c-60d4-4ee4-8682-8b0b1a4310be"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-ai.aws_cloudfront_distribution.this
  id       = "E1QNDE9IF1N3Y4"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-ai.aws_cloudfront_origin_request_policy.this
  id       = "7c0cd8ce-8da1-4c64-a4de-6cd1d86b5313"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-ai.aws_route53_record.cloudfront_cert_validation["ai.ndla.no"]
  id       = "Z2AZQPZN5IMWJA__232c8852c1f3a52dd480edf51c8eacd9.ai.ndla.no._CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-brukskvalitet.aws_acm_certificate.cloudfront_cert
  id       = "arn:aws:acm:us-east-1:950645517739:certificate/c87a6caa-d431-46f9-8c1c-f4521be8631b"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-brukskvalitet.aws_cloudfront_cache_policy.this
  id       = "9da69ad9-9f21-4b62-a232-30a3230f660d"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-brukskvalitet.aws_cloudfront_distribution.this
  id       = "E3LNFZ5E6IPKKV"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-brukskvalitet.aws_cloudfront_origin_request_policy.this
  id       = "209aaccb-ce11-40b8-ad75-7fc188e8c938"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-brukskvalitet.aws_route53_record.cloudfront_cert_validation["brukskvalitet.ndla.no"]
  id       = "Z2AZQPZN5IMWJA__7576756f5c5ef6440f625d2eb18332f2.brukskvalitet.ndla.no._CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-brukskvalitetsplattform.aws_acm_certificate.cloudfront_cert
  id       = "arn:aws:acm:us-east-1:950645517739:certificate/b0c41d18-f7e9-44c5-88c2-e090571e347f"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-brukskvalitetsplattform.aws_cloudfront_cache_policy.this
  id       = "a77ae474-8804-455a-b15a-63481ecbf3ec"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-brukskvalitetsplattform.aws_cloudfront_distribution.this
  id       = "EI00IJVWGQ6O9"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-brukskvalitetsplattform.aws_cloudfront_origin_request_policy.this
  id       = "1602e426-1784-4570-bd95-85ba2cfb5e6d"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-brukskvalitetsplattform.aws_route53_record.cloudfront_cert_validation["brukskvalitetsplattform.ndla.no"]
  id       = "Z2AZQPZN5IMWJA__03346bd18c95f5835877c0496409a07f.brukskvalitetsplattform.ndla.no._CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-intranett.aws_acm_certificate.cloudfront_cert
  id       = "arn:aws:acm:us-east-1:950645517739:certificate/a0999fc0-9b19-463e-bce6-61b0979d87d2"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-intranett.aws_cloudfront_cache_policy.this
  id       = "e8937604-8183-4e4c-9450-ba83b90b73ae"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-intranett.aws_cloudfront_distribution.this
  id       = "E399XVUL8TILU5"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-intranett.aws_cloudfront_origin_request_policy.this
  id       = "545f1920-ceb0-4a3c-89d6-ac021ae28245"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-intranett.aws_route53_record.cloudfront_cert_validation["i.ndla.no"]
  id       = "Z2AZQPZN5IMWJA__33253c35f730a19922b8de569a13f7fc.i.ndla.no._CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-om.aws_acm_certificate.cloudfront_cert
  id       = "arn:aws:acm:us-east-1:950645517739:certificate/07f6ddae-88c2-4903-98f0-43fac1aa8877"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-om.aws_cloudfront_cache_policy.this
  id       = "0bb653d6-6b40-4b2b-8dc7-7641dbda7949"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-om.aws_cloudfront_distribution.this
  id       = "EDJQBRXPVSGSU"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-om.aws_cloudfront_origin_request_policy.this
  id       = "5cb45440-5ece-40a3-8fa8-1d8ca9b24546"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.cloudfront-distribution-om.aws_route53_record.cloudfront_cert_validation["om.ndla.no"]
  id       = "Z2AZQPZN5IMWJA__41ec208276c3efc829ce4f511fa3655c.om.ndla.no._CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.bing-verify-CNAME
  id       = "Z2AZQPZN5IMWJA_56919909720d8c37e048cc198c71f7c1_CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.designmanual-CNAME
  id       = "Z2AZQPZN5IMWJA_designmanual_CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.dmarc-nyhetsbrev-CNAME
  id       = "Z2AZQPZN5IMWJA__dmarc.nyhetsbrev_TXT"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.domainkey-nyhetsbrev-CNAME
  id       = "Z2AZQPZN5IMWJA_key1._domainkey.nyhetsbrev_CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.explore-ndla-no-NS
  id       = "Z2AZQPZN5IMWJA_explore_NS"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.f893fde9b029b8b43f3c45f6799d6fb7-ndla-no-CNAME
  id       = "Z2AZQPZN5IMWJA_f893fde9b029b8b43f3c45f6799d6fb7.ndla.no._CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.github-verify-TXT
  id       = "Z2AZQPZN5IMWJA__github-challenge-ndlano_TXT"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.google-_domainkey-ndla-no-TXT
  id       = "Z2AZQPZN5IMWJA_google._domainkey.ndla.no._TXT"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.google6bb0d0e41f284fef-ndla-no-CNAME
  id       = "Z2AZQPZN5IMWJA_google6bb0d0e41f284fef.ndla.no._CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.h5p-staging-ndla-no-NS
  id       = "Z2AZQPZN5IMWJA_h5p-staging_NS"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.h5p-test-ndla-no-NS
  id       = "Z2AZQPZN5IMWJA_h5p-test_NS"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.key1-_domainkey-ndla-no-CNAME
  id       = "Z2AZQPZN5IMWJA_key1._domainkey.ndla.no._CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.ndla-no-MX
  id       = "Z2AZQPZN5IMWJA_ndla.no._MX"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.nyhetsbrev-CNAME
  id       = "Z2AZQPZN5IMWJA_nyhetsbrev_CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.services-ndla-no-NS
  id       = "Z2AZQPZN5IMWJA_services_NS"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.smtpapi-_domainkey-ndla-no-TXT
  id       = "Z2AZQPZN5IMWJA_smtpapi._domainkey.ndla.no._TXT"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.status-ndla-no-CNAME
  id       = "Z2AZQPZN5IMWJA_status.ndla.no_CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.stier-TXT[0]
  id       = "Z2AZQPZN5IMWJA_stier_TXT"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.support-ndla-no-CNAME
  id       = "Z2AZQPZN5IMWJA_support.ndla.no._CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.utforske-ndla-no-NS
  id       = "Z2AZQPZN5IMWJA_utforske_NS"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.vercel-verify-TXT
  id       = "Z2AZQPZN5IMWJA__vercel_TXT"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.zeit-verify-CNAME
  id       = "Z2AZQPZN5IMWJA__now_TXT"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.zendesk-domainkey1-CNAME
  id       = "Z2AZQPZN5IMWJA_zendesk1._domainkey_CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.zendesk-domainkey2-CNAME
  id       = "Z2AZQPZN5IMWJA_zendesk2._domainkey_CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.zendesk-mail1-CNAME
  id       = "Z2AZQPZN5IMWJA_zendesk1_CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.zendesk-mail2-CNAME
  id       = "Z2AZQPZN5IMWJA_zendesk2_CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.zendesk-mail3-CNAME
  id       = "Z2AZQPZN5IMWJA_zendesk3_CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.zendesk-mail4-CNAME
  id       = "Z2AZQPZN5IMWJA_zendesk4_CNAME"
}

import {
  for_each = local.only_in_prod
  to       = module.prod[0].module.legacy_records.aws_route53_record.zendeskverification-TXXT
  id       = "Z2AZQPZN5IMWJA_zendeskverification_TXT"
}
