data "aws_caller_identity" "current" {}

locals {
  bedrock-model = "anthropic.claude-3-haiku-20240307-v1:0"
}

resource "aws_bedrock_inference_profile" "bedrock_inference_profile" {
  name        = "NDLA AI Claude 3 Haiku"
  description = "Profile for AI functionality"

  model_source {
    # Include account ID to use inference profiles
    copy_from = "arn:aws:bedrock:${var.aws_region}:${data.aws_caller_identity.current.account_id}:inference-profile/eu.${local.bedrock-model}"
  }

  tags = {
    environment = var.env_name
  }
}

output "bedrock-model" {
  value = {
    model_id = local.bedrock-model
  }
}
