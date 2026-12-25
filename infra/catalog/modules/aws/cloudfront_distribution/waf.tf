resource "aws_wafv2_web_acl" "this" {
  provider = aws.virginia
  count    = var.enable_waf ? 1 : 0

  name  = local.name_prefix
  scope = "CLOUDFRONT"

  default_action {
    allow {}
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = local.name_prefix
    sampled_requests_enabled   = true
  }

  // Must ignore when using separate rule resources
  lifecycle {
    ignore_changes = [rule]
  }
}

resource "aws_wafv2_ip_set" "trusted" {
  provider           = aws.virginia
  count              = var.enable_waf ? 1 : 0
  name               = "${local.name_prefix}-trusted"
  scope              = "CLOUDFRONT"
  ip_address_version = "IPV4"
  addresses          = var.waf_trusted_ip_addresses
}

resource "aws_wafv2_web_acl_rule" "trusted_allow" {
  provider    = aws.virginia
  count       = var.enable_waf ? 1 : 0
  web_acl_arn = aws_wafv2_web_acl.this[0].arn

  name     = "AllowVpcNatGatewayTraffic"
  priority = 0

  action {
    allow {}
  }

  statement {
    ip_set_reference_statement {
      arn = aws_wafv2_ip_set.trusted[0].arn
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "AllowVpcNatGatewayTraffic"
    sampled_requests_enabled   = true
  }
}

data "onepassword_vault" "ndla-vault" {
  count = var.enable_waf && var.waf_allow_upptime_bot ? 1 : 0
  name  = "320-NDLA"
}

data "onepassword_item" "upptime_bot_token" {
  count = var.enable_waf && var.waf_allow_upptime_bot ? 1 : 0
  vault = data.onepassword_vault.ndla-vault[0].uuid
  title = "upptime-bot-token"
}

resource "aws_wafv2_web_acl_rule" "upptime_bot_allow" {
  provider    = aws.virginia
  count       = var.enable_waf && var.waf_allow_upptime_bot ? 1 : 0
  web_acl_arn = aws_wafv2_web_acl.this[0].arn

  name     = "AllowNdlaUpptimeBot"
  priority = 1

  action {
    allow {}
  }

  statement {
    byte_match_statement {
      field_to_match {
        single_header {
          name = "ndla-upptime-bot"
        }
      }
      positional_constraint = "EXACTLY"
      search_string         = data.onepassword_item.upptime_bot_token[0].credential

      text_transformation {
        priority = 0
        type     = "NONE"
      }
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "AllowNdlaUpptimeBot"
    sampled_requests_enabled   = true
  }
}

resource "aws_wafv2_web_acl_rule" "rate_limit" {
  provider    = aws.virginia
  count       = var.enable_waf ? 1 : 0
  web_acl_arn = aws_wafv2_web_acl.this[0].arn

  name     = "AWS-RateBasedRule-IP"
  priority = 2

  action {
    count {}
  }

  statement {
    rate_based_statement {
      limit              = var.waf_rate_limit
      aggregate_key_type = "IP"
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "RateBasedRule-IP"
    sampled_requests_enabled   = true
  }
}

resource "aws_wafv2_web_acl_rule" "ip_reputation" {
  provider    = aws.virginia
  count       = var.enable_waf ? 1 : 0
  web_acl_arn = aws_wafv2_web_acl.this[0].arn

  name     = "AWS-AWSManagedRulesAmazonIpReputationList"
  priority = 3

  override_action {
    none {}
  }

  statement {
    managed_rule_group_statement {
      name        = "AWSManagedRulesAmazonIpReputationList"
      vendor_name = "AWS"
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "AmazonIpReputationList"
    sampled_requests_enabled   = true
  }
}

resource "aws_wafv2_web_acl_rule" "known_bad_inputs" {
  provider    = aws.virginia
  count       = var.enable_waf ? 1 : 0
  web_acl_arn = aws_wafv2_web_acl.this[0].arn

  name     = "AWS-AWSManagedRulesKnownBadInputsRuleSet"
  priority = 4

  override_action {
    none {}
  }

  statement {
    managed_rule_group_statement {
      name        = "AWSManagedRulesKnownBadInputsRuleSet"
      vendor_name = "AWS"
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "KnownBadInputs"
    sampled_requests_enabled   = true
  }
}

resource "aws_wafv2_web_acl_rule" "sql_injection" {
  provider    = aws.virginia
  count       = var.enable_waf && var.waf_block_sql_injection ? 1 : 0
  web_acl_arn = aws_wafv2_web_acl.this[0].arn

  name     = "AWS-AWSManagedRulesSQLiRuleSet"
  priority = 5

  override_action {
    none {}
  }

  statement {
    managed_rule_group_statement {
      name        = "AWSManagedRulesSQLiRuleSet"
      vendor_name = "AWS"

      // A false positive on a cookie or another header would block the user from every page
      rule_action_override {
        name = "SQLi_COOKIE"

        action_to_use {
          count {}
        }
      }

      rule_action_override {
        name = "SQLiExtendedPatterns_HEADER"

        action_to_use {
          count {}
        }
      }
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "SQLi"
    sampled_requests_enabled   = true
  }
}
