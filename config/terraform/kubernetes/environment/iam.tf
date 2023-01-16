resource "aws_iam_policy" "k8s_worker_policy" {
  name   = "k8s-worker-permissions-${var.env_name}"
  policy = <<POLICY
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Action": [
        "s3:Get*",
        "s3:List*",
        "s3:Put*",
        "s3:DeleteObject*",
        "cloudwatch:Put*",
        "cloudwatch:List*",
        "logs:*",
        "cloudwatch:DescribeAlarms",
        "autoscaling:DescribeAutoScalingGroups",
        "autoscaling:DescribeAutoScalingInstances",
        "autoscaling:DescribeLaunchConfigurations",
        "autoscaling:DescribeTags",
        "autoscaling:SetDesiredCapacity",
        "autoscaling:TerminateInstanceInAutoScalingGroup",
        "ec2:*",
        "route53:GetChange",
        "route53:ChangeResourceRecordSets",
        "route53:ListHostedZonesByName"
      ],
      "Effect": "Allow",
      "Resource": "*"
    }
  ]
}
POLICY

}

resource "aws_iam_policy_attachment" "k8s_worker_policy_attachment" {
  name       = "k8s_worker_policy_attachment-${var.env_name}"
  roles      = [module.eks.worker_security_group_id, module.eks_cluster.worker_security_group_id]
  policy_arn = aws_iam_policy.k8s_worker_policy.arn
}

