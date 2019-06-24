variable "usernames" {
  type = "list"
  default = [
    "christian.peter",
    "sebjar",
    "jonnat",
    "torgeha",
    "gv",
    "tale",
    "ali",
    "bartek",
    "katrinewi"
  ]
}

resource "aws_iam_user" "users" {
  count = "${length(var.usernames)}"
  name = "${element(var.usernames, count.index)}"
}

resource "aws_iam_group" "admin" {
  name = "Administrators"
}

resource "aws_iam_group_membership" "admin" {
  name = "admin"
  users = [ "${aws_iam_user.users.*.name}" ]
  group = "${aws_iam_group.admin.name}"
}

resource "aws_iam_group_policy" "prod_access" {
  name = "AccessNDLAProd"
  group = "${aws_iam_group.admin.id}"
  policy = <<POLICY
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
  name = "AccessNDLAStaging"
  group = "${aws_iam_group.admin.id}"
  policy = <<POLICY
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
  group = "${aws_iam_group.admin.id}"
  policy_arn = "arn:aws:iam::aws:policy/AdministratorAccess"
}

resource "aws_iam_account_alias" "alias" {
  account_alias = "ndlano"
}
