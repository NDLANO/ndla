
resource "aws_iam_user" "arnes_billing_user" {
  name = "arne.lovold"
}

resource "aws_iam_user_policy" "billing_full_access" {
  name = "Billing_Full_Access"
  user = "${aws_iam_user.arnes_billing_user.name}"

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
