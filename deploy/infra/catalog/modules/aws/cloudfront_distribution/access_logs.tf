resource "aws_cloudwatch_log_group" "access_logs" {
  provider = aws.virginia
  count    = var.enable_access_logs ? 1 : 0

  name              = "/aws/vendedlogs/cloudfront/${local.name_prefix}"
  retention_in_days = var.access_log_retention_in_days
}

resource "aws_cloudwatch_log_delivery_source" "access_logs" {
  provider = aws.virginia
  count    = var.enable_access_logs ? 1 : 0

  name         = "${local.name_prefix}-access-logs"
  log_type     = "ACCESS_LOGS"
  resource_arn = aws_cloudfront_distribution.this.arn
}

resource "aws_cloudwatch_log_delivery_destination" "access_logs" {
  provider = aws.virginia
  count    = var.enable_access_logs ? 1 : 0

  name          = "${local.name_prefix}-access-logs"
  output_format = "json"

  delivery_destination_configuration {
    destination_resource_arn = aws_cloudwatch_log_group.access_logs[0].arn
  }
}

resource "aws_cloudwatch_log_delivery" "access_logs" {
  provider = aws.virginia
  count    = var.enable_access_logs ? 1 : 0

  delivery_source_name     = aws_cloudwatch_log_delivery_source.access_logs[0].name
  delivery_destination_arn = aws_cloudwatch_log_delivery_destination.access_logs[0].arn
  record_fields            = var.access_log_record_fields
}
