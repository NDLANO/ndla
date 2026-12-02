import {
  to = aws_s3_bucket.local_images_s3_bucket
  id = "local.images.ndla"
}

import {
  to = aws_s3_bucket.local_article_attachments_bucket
  id = local.local_article_attachments_bucket
}

import {
  to = aws_s3_bucket_cors_configuration.local_article_attachments_bucket_cors_configuration
  id = local.local_article_attachments_bucket
}

import {
  to = aws_s3_bucket.local_audio_s3_bucket
  id = "local.audio.ndla"
}

import {
  to = aws_s3_bucket.local_edlib_hub_bucket
  id = "local.h5p-hub.ndla"
}

import {
  to = aws_s3_bucket.local_edlib_ca_bucket
  id = "local.h5p-contentauthor.ndla"
}
