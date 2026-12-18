variable "usernames" {
  type = set(string)
  default = [
    "gv",
    "jonnat",
    "amatho",
    "irle"
  ]
}

resource "aws_iam_user" "ndla_release" {
  name = "ndla-release"
}

resource "aws_iam_user_policy" "ndla_release" {
  name   = "travisci-assumerole-policy"
  user   = aws_iam_user.ndla_release.name
  policy = data.aws_iam_policy_document.ndla_release.json
}

data "aws_iam_policy_document" "ndla_release" {
  statement {
    sid       = "AllowAssumeRole"
    effect    = "Allow"
    actions   = ["sts:AssumeRole"]
    resources = ["arn:aws:iam::950645517739:role/releaseAccess"]
  }

  statement {
    sid       = "AllowDockerLoginToECR"
    effect    = "Allow"
    actions   = ["ecr:GetAuthorizationToken"]
    resources = ["*"]
  }

  statement {
    sid    = "AllowKubeConfigGeneration"
    effect = "Allow"
    actions = [
      "eks:ListClusters",
      "eks:AccessKubernetesApi",
      "eks:DescribeCluster"
    ]
    resources = ["*"]
  }

  statement {
    sid    = "AllowCloudFrontInvalidationAfterDeploy"
    effect = "Allow"
    actions = [
      "cloudfront:ListDistributions",
      "cloudfront:CreateInvalidation"
    ]
    resources = ["*"]
  }
}

resource "aws_iam_user" "statisk-release" {
  name = "statisk-release"
}

resource "aws_iam_user_policy" "statisk-s3-policy" {
  name   = "statisk-s3-policy"
  user   = aws_iam_user.statisk-release.name
  policy = data.aws_iam_policy_document.statisk_release.json
}

data "aws_iam_policy_document" "statisk_release" {
  statement {
    sid    = "AllowS3ListGet"
    effect = "Allow"
    actions = [
      "s3:ListBucket"
    ]
    resources = ["arn:aws:s3:::statisk.test.ndla.no"]
  }

  statement {
    sid    = "AllowS3PutObjectRelease"
    effect = "Allow"
    actions = [
      "s3:PutObject",
      "s3:GetObject",
      "s3:DeleteObject"
    ]
    resources = ["arn:aws:s3:::statisk.test.ndla.no/*"]
  }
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
