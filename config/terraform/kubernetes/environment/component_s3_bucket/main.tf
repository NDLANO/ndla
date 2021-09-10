locals {
  bucket_name = "${replace(var.env_name, "_", "-")}.${var.bucket_name}"
}
resource "aws_s3_bucket" "s3_bucket" {
  bucket = local.bucket_name
  policy = <<POLICY
{
  "Version": "2012-10-17",
  "Id": "S3PolicyId1",
  "Statement": [
      {
          "Sid": "IPAllow",
          "Effect": "Allow",
          "Principal": "*",
          "Action": [
            "s3:Get*"
          ],
          "Resource": "arn:aws:s3:::${local.bucket_name}/*",
          "Condition": {
		    "StringLike": {
			  "aws:Referer": "ndla_proxy"
            }
          }
      }
  ]
}
POLICY

  tags = {
    Customer    = "NDLA"
    Environment = var.env_name
    Name        = local.bucket_name
  }

  dynamic "cors_rule" {
    for_each = var.cors_rules
    content {
      allowed_methods = cors_rule.value.allowed_methods
      allowed_headers = cors_rule.value.allowed_headers
      allowed_origins = cors_rule.value.allowed_origins
    }
  }
}
