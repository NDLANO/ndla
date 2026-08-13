# ---------------------------------------------------------------------------
# Reusable S3 Batch Operations "copy" configuration.
#
# Creates an IAM role trusted by the S3 Batch Operations service that can:
#   * read objects from a source bucket owned by an external AWS account
#   * read the Batch Operations manifest from the destination bucket
#   * write copied objects into the destination bucket
#   * write completion reports into the destination bucket
#
# This module does NOT create the destination bucket — the consuming service
# is expected to create it. It also does NOT launch the Batch Operations job
# itself; that is typically a one-shot operation triggered via AWS CLI or
# console once a manifest has been uploaded.
#
# The source bucket's owner must add a bucket policy granting this role read
# access. The exact JSON to apply is exposed via `source_bucket_policy_json`.
#
# Example invocation (e.g. from terraform/environment/component_h5p_hub.tf):
#
#   module "h5p_hub_batch_copy" {
#     source = "./s3_batch_copy"
#
#     env_name                = var.env_name
#     service_name            = "hub"
#     source_bucket_name      = "edlib-ndla-${var.env_name}-hub"
#     source_account_id       = var.edlib_account_id
#     destination_bucket_name = module.h5p_hub_bucket.bucket-name
#   }
# ---------------------------------------------------------------------------

locals {
  role_name              = "${var.env_name}-${var.service_name}-h5p-batch-copy-iam-role"
  policy_name            = "${var.env_name}-${var.service_name}-h5p-batch-copy-iam-policy"
  source_bucket_arn      = "arn:aws:s3:::${var.source_bucket_name}"
  source_objects_arn     = "${local.source_bucket_arn}/*"
  destination_bucket_arn = "arn:aws:s3:::${var.destination_bucket_name}"
}

data "aws_caller_identity" "current" {}

# ---------------------------------------------------------------------------
# Trust policy: the S3 Batch Operations service assumes this role to run jobs
# on behalf of this account. The aws:SourceAccount condition guards against
# the confused-deputy problem.
# ---------------------------------------------------------------------------

data "aws_iam_policy_document" "trust" {
  statement {
    sid     = "AllowS3BatchOperationsAssume"
    effect  = "Allow"
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["batchoperations.s3.amazonaws.com"]
    }

    condition {
      test     = "StringEquals"
      variable = "aws:SourceAccount"
      values   = [data.aws_caller_identity.current.account_id]
    }
  }
}

resource "aws_iam_role" "batch_copy" {
  name               = local.role_name
  assume_role_policy = data.aws_iam_policy_document.trust.json
}

# ---------------------------------------------------------------------------
# Permission policy attached to the role.
# ---------------------------------------------------------------------------

data "aws_iam_policy_document" "batch_copy" {
  # Read objects from the source bucket. Cross-account; the bucket owner must
  # also grant these actions to this role via a bucket policy.
  statement {
    sid    = "ReadSourceObjects"
    effect = "Allow"
    actions = [
      "s3:GetObject",
      "s3:GetObjectVersion",
      "s3:GetObjectTagging",
      "s3:GetObjectVersionTagging",
      "s3:GetObjectAcl",
    ]
    resources = [local.source_objects_arn]
  }

  statement {
    sid       = "ListSourceBucket"
    effect    = "Allow"
    actions   = ["s3:ListBucket"]
    resources = [local.source_bucket_arn]
  }

  # S3 Batch Operations calls GetBucketLocation on both buckets before starting
  # a job; without this the job creation request is rejected.
  statement {
    sid     = "GetBucketLocation"
    effect  = "Allow"
    actions = ["s3:GetBucketLocation"]
    resources = [
      local.source_bucket_arn,
      local.destination_bucket_arn,
    ]
  }

  # Read the manifest object that drives the job.
  statement {
    sid       = "ReadManifest"
    effect    = "Allow"
    actions   = ["s3:GetObject"]
    resources = ["${local.destination_bucket_arn}/inventory/*"]
  }

  # Write copied objects into the destination bucket.
  statement {
    sid    = "WriteDestinationObjects"
    effect = "Allow"
    actions = [
      "s3:PutObject",
      "s3:PutObjectAcl",
      "s3:PutObjectTagging",
      "s3:PutObjectVersionTagging",
    ]
    resources = ["${local.destination_bucket_arn}/*"]
  }

  # Write the completion report.
  statement {
    sid       = "WriteCompletionReport"
    effect    = "Allow"
    actions   = ["s3:PutObject"]
    resources = ["${local.destination_bucket_arn}/reports/*"]
  }
}

resource "aws_iam_role_policy" "batch_copy" {
  name   = local.policy_name
  role   = aws_iam_role.batch_copy.name
  policy = data.aws_iam_policy_document.batch_copy.json
}

# ---------------------------------------------------------------------------
# Bucket policy JSON that the SOURCE-bucket owner (external account) must
# attach to their bucket. Exposed as an output so it can be communicated to
# them without re-deriving it manually.
# ---------------------------------------------------------------------------

data "aws_iam_policy_document" "source_bucket_policy_for_owner" {
  statement {
    sid    = "AllowNDLABatchCopyReadObjects"
    effect = "Allow"

    principals {
      type        = "AWS"
      identifiers = [aws_iam_role.batch_copy.arn]
    }

    actions = [
      "s3:GetObject",
      "s3:GetObjectVersion",
      "s3:GetObjectTagging",
      "s3:GetObjectVersionTagging",
      "s3:GetObjectAcl",
    ]
    resources = [local.source_objects_arn]
  }

  statement {
    sid    = "AllowNDLABatchCopyListBucket"
    effect = "Allow"

    principals {
      type        = "AWS"
      identifiers = [aws_iam_role.batch_copy.arn]
    }

    actions   = ["s3:ListBucket"]
    resources = [local.source_bucket_arn]
  }
}
