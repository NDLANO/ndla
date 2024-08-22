variable "usernames" {
  type = set(string)
  default = [
    "gv",
    "jonnat",
    "joncar",
    "katrinewist",
    "mapoken",
    "evejoh",
    "rauboti",
  ]
}

resource "aws_iam_user" "travisci-release" {
  name = "travisci-release"
}

resource "aws_iam_user_policy" "travisci-assumerole-policy" {
  policy = <<POLICY
{
    "Version": "2012-10-17",
    "Statement": [
      {
          "Sid": "AllowS3ListGet",
          "Effect": "Allow",
          "Action": [
            "s3:ListBucket"
          ],
          "Resource": "arn:aws:s3:::codedeploy.releases.ndla"
      },
      {
          "Sid": "AllowS3PutObjectRelease",
          "Effect": "Allow",
          "Action": [
            "s3:PutObject",
            "s3:GetObject",
            "s3:DeleteObject"
          ],
          "Resource": "arn:aws:s3:::codedeploy.releases.ndla/*"
      },
      {
          "Sid": "AllowAssumeRole",
          "Effect": "Allow",
          "Action": "sts:AssumeRole",
          "Resource": "arn:aws:iam::950645517739:role/releaseAccess"
      },
      {
          "Sid": "AllowDockerLoginToECR",
          "Effect": "Allow",
          "Action": "ecr:GetAuthorizationToken",
          "Resource": "*"
      },
      {
          "Sid": "AllowKubeConfigGeneration",
          "Effect": "Allow",
          "Action": [
            "eks:ListClusters",
            "eks:AccessKubernetesApi",
            "eks:DescribeCluster"
          ],
          "Resource": "*"
      }
    ]
}
POLICY

  user = aws_iam_user.travisci-release.name
  name = "travisci-assumerole-policy"
}

resource "aws_iam_user" "statisk-release" {
  name = "statisk-release"
}

resource "aws_iam_user" "jan" {
  name = "jan"
}

resource "aws_iam_policy" "statisk-s3-policy" {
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
          "Resource": "arn:aws:s3:::statisk.test.ndla.no"
      },
      {
          "Sid": "AllowS3PutObjectRelease",
          "Effect": "Allow",
          "Action": [
            "s3:PutObject",
            "s3:GetObject",
            "s3:DeleteObject"
          ],
          "Resource": "arn:aws:s3:::statisk.test.ndla.no/*"
      }
    ]
}
POLICY
}

resource "aws_iam_policy_attachment" "statisk-s3-policy-jan" {
  name       = "statisk-s3-policy-attachment"
  users      = [aws_iam_user.jan.name, aws_iam_user.statisk-release.name]
  policy_arn = aws_iam_policy.statisk-s3-policy.arn
}


resource "aws_iam_user" "iam-users" {
  for_each = var.usernames
  name     = each.key
}

resource "aws_iam_group" "admin" {
  name = "Administrators"
}

resource "aws_iam_group_membership" "admin" {
  name  = "admin"
  users = keys(aws_iam_user.iam-users)
  group = aws_iam_group.admin.name
}

resource "aws_iam_group_policy" "prod_access" {
  name   = "AccessNDLAProd"
  group  = aws_iam_group.admin.id
  policy = <<POLICY
{
    "Version": "2012-10-17",
    "Statement": {
        "Effect": "Allow",
        "Action": "sts:AssumeRole",
        "Resource": "arn:aws:iam::950645517739:role/adminAccess"
    }
}
POLICY

}

resource "aws_iam_group_policy" "staging_access" {
  name   = "AccessNDLAStaging"
  group  = aws_iam_group.admin.id
  policy = <<POLICY
{
    "Version": "2012-10-17",
    "Statement": {
        "Effect": "Allow",
        "Action": "sts:AssumeRole",
        "Resource": "arn:aws:iam::360689109834:role/adminAccess"
    }
}
POLICY

}

resource "aws_iam_group_policy_attachment" "admin" {
  group      = aws_iam_group.admin.id
  policy_arn = "arn:aws:iam::aws:policy/AdministratorAccess"
}

resource "aws_iam_account_alias" "alias" {
  account_alias = "ndlano"
}

