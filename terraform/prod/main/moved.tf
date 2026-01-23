moved {
  from = module.cloudfront-distribution-images
  to   = module.prod.module.image_api_cloudfront
}

moved {
  from = aws_route53_record.images-ndla-no-A
  to   = module.prod.aws_route53_record.images_ndla_no_A
}
