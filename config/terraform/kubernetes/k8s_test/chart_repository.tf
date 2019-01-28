# DNS Record for chart repository
resource "aws_route53_record" "chart-repository-dns" {
  count = 1
  zone_id = "${module.k8s_test.route53_zone_id}"
  name    = "charts"
  type    = "A"

  alias {
    name                   = "${local.ingress_domain_name}"
    zone_id                = "${module.k8s_test.elb_route53_zone_ids[local.aws_region]}"
    evaluate_target_health = true
  }
}


# S3 Bucket to host chart files in
resource "aws_s3_bucket" "chart-repository-bucket" {
  count = "${local.env_name == "k8s_test" ? 1 : 0}"
  bucket = "chart-repository.ndla"
  acl = "private"
  region = "${local.aws_region}"

  versioning {
    enabled = true
  }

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

  tags {
    Customer = "NDLA"
    Name = "chart-repository.ndla"
  }
}
