moved {
  from = module.cloudfront-distribution-images
  to   = module.prod.module.image_api_cloudfront
}

moved {
  from = aws_route53_record.images-ndla-no-A
  to   = module.prod.aws_route53_record.images_ndla_no_A
}

moved {
  from = aws_route53_zone.ndla-no
  to   = module.prod.aws_route53_zone.env-ndla-no[0]
}

moved {
  from = aws_route53_record.ndla-no-A
  to   = module.prod.aws_route53_record.friendly-tld-env[0]
}

moved {
  from = module.legacy_records.aws_route53_record.www-ndla-no-CNAME
  to   = module.prod.aws_route53_record.www-env[0]
}

moved {
  from = aws_route53_record.api-ndla-no-A
  to   = module.prod.aws_route53_record.root_record_env[0]
}

moved {
  from = aws_route53_record.auth0_login_domain
  to   = module.prod.aws_route53_record.auth0_login_domain[0]
}

moved {
  from = aws_route53_record.grafana-ndla-no-A
  to   = module.prod.aws_route53_record.grafana-env-ndla-no[0]
}

moved {
  from = aws_route53_record.tall-ndla-no-A
  to   = module.prod.aws_route53_record.tall-env[0]
}

moved {
  from = aws_route53_record.stier-ndla-no-A
  to   = module.prod.aws_route53_record.learningpath-frontend-friendly-env[0]
}

moved {
  from = aws_route53_record.ed-ndla-no-A
  to   = module.prod.aws_route53_record.ed-env[0]
}

moved {
  from = module.prod.aws_route53_record.kvalitet-bookstack-prod[0]
  to   = module.prod.aws_route53_record.kvalitet-bookstack[0]
}

import {
  to = module.prod.aws_bedrock_foundation_model_agreement.bedrock_model
  id = "anthropic.claude-haiku-4-5-20251001-v1:0"
}
