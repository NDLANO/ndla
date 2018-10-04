# Bucket for sitemaps
resource "aws_s3_bucket" "sitemaps" {
  bucket = "${var.env_name}.sitemap.ndla"
  acl = "public-read"

  policy = <<POLICY
{
    "Version": "2012-10-17",
    "Id": "S3SitemapPolicy",
    "Statement": [
        {
            "Sid": "IPAllow",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:Get*",
            "Resource": "arn:aws:s3:::${var.env_name}.sitemap.ndla/*",
            "Condition": {
                "StringLike": {
                    "aws:Referer": "ndla_proxy"
                }
            }
        },
        {
          "Sid": "AccountAllow",
          "Effect": "Allow",
          "Principal": {
            "AWS": [
              "arn:aws:iam::784120951859:root"
            ]
          },
          "Action": "s3:*",
          "Resource": [
            "arn:aws:s3:::${var.env_name}.sitemap.ndla/*"
          ]
        }
    ]
}
POLICY

  tags {
    Customer = "NDLA"
    Name = "${var.env_name}.sitemap.ndla"
  }
}

# Batch job definition
resource "aws_batch_job_definition" "sitemap" {
  depends_on = ["aws_batch_job_queue.batch-queue"]
  name = "${var.env_name}-sitemap"
  type = "container"
  container_properties = <<CONTAINER_PROPERTIES
{
  "command": ["sitemap.sh", "${var.env_name}"],
  "jobRoleArn": "${aws_iam_role.ecs_task_role.arn}",
  "image": "950645517739.dkr.ecr.eu-central-1.amazonaws.com/ndla/fetch_and_run:latest",
  "memory": 512,
  "vcpus": 1,
  "environment": [
    {
      "name": "BATCH_FILE_TYPE", "value": "zip"
    },
    {
      "name": "BATCH_FILE_S3_URL", "value": "s3://${var.env_name}.sitemap.ndla/sitemap.zip"
    },
    {
      "name": "GIT_PYTHON_REFRESH", "value": "quiet"
    },
    {
      "name": "NDLA_ENVIRONMENT", "value": "${var.env_name}"
    }
  ]
}
CONTAINER_PROPERTIES
}

# Script to generate sitemaps
resource "aws_s3_bucket_object" "object" {
  depends_on = ["aws_s3_bucket.sitemaps"]
  bucket = "${var.env_name}.sitemap.ndla"
  key    = "sitemap.zip"
  source = "../../batch/sitemap.zip"
  etag   = "${md5(file("../../batch/sitemap.zip"))}"
}

# Cloudwatch events to trigger batch jobs
resource "aws_cloudwatch_event_rule" "sitemap_rule" {
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "GenerateSitemapBatch-trigger"
  schedule_expression = "cron(0 2 ? * MON *)"
  role_arn = "${aws_iam_role.events_role.arn}"
}

resource "aws_cloudwatch_event_target" "batch" {
  count = "${var.env_name == "prod" ? 1 : 0}"
  rule      = "${aws_cloudwatch_event_rule.sitemap_rule.name}"
  target_id = "GenerateSitemap"
  arn       = "${aws_batch_job_queue.batch-queue.arn}"
  role_arn = "${aws_iam_role.events_role.arn}"
  batch_target {
    job_definition = "${aws_batch_job_definition.sitemap.name}}"
    job_name = "Sitemap-${var.env_name}"
  }
}
