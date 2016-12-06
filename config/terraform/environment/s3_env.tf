# Bucket for ELB access logs
variable "elb_account_id_eu-central-1" { default = "054676820928" }
variable "elb_accesslogs_bucketname" { default = ".elb-access-logs.ndla"}
resource "aws_s3_bucket" "elb-accesslogs" {
  bucket = "${var.env_name}${var.elb_accesslogs_bucketname}"
  acl = "private"

  ### Remove before prod
  force_destroy = true
  policy = <<POLICY
{
  "Version": "2012-10-17",
  "Id": "S3PolicyId2",
  "Statement": [
      {
          "Sid": "IPAllow",
          "Effect": "Allow",
          "Principal": "*",
          "Action": "s3:*",
          "Resource": "arn:aws:s3:::${var.env_name}${var.elb_accesslogs_bucketname}/*",
          "Condition": {
              "IpAddress": {"aws:SourceIp": [ "${join("\", \"", var.knowit_cidr)}" ]}
          }
      },
      {
          "Sid": "ELBAllow",
          "Effect": "Allow",
			"Principal": {
				"AWS": "arn:aws:iam::${var.elb_account_id_eu-central-1}:root"
			},
          "Action": "s3:PutObject",
          "Resource": "arn:aws:s3:::${var.env_name}${var.elb_accesslogs_bucketname}/*"
      }
  ]
}
POLICY

  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "${var.env_name}.elb_access_logs.ndla"
  }
}

resource "aws_s3_bucket" "environment-secrets" {
  bucket = "${var.env_name}.secrets.ndla"
  acl = "private"
  force_destroy = true
  policy = <<POLICY
{
  "Version": "2012-10-17",
  "Id": "PutObjPolicy",
  "Statement": [
    {
      "Sid": "DenyIncorrectEncryptionHeader",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:PutObject",
      "Resource": "arn:aws:s3:::${var.env_name}.secrets.ndla/*",
      "Condition": {
        "StringNotEquals": {
          "s3:x-amz-server-side-encryption": "AES256"
        }
      }
    },
    {
      "Sid": "DenyUnEncryptedObjectUploads",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:PutObject",
      "Resource": "arn:aws:s3:::${var.env_name}.secrets.ndla/*",
      "Condition": {
        "Null": {
          "s3:x-amz-server-side-encryption": "true"
        }
      }
    },
    {
      "Sid": "IPAllow",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": "arn:aws:s3:::${var.env_name}.secrets.ndla/*",
      "Condition": {
          "IpAddress": {"aws:SourceIp": [ "${join("\", \"", var.knowit_cidr)}" ]}
      }
    }
  ]
}
POLICY

  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "${var.env_name}.secrets.ndla"
  }
}
