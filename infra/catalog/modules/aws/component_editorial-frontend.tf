resource "aws_route53_record" "ed-env" {
  count   = local.create_dns_records ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].id
  name    = "ed.${local.dns_root_domain}"
  type    = "A"

  alias {
    name                   = local.ingress_domain_name
    zone_id                = local.elb_route_53_zone_ids[local.aws_region]
    evaluate_target_health = true
  }
}

locals {
  bedrock-model = "anthropic.claude-haiku-4-5-20251001-v1:0"
}

resource "aws_bedrock_inference_profile" "bedrock_inference_profile" {
  name        = "NDLA AI Claude 4.5 Haiku"
  description = "Profile for AI functionality"

  model_source {
    # Include account ID to use inference profiles
    copy_from = "arn:aws:bedrock:${var.aws_region}:${data.aws_caller_identity.current.account_id}:inference-profile/eu.${local.bedrock-model}"
  }
}

data "aws_bedrock_foundation_model_agreement_offers" "bedrock_model" {
  model_id   = local.bedrock-model
  offer_type = "PUBLIC"
}

resource "aws_bedrock_foundation_model_agreement" "bedrock_model" {
  model_id    = data.aws_bedrock_foundation_model_agreement_offers.bedrock_model.model_id
  offer_token = data.aws_bedrock_foundation_model_agreement_offers.bedrock_model.offers[0].offer_token

  lifecycle {
    ignore_changes = [offer_token]
  }
}

output "bedrock-model" {
  value = {
    model_id = aws_bedrock_inference_profile.bedrock_inference_profile.arn
  }
}

module "editorial_frontend_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = local.module_versions.eks_pod_identity

  name                 = "editorial-frontend"
  attach_custom_policy = true

  policy_statements = [
    {
      sid    = "ProvisionedThroughputModelInvocation",
      effect = "Allow",
      actions = [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      resources = concat(aws_bedrock_inference_profile.bedrock_inference_profile.models[*].model_arn, [aws_bedrock_inference_profile.bedrock_inference_profile.arn])
    },
    {
      sid    = "AllowTranscribe",
      effect = "Allow",
      actions = [
        "transcribe:StartTranscriptionJob",
        "transcribe:GetTranscriptionJob",
        "transcribe:ListTranscriptionJobs"
      ],
      resources = ["*"]
    },
    {
      sid    = "AllowTranscribeOutputBucket",
      effect = "Allow",
      actions = [
        "s3:PutObject",
        "s3:DeleteObject"
      ],
      resources = ["${aws_s3_bucket.transcription_s3_bucket.arn}/*"]
    }
  ]

  associations = {
    this = {
      cluster_name    = module.eks_cluster.cluster_name
      namespace       = "default"
      service_account = "editorial-frontend"
    }
  }
}
