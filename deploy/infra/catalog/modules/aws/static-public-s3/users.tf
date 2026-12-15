resource "aws_iam_role" "static-user-role" {
  name = "${var.env_name}-transfer-static-upload-iam-role"

  assume_role_policy = <<EOF
{
    "Version": "2012-10-17",
    "Statement": [
        {
        "Effect": "Allow",
        "Principal": {
            "Service": "transfer.amazonaws.com"
        },
        "Action": "sts:AssumeRole"
        }
    ]
}
EOF
}

resource "aws_iam_role_policy" "static-user-role-policy" {
  name = "${var.env_name}-transfer-static-upload-iam-policy"
  role = aws_iam_role.static-user-role.id

  policy = <<POLICY
{
    "Version": "2012-10-17",
    "Statement": [
      {
         "Effect":"Allow",
         "Action": "s3:*",
         "Resource":"${aws_s3_bucket.static-uploaded-bucket.arn}"
      },
      {
         "Effect":"Allow",
         "Action": "s3:*",
         "Resource":"${aws_s3_bucket.static-uploaded-bucket.arn}/*"
      }
    ]
}
POLICY
}

resource "aws_iam_user" "jan" {
  name = "jan"
}


resource "aws_iam_policy" "s3-policy" {
  policy = <<POLICY
{
    "Version": "2012-10-17",
    "Statement": [
      {
          "Sid": "AllowListAccountS3Buckets",
          "Effect": "Allow",
          "Action": [
            "s3:ListAllMyBuckets"
          ],
          "Resource": "arn:aws:s3:::*"
      },
      {
          "Sid": "AllowS3ListGet",
          "Effect": "Allow",
          "Action": [
            "s3:ListBucket"
          ],
          "Resource": "${aws_s3_bucket.static-uploaded-bucket.arn}"
      },
      {
          "Sid": "AllowS3PutObjectRelease",
          "Effect": "Allow",
          "Action": [
            "s3:PutObject",
            "s3:GetObject",
            "s3:DeleteObject"
          ],
          "Resource": "${aws_s3_bucket.static-uploaded-bucket.arn}/*"
      }
    ]
}
POLICY
}

resource "aws_iam_policy_attachment" "statisk-s3-policy-jan" {
  name       = "statisk-s3-policy-attachment-${var.env_name}"
  users      = [aws_iam_user.jan.name]
  policy_arn = aws_iam_policy.s3-policy.arn
}
