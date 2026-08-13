output "role_arn" {
  description = "ARN of the IAM role that S3 Batch Operations assumes for this copy job. Use this as --role-arn when creating the job and hand it to the source-bucket owner for their bucket policy."
  value       = aws_iam_role.batch_copy.arn
}

output "role_name" {
  description = "Name of the IAM role."
  value       = aws_iam_role.batch_copy.name
}

output "source_bucket_policy_json" {
  description = "JSON for the bucket policy that the SOURCE-bucket owner (external account) must attach to their bucket so this role can read it. This module does not (and cannot) apply it — it must be applied in the owner's account."
  value       = data.aws_iam_policy_document.source_bucket_policy_for_owner.json
}
