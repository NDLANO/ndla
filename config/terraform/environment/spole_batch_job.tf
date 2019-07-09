# Bucket for spoling
resource "aws_s3_bucket" "spolebucket" {
  bucket = "${var.env_name}-spoling.ndla"
  acl    = "public-read"

  policy = <<POLICY
{
    "Version": "2012-10-17",
    "Id": "S3SpolePolicy",
    "Statement": [
        {
            "Sid": "IPAllow",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:Get*",
            "Resource": "arn:aws:s3:::${var.env_name}-spoling.ndla/*"
        },
        {
          "Sid": "AccountAllow",
          "Effect": "Allow",
          "Principal": {
            "AWS": [
              "arn:aws:iam::${var.aws_account_nr[var.env_name]}:root"
            ]
          },
          "Action": "s3:*",
          "Resource": [
            "arn:aws:s3:::${var.env_name}-spoling.ndla/*"
          ]
        }
    ]
}
POLICY


  tags = {
    Customer = "NDLA"
    Name = "${var.env_name}-spoling.ndla"
  }
}

# ECR repo for fetch_and_run docker images
resource "aws_ecr_repository" "ndla" {
  count = var.env_name == "prod" ? 1 : 0
  name = "ndla/fetch_and_run"
}

resource "aws_ecr_repository_policy" "ndla" {
  count = var.env_name == "prod" ? 1 : 0
  repository = aws_ecr_repository.ndla[0].name

  policy = <<EOF
{
    "Version": "2008-10-17",
    "Statement": [
        {
            "Sid": "adminAccess",
            "Effect": "Allow",
            "Principal": {
              "AWS": [ "arn:aws:iam::950645517739:root", "arn:aws:iam::360689109834:root", "arn:aws:iam::784120951859:root" ]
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

# Batch environment settings
resource "aws_security_group" "batch" {
  name        = "${var.env_name}-batch-security_group"
  description = "Security rules for batch instances"
  vpc_id      = aws_vpc.vpc.id

  tags = {
    Customer    = "NDLA"
    Environment = var.env_name
    Name        = "batch_security_group.ndla"
  }
}

resource "aws_security_group_rule" "batch-outbound" {
  type      = "egress"
  from_port = 0
  to_port   = 0
  protocol  = "-1"

  security_group_id = aws_security_group.batch.id
  cidr_blocks = [
    "0.0.0.0/0"]
}

resource "aws_security_group_rule" "batch_http" {
  type      = "ingress"
  from_port = 80
  to_port   = 80
  protocol  = "tcp"

  security_group_id = aws_security_group.batch.id
  cidr_blocks = [
    "0.0.0.0/0"]
}

resource "aws_batch_compute_environment" "batch-environment" {
  compute_environment_name = "${var.env_name}_batch_environment"
  lifecycle {
    ignore_changes = ["compute_resources[0].desired_vcpus"]
  }
  compute_resources {
    instance_role = aws_iam_instance_profile.ecs_instance_role.arn
    instance_type = [
      "optimal",
    ]
    max_vcpus = 256
    min_vcpus = 0
    security_group_ids = [
      aws_security_group.batch.id,
    ]
    subnets = [
      "${aws_subnet.private_a.id},${aws_subnet.private_b.id}",
    ]
    type = "EC2"
    tags = {
      Customer    = "ndla"
      Name        = "${var.env_name}-batch_environment.ndla"
      Environment = var.env_name
    }
  }
  service_role = aws_iam_role.batch_role.arn
  type         = "MANAGED"
  depends_on = [
    aws_iam_role_policy_attachment.batch_service_role]
}

resource "aws_batch_job_queue" "batch-queue" {
  depends_on = [
    aws_batch_compute_environment.batch-environment]
  name     = "${var.env_name}-ndla-batch-job-queue"
  state    = "ENABLED"
  priority = 1
  compute_environments = [
    aws_batch_compute_environment.batch-environment.arn]
}

