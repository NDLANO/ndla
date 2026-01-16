# DNS Record for chart repository
resource "aws_route53_record" "chart-repository-dns" {
  count   = local.ingress_domain_name != "" ? 1 : 0
  zone_id = module.test.route53_env_zone_id
  name    = "charts"
  type    = "A"

  alias {
    name                   = local.ingress_domain_name
    zone_id                = module.test.elb_route53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

locals {
  bucket_name = "chart-repository.ndla"
}

# S3 Bucket to host chart files in
resource "aws_s3_bucket" "chart-repository-bucket" {
  bucket = local.bucket_name

  tags = {
    Customer = "NDLA"
    Name     = "chart-repository.ndla"
  }
}

resource "aws_s3_bucket_versioning" "chart-repository-bucket-versioning" {
  bucket = local.bucket_name
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_acl" "chart-repository-bucket-acl" {
  bucket = local.bucket_name
  acl    = "private"
}

resource "aws_s3_bucket_policy" "chart-repository-bucket-policy" {
  bucket = local.bucket_name
  # Deny på putobject for å hindre andre kontoer i å lagre objekter som "morkontoen" ikke kan lese
  policy = <<POLICY
{
	"Version": "2012-10-17",
	"Statement": [
		{
			"Sid": "AccountAllow",
			"Effect": "Allow",
			"Principal": {
				"AWS": [
					"arn:aws:iam::360689109834:root",
					"arn:aws:iam::950645517739:root"
				]
			},
			"Action": "s3:*",
			"Resource": [
				"arn:aws:s3:::chart-repository.ndla",
				"arn:aws:s3:::chart-repository.ndla/*"
			]
		},
		{
			"Sid": "AccountDeny",
			"Effect": "Deny",
			"Principal": {
				"AWS": [
					"arn:aws:iam::360689109834:root",
					"arn:aws:iam::950645517739:root"
				]
			},
			"Action": "s3:PutObject",
			"Resource": [
				"arn:aws:s3:::chart-repository.ndla",
				"arn:aws:s3:::chart-repository.ndla/*"
			]
		}
	]
}
POLICY
}

module "chart_museum_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = "2.7.0"

  name                 = "ndla-chartmuseum"
  attach_custom_policy = true

  policy_statements = [
    {
      effect = "Allow"
      actions = [
        "s3:ListBucket",
        "s3:DeleteObject",
        "s3:GetObject",
        "s3:PutObject"
      ]
      resources = [aws_s3_bucket.chart-repository-bucket.arn, "${aws_s3_bucket.chart-repository-bucket.arn}/*"]
    }
  ]

  associations = {
    this = {
      cluster_name    = module.test.cluster_name
      namespace       = "default"
      service_account = "ndla-chartmuseum"
    }
  }
}
