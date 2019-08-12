resource "aws_iam_role" "release_role" {
  count = var.env_name == "prod" ? 1 : 0
  name = "releaseAccess"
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
  count = var.env_name == "prod" ? 1 : 0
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
  role = aws_iam_role.release_role[count.index].name
}

resource "aws_iam_user" "arnes_billing_user" {
  count = var.env_name == "prod" ? 1 : 0
  name  = "arne.lovold"
}

resource "aws_iam_user_policy" "billing_full_access" {
  count = var.env_name == "prod" ? 1 : 0
  name  = "Billing_Full_Access"
  user  = aws_iam_user.arnes_billing_user[0].name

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

