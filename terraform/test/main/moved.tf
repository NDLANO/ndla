removed {
  from = aws_s3_bucket.chart-repository-bucket
  lifecycle {
    destroy = false
  }
}
