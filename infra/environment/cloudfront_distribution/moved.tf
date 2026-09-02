// Renamed when this module stopped being S3 specific. This is also where the
// distributions moved in from environment/moved.tf and static-public-s3/moved.tf land.
moved {
  from = aws_cloudfront_distribution.s3_cloudfront
  to   = aws_cloudfront_distribution.this
}
