resource "aws_s3_bucket" "helm-repository-bucket" {
  count = "${local.env_name == "k8s_test" ? 1 : 0}"
  bucket = "helm-repository.ndla"
  acl = "private"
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
				"arn:aws:s3:::helm-repository.ndla",
				"arn:aws:s3:::helm-repository.ndla/*"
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
				"arn:aws:s3:::helm-repository.ndla",
				"arn:aws:s3:::helm-repository.ndla/*"
			]
		}
	]
}
POLICY

  tags {
    Customer = "NDLA"
    Name = "helm-repository.ndla"
  }
}
