
resource "aws_iam_user" "arnes_billing_user" {
  name = "arne.lovold"
}

resource "aws_iam_user_policy" "billing_full_access" {
  name = "Billing_Full_Access"
  user = aws_iam_user.arnes_billing_user.name

  policy = <<POLICY
{
    "Version": "2012-10-17",
    "Statement": {
        "Effect": "Allow",
        "Action": [
            "aws-portal:*",
            "cur:*",
            "budgets:*",
            "iam:ChangePassword"
        ],
        "Resource": "*"
    }
}
POLICY
}

resource "aws_iam_user" "guttorm_hveem" {
  name = "guttorm.hveem"
}

resource "aws_iam_user_policy_attachment" "guttorm_hveem_policy" {
  policy_arn = "arn:aws:iam::aws:policy/CloudWatchReadOnlyAccess"
  user       = aws_iam_user.guttorm_hveem.name
}

resource "aws_iam_user_policy_attachment" "guttorm_hveem_change_password" {
  policy_arn = "arn:aws:iam::aws:policy/IAMUserChangePassword"
  user       = aws_iam_user.guttorm_hveem.name
}


resource "aws_iam_role" "release_role" {
  name               = "releaseAccess"
  assume_role_policy = <<POLICY
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "AWS": "arn:aws:iam::784120951859:root"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
POLICY
}

resource "aws_iam_role_policy" "ecr_repo_access_for_release" {
  policy = <<POLICY
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "AllowToListAndCreateRepos",
            "Effect": "Allow",
            "Action": [
                "ecr:CreateRepository",
                "ecr:GetAuthorizationToken",
                "ecr:DescribeRepositories"
            ],
            "Resource": "*"
        },
        {
            "Sid": "AllowToPushAndListImages",
            "Effect": "Allow",
            "Action": [
                "ecr:BatchCheckLayerAvailability",
                "ecr:BatchDeleteImage",
                "ecr:BatchGetImage",
                "ecr:CompleteLayerUpload",
                "ecr:DeleteLifecyclePolicy",
                "ecr:DescribeImages",
                "ecr:DescribeRepositories",
                "ecr:GetDownloadUrlForLayer",
                "ecr:GetLifecyclePolicy",
                "ecr:GetLifecyclePolicyPreview",
                "ecr:GetRepositoryPolicy",
                "ecr:InitiateLayerUpload",
                "ecr:ListImages",
                "ecr:PutImage",
                "ecr:PutLifecyclePolicy",
                "ecr:SetRepositoryPolicy",
                "ecr:StartLifecyclePolicyPreview",
                "ecr:UploadLayerPart"
            ],
            "Resource": "arn:aws:ecr:eu-central-1:950645517739:repository/*"
        }
    ]
}
POLICY
  role   = aws_iam_role.release_role.name
}

resource "aws_iam_user" "statisk-release" {
  name = "statisk-release"
}

resource "aws_iam_user_policy" "statisk-s3-policy" {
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
          "Resource": "arn:aws:s3:::statisk.ndla.no"
      },
      {
          "Sid": "AllowS3PutObjectRelease",
          "Effect": "Allow",
          "Action": [
            "s3:PutObject",
            "s3:GetObject",
            "s3:DeleteObject"
          ],
          "Resource": "arn:aws:s3:::statisk.ndla.no/*"
      }
    ]
}
POLICY

  user = aws_iam_user.statisk-release.name
  name = "statisk-s3-policy"
}