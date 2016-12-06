#
# Service role for CodeDeploy service
#
resource "aws_iam_role" "codedeploy_service_role" {
  name = "CodedeployServiceRole-${var.env_name}"
  assume_role_policy = <<POLICY
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "",
      "Effect": "Allow",
      "Principal": {
        "Service": "codedeploy.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
POLICY
}

resource "aws_iam_policy_attachment" "codedeploy_service_policy_attachment" {
  name = "CodeDeployServiceRole-${var.env_name}"
  roles = [
    "${aws_iam_role.codedeploy_service_role.name}"]
  policy_arn = "${aws_iam_policy.codedeploy_service_policy.arn}"
}

## Copy of Amazon policy in order to let two environments in same account attach to codedeploy
## Beware that changes in Amazon policy will have to be merged here manually
## Arn of Amazon policy: arn:aws:iam::aws:policy/service-role/AWSCodeDeployRole
resource "aws_iam_policy" "codedeploy_service_policy" {
  name = "AWSCodeDeployRole-${var.env_name}"
  policy = <<POLICY
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "autoscaling:CompleteLifecycleAction",
        "autoscaling:DeleteLifecycleHook",
        "autoscaling:DescribeAutoScalingGroups",
        "autoscaling:DescribeLifecycleHooks",
        "autoscaling:PutLifecycleHook",
        "autoscaling:RecordLifecycleActionHeartbeat",
        "ec2:DescribeInstances",
        "ec2:DescribeInstanceStatus",
        "tag:GetTags",
        "tag:GetResources",
        "sns:Publish",
        "cloudwatch:DescribeAlarms"
      ],
      "Resource": "*"
    }
  ]
}
POLICY
}

resource "aws_iam_policy" "codedeploy_policy" {
  name = "CodeDeploy-EC2-Permissions-${var.env_name}"
  policy = <<POLICY
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Action": [
        "s3:Get*",
        "s3:List*"
      ],
      "Effect": "Allow",
      "Resource": "*"
    }
  ]
}
POLICY
}

resource "aws_iam_policy" "elasticsearch_policy" {
  name = "Elasticsearch-EC2-Permissions-${var.env_name}"
  policy = <<POLICY
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "Stmt1471595866516",
      "Action": "es:*",
      "Effect": "Allow",
      "Resource": "*"
    }
  ]
}
POLICY
}

resource "aws_iam_policy" "s3_read_write_policy" {
  name = "S3-EC2-Permissions-${var.env_name}"
  policy = <<POLICY
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Action": [
        "s3:Get*",
        "s3:List*",
        "s3:Put*"
      ],
      "Effect": "Allow",
      "Resource": "*"
    }
  ]
}
POLICY
}

resource "aws_iam_role" "nonsearch_component_service_access_role" {
  name = "NonSearchComponentServiceAccessRole-EC2-${var.env_name}"
  assume_role_policy = <<POLICY
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "",
      "Effect": "Allow",
      "Principal": {
        "Service": "ec2.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
POLICY
}

resource "aws_iam_role" "searchcomponent_without_s3_service_access_role" {
  name = "SearchComponentWithoutS3ServiceAccessRole-EC2-${var.env_name}"
  assume_role_policy = <<POLICY
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "",
      "Effect": "Allow",
      "Principal": {
        "Service": "ec2.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
POLICY
}

resource "aws_iam_role" "searchcomponent_with_s3_service_access_role" {
  name = "SearchComponentWithS3ServiceAccessRole-EC2-${var.env_name}"
  assume_role_policy = <<POLICY
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "",
      "Effect": "Allow",
      "Principal": {
        "Service": "ec2.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
POLICY
}

resource "aws_iam_policy_attachment" "codedeploy_policy_attachment" {
  name = "codedeploy_policy_attachment-${var.env_name}"
  roles = [
    "${aws_iam_role.searchcomponent_without_s3_service_access_role.name}",
    "${aws_iam_role.searchcomponent_with_s3_service_access_role.name}",
    "${aws_iam_role.nonsearch_component_service_access_role.name}"
  ]
  policy_arn = "${aws_iam_policy.codedeploy_policy.arn}"
}

resource "aws_iam_policy_attachment" "elasticsearch_policy_attachment" {
  name = "elasticsearch_policy_attachment-${var.env_name}"
  roles = [ "${aws_iam_role.searchcomponent_without_s3_service_access_role.name}",
            "${aws_iam_role.searchcomponent_with_s3_service_access_role.name}"
  ]
  policy_arn = "${aws_iam_policy.elasticsearch_policy.arn}"
}

resource "aws_iam_policy_attachment" "s3_policy_attachment" {
  name = "s3_policy_attachment-${var.env_name}"
  roles = [ "${aws_iam_role.searchcomponent_with_s3_service_access_role.name}" ]
  policy_arn = "${aws_iam_policy.s3_read_write_policy.arn}"
}

resource "aws_iam_instance_profile" "nonsearch_component_instance_profile" {
  name = "NonSearchComponent-EC2-Instance-Profile-${var.env_name}"
  roles = [ "${aws_iam_role.nonsearch_component_service_access_role.name}" ]
}

resource "aws_iam_instance_profile" "searchcomponent_without_s3_instance_profile" {
  name = "SearchComponent-Without-S3-EC2-Instance-Profile-${var.env_name}"
  roles = [ "${aws_iam_role.searchcomponent_without_s3_service_access_role.name}" ]
}

resource "aws_iam_instance_profile" "searchcomponent_with_s3_instance_profile" {
  name = "SearchComponent-With-S3-EC2-Instance-Profile-${var.env_name}"
  roles = [ "${aws_iam_role.searchcomponent_with_s3_service_access_role.name}" ]
}
