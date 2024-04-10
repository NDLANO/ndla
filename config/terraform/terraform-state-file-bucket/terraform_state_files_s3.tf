# A bucket for terraform state files, shared between accounts
resource "aws_s3_bucket" "terraform_state_files" {
  bucket = "terraform-state-files.ndla"
  acl    = "private"
  versioning {
    enabled = true
  }

  policy = <<POLICY
{
	"Version": "2012-10-17",
	"Statement": [
		{
			"Sid": "AccountAllow",
			"Effect": "Allow",
			"Principal": {
				"AWS": "arn:aws:iam::950645517739:root",
				"AWS": "arn:aws:iam::360689109834:root",
				"AWS": "arn:aws:iam::784120951859:root"
			},
			"Action": "s3:*",
			"Resource": [
				"arn:aws:s3:::terraform-state-files.ndla",
				"arn:aws:s3:::terraform-state-files.ndla/*"
			]
		}
	]
}
POLICY

  tags = {
    Customer = "NDLA"
    Name     = "terraform-state-files.ndla"
  }
}
