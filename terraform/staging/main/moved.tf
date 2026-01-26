moved {
  from = module.cloudfront-distribution-images
  to   = module.staging.module.image_api_cloudfront
}

moved {
  from = aws_route53_record.images-ndla-no-A
  to   = module.staging.aws_route53_record.images_ndla_no_A
}
