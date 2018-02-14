resource "aws_iam_user" "grafana" {
  count = "${var.env_name == "test" ? 1 : 0}"
  name = "grafana"
}

resource "aws_iam_user_policy"  "grafana_user_policy" {
  count = "${var.env_name == "test" ? 1 : 0}"
  name = "grafana-cloudwatch-${var.env_name}"
  user = "${aws_iam_user.grafana.name}"
  policy = <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "Stmt1482417818828",
      "Action": [
        "cloudwatch:GetMetricData",
        "cloudwatch:GetMetricStatistics",
        "cloudwatch:ListMetrics"
      ],
      "Effect": "Allow",
      "Resource": "*"
    }
  ]
}
EOF
}

resource "aws_iam_access_key" "grafana_access_keys" {
  count = "${var.env_name == "test" ? 1 : 0}"
  user = "${aws_iam_user.grafana.name}"
}

# Grant test account read-access to cloudwatch
resource "aws_iam_role" "cloudwatch" {
  count = "${var.env_name == "prod" || var.env_name == "staging" ? 1 : 0}"
  name = "cloudwatchAccess"
  assume_role_policy = <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "AWS": "arn:aws:iam::784120951859:user/grafana"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
EOF
}

resource "aws_iam_role_policy_attachment" "cloudwatch_readonly_access" {
  count = "${var.env_name == "prod" || var.env_name == "staging" ? 1 : 0}"
  role = "${aws_iam_role.cloudwatch.name}"
  policy_arn = "arn:aws:iam::aws:policy/CloudWatchReadOnlyAccess"
}

resource "aws_iam_policy" "cloudwatch_prod_access_policy" {
  count = "${var.env_name == "test" ? 1 : 0}"
  name = "prod-cloudwatch-policy"
  policy = <<EOF
{
    "Version": "2012-10-17",
    "Statement": {
        "Effect": "Allow",
        "Action": "sts:AssumeRole",
        "Resource": "arn:aws:iam::950645517739:role/cloudwatchAccess"
    }
}
EOF
}

resource "aws_iam_policy" "cloudwatch_staging_access_policy" {
  count = "${var.env_name == "test" ? 1 : 0}"
  name = "staging-cloudwatch-policy"
  policy = <<EOF
{
    "Version": "2012-10-17",
    "Statement": {
        "Effect": "Allow",
        "Action": "sts:AssumeRole",
        "Resource": "arn:aws:iam::360689109834:role/cloudwatchAccess"
    }
}
EOF
}

resource "aws_iam_user_policy_attachment" "cloudwatch_prod_access" {
  count = "${var.env_name == "test" ? 1 : 0}"
  user = "${aws_iam_user.grafana.name}"
  policy_arn = "${aws_iam_policy.cloudwatch_prod_access_policy.arn}"
}

resource "aws_iam_user_policy_attachment" "cloudwatch_staging_access" {
  count = "${var.env_name == "test" ? 1 : 0}"
  user = "${aws_iam_user.grafana.name}"
  policy_arn = "${aws_iam_policy.cloudwatch_staging_access_policy.arn}"
}

output "grafana_access_key_id" {
  value = "${element(concat(aws_iam_access_key.grafana_access_keys.*.id, list("")), 0)}"
}

output "grafana_access_key_secret" {
  value = "${element(concat(aws_iam_access_key.grafana_access_keys.*.secret, list("")), 0)}"
}
