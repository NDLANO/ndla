resource "aws_route53_record" "ed-env" {
  count   = local.create_dns_records ? 1 : 0
  zone_id = aws_route53_zone.env-ndla-no[count.index].id
  name    = "ed.${local.dns_root_domain}"
  type    = "A"

  alias {
    name                   = var.ingress_domain_name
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

output "bedrock-model" {
  value = {
    model_id = aws_bedrock_inference_profile.bedrock_inference_profile.arn
  }
}

module "editorial_frontend_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = "2.7.0"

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

// TODO: Remove the IAM user after ED has migrated to use default credential provider chain (which uses Pod Identity)
resource "aws_iam_user" "bedrock-user" {
  name = "bedrock-${var.env_name}"
}

resource "aws_iam_user_policy_attachment" "bedrock-attach" {
  user       = aws_iam_user.bedrock-user.name
  policy_arn = module.editorial_frontend_pod_identity.iam_policy_arn
}

resource "aws_iam_access_key" "bedrock-credentials" {
  user = aws_iam_user.bedrock-user.name
}

output "bedrock-user" {
  value = {
    name              = aws_iam_user.bedrock-user.name
    access_key_id     = aws_iam_access_key.bedrock-credentials.id
    access_key_secret = aws_iam_access_key.bedrock-credentials.secret
  }
}
