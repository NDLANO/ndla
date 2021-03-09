locals {
  domain_name = replace("statisk.${var.env_name}.ndla.no", "prod.", "")
}

resource "aws_s3_bucket" "static-uploaded-bucket" {
  bucket = local.domain_name
  acl    = "public-read"
  policy = <<POLICY
{
  "Version": "2012-10-17",
  "Id": "S3PolicyId1",
  "Statement": [
      {
          "Sid": "IPAllow",
          "Effect": "Allow",
          "Principal": "*",
          "Action": "s3:Get*",
          "Resource": "arn:aws:s3:::${local.domain_name}/*"
      },
      {
        "Sid": "AccountAllow",
        "Effect": "Allow",
        "Principal": {
          "AWS": [
            "arn:aws:iam::784120951859:root"
          ]
        },
        "Action": "s3:*",
        "Resource": [
          "arn:aws:s3:::${local.domain_name}/*"
        ]
      }
  ]
}
POLICY

  cors_rule {
    allowed_headers = ["*"]
    allowed_methods = ["GET"]
    allowed_origins = ["*"]
  }

  tags = {
    Customer    = "NDLA"
    Environment = var.env_name
    Name        = local.domain_name
  }

  website {
    index_document = "index.html"
  }
}
