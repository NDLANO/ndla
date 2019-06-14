output "arn" {
  value = "${aws_lambda_function.lambda_function.arn}"
}

output "iam_role_name" {
  value = "${aws_iam_role.iam_for_lambda.name}"
}

output "iam_role_arn" {
  value = "${aws_iam_role.iam_for_lambda.arn}"
}

output "invoke_arn" {
  value = "${aws_lambda_function.lambda_function.invoke_arn}"
}
