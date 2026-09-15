resource "aws_iam_account_alias" "alias" {
  account_alias = "ndlastaging"
}

resource "aws_iam_user" "edlib" {
  name = "edlib"
}

resource "aws_iam_user_policy_attachment" "edlib_policy" {
  policy_arn = "arn:aws:iam::aws:policy/CloudWatchReadOnlyAccess"
  user       = aws_iam_user.edlib.name
}

resource "aws_iam_user_policy_attachment" "edlib_change_password" {
  policy_arn = "arn:aws:iam::aws:policy/IAMUserChangePassword"
  user       = aws_iam_user.edlib.name
}
