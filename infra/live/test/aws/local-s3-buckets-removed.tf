provider "aws" {
  alias               = "central_local"
  region              = "eu-central-1"
  allowed_account_ids = [var.account_id]
}

removed {
  from = aws_s3_bucket.local_images_s3_bucket
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_s3_bucket.local_article_attachments_bucket
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_s3_bucket_cors_configuration.local_article_attachments_bucket_cors_configuration
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_s3_bucket.local_audio_s3_bucket
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_s3_bucket.local_edlib_hub_bucket
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_s3_bucket.local_edlib_ca_bucket
  lifecycle {
    destroy = false
  }
}
