module "audio-api-postgres" {
  source = "./database"

  name     = "audio-api"
  env_name = var.env_name

  subnet_ids        = module.vpc.private_subnets
  security_group_id = [aws_security_group.worker_group_sg.id]

  instance_class       = lookup(var.db_components, "audio_api_instance_type", "db.t4g.micro")
  alarms_sns_topic_arn = aws_sns_topic.alert-topic.arn
  multi_az             = var.env_name == "prod" ? true : false
}

module "audio-api-s3" {
  source = "./component_s3_bucket"

  env_name    = var.env_name
  bucket_name = "audio.2.ndla"
  versioning  = true
}

output "audio-api-s3-bucket-name" {
  value = module.audio-api-s3.bucket-name
}

module "audio_api_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = local.module_versions.eks_pod_identity

  name                 = "audio-api"
  attach_custom_policy = true

  policy_statements = [
    {
      actions = [
        "s3:ListBucket",
        "s3:GetObject",
        "s3:PutObject",
        "s3:PutObjectAcl",
        "s3:PutObjectTagging",
        "s3:DeleteObject",
        "s3:DeleteObjectVersion"
      ]
      resources = [module.audio-api-s3.bucket_arn, "${module.audio-api-s3.bucket_arn}/*"]
      effect    = "Allow"
    },
    {
      actions = [
        "transcribe:StartTranscriptionJob",
        "transcribe:GetTranscriptionJob",
        "transcribe:ListTranscriptionJobs"
      ]
      resources = ["*"]
      effect    = "Allow"
    },
    {
      actions = [
        "s3:ListBucket",
        "s3:GetObject",
        "s3:PutObject",
        "s3:DeleteObject"
      ]
      resources = [aws_s3_bucket.transcription_s3_bucket.arn, "${aws_s3_bucket.transcription_s3_bucket.arn}/*"]
      effect    = "Allow"
    }
  ]

  associations = {
    this = {
      cluster_name    = module.eks_cluster.cluster_name
      namespace       = "default"
      service_account = "audio-api"
    }
  }
}
