resource "aws_iam_policy" "k8s_worker_s3_read_write_policy" {
  name = "k8s-worker-s3-permissions-${var.env_name}"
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

resource "aws_iam_policy_attachment" "k8s_worker_s3_policy_attachment" {
  name = "k8s_worker_s3_policy_attachment-${var.env_name}"
  roles = [ "${module.eks.worker_iam_role_name}" ]
  policy_arn = "${aws_iam_policy.k8s_worker_s3_read_write_policy.arn}"
}
