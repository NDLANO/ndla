

resource "aws_ecr_repository" "travis_ci_docker_cache" {
  name = "ndla/deploy"
}

resource "aws_ecr_repository_policy" "travis_ci_docker_cache_policy" {
  repository = aws_ecr_repository.travis_ci_docker_cache.name
  policy     = <<EOF
{
    "Version": "2008-10-17",
    "Statement": [
        {
            "Sid": "AllowTravisDockerCache",
            "Effect": "Allow",
            "Principal": {
              "AWS": [
                "arn:aws:iam::784120951859:root",
                "arn:aws:iam::784120951859:user/${aws_iam_user.travisci-release.name}"
              ]
            },
            "Action": [
              "ecr:GetDownloadUrlForLayer",
              "ecr:BatchGetImage",
              "ecr:BatchCheckLayerAvailability",
              "ecr:PutImage",
              "ecr:InitiateLayerUpload",
              "ecr:UploadLayerPart",
              "ecr:CompleteLayerUpload",
              "ecr:DescribeRepositories",
              "ecr:GetRepositoryPolicy",
              "ecr:ListImages",
              "ecr:DescribeImages",
              "ecr:DeleteRepository",
              "ecr:BatchDeleteImage",
              "ecr:SetRepositoryPolicy",
              "ecr:DeleteRepositoryPolicy",
              "ecr:GetLifecyclePolicy",
              "ecr:PutLifecyclePolicy",
              "ecr:DeleteLifecyclePolicy",
              "ecr:GetLifecyclePolicyPreview",
              "ecr:StartLifecyclePolicyPreview"
            ]
        }
    ]
}
EOF

}
