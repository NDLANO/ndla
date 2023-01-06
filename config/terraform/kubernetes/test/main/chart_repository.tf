# DNS Record for chart repository
resource "aws_route53_record" "chart-repository-dns" {
  count   = local.ingress_domain_name != "" ? 1 : 0 # Only create dns records if domain name is set
  zone_id = module.test.route53_zone_id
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

resource "helm_release" "ndla-chart-museum" {
  name       = "honest-quokka"
  repository = module.test.helm_repositories.stable.url
  chart      = "chartmuseum"
  version    = "2.7.0"

  values = [
    <<EOF
env:
  open:
    STORAGE: amazon
    STORAGE_AMAZON_BUCKET: chart-repository.ndla
    STORAGE_AMAZON_PREFIX:
    STORAGE_AMAZON_REGION: eu-west-1
    DISABLE_API: false
  existingSecret: ndla-chartmuseum-secrets
  existingSecretMappings:
    BASIC_AUTH_USER: BASIC_AUTH_USERNAME
    BASIC_AUTH_PASS: BASIC_AUTH_PASSWORD

service:
  servicename: ndla-chartmuseum
EOF
  ]

}
