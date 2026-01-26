moved {
  from = module.cloudfront-distribution-images
  to   = module.test.module.image_api_cloudfront
}

moved {
  from = aws_route53_record.images-ndla-no-A
  to   = module.test.aws_route53_record.images_ndla_no_A
}

moved {
  from = aws_iam_user.travisci-release
  to   = aws_iam_user.ndla_release
}
