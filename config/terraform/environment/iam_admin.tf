# Creates users and appropriate policies for all submitted usernames. Only in environment "test"

variable "usernames" { default = ["rst" , "kes" , "hennar", "christian.peter", "oma", "tmg", "sebjar", "jonnat", "torgeha", "gv", "capthomas", "tale"] }

resource "aws_iam_user" "users" {
  count = "${var.env_name == "test" ? length(var.usernames) : 0}"
  name = "${element(var.usernames, count.index)}"
}

resource "aws_iam_user" "arnes_billing_user" {
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "arne.lovold"
}

resource "aws_iam_user_policy" "billing_full_access" {
  count = "${var.env_name == "prod" ? 1 : 0}"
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

resource "aws_iam_group" "admin" {
  count = "${var.env_name == "test" ? 1 : 0}"
  name = "Administrators"
}

resource "aws_iam_group_membership" "admin" {
  count = "${var.env_name == "test" ? 1 : 0}"
  name = "admin"
  users = [ "${aws_iam_user.users.*.name}" ]
  group = "${aws_iam_group.admin.name}"
}

resource "aws_iam_group_policy" "prod_access" {
  count = "${var.env_name == "test" ? 1 : 0}"
  name = "AccessNDLAProd"
  group = "${aws_iam_group.admin.id}"
  policy =  <<POLICY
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
  count = "${var.env_name == "test" ? 1 : 0}"
  name = "AccessNDLAStaging"
  group = "${aws_iam_group.admin.id}"
  policy =  <<POLICY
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
  count = "${var.env_name == "test" ? 1 : 0 }"
  group = "${aws_iam_group.admin.id}"
  policy_arn = "arn:aws:iam::aws:policy/AdministratorAccess"
}