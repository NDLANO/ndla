# Bucket for codedeploy revisions only created if env_name=test (inspired by https://blog.gruntwork.io/terraform-tips-tricks-loops-if-statements-and-gotchas-f739bbae55f9#.nx713vro8)
resource "aws_s3_bucket" "codedeploy" {
  count = "${replace(replace(var.env_name, "test", "1"), "/^[^1].*/", "0")}"
  bucket = "codedeploy.releases.ndla"
  acl = "private"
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
				"arn:aws:s3:::codedeploy.releases.ndla",
				"arn:aws:s3:::codedeploy.releases.ndla/*"
			]
		}
	]
}
POLICY

  tags {
    Customer = "NDLA"
    Name = "codedeploy.releases.ndla"
  }
}
