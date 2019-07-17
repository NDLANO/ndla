resource "aws_s3_bucket" "s3_bucket" {
  bucket = "${var.env_name}.${var.bucket_name}"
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
          "Resource": "arn:aws:s3:::${var.env_name}.${var.bucket_name}/*",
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
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "${var.env_name}.${var.bucket_name}"
  }
}
