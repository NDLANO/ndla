module "proxy-component" {
  source = "./component_public"

  env_name                     = var.env_name
  accesslogs_bucketname        = "${var.env_name}${var.elb_accesslogs_bucketname_suffix}"
  vpc_id                       = aws_vpc.vpc.id
  management_cidr              = var.management_cidr
  vpc_cidr                     = var.vpc_cidr
  private_subnets              = "${aws_subnet.private_a.id},${aws_subnet.private_b.id}"
  public_subnets               = "${aws_subnet.public_a.id},${aws_subnet.public_b.id}"
  route53_private_zone_id      = aws_route53_zone.private.id
  route53_public_zone_id       = aws_route53_zone.public.id
  route53_public_zone_name     = aws_route53_zone.public.name
  deployment_notification_arn  = aws_sns_topic.codedeploy_messages.arn
  autoscaling_notification_arn = aws_sns_topic.autoscaling.arn
  codedeploy_auth_role         = aws_iam_role.codedeploy_service_role.arn

  component_name                    = "proxy"
  friendly_url_names                = ["www", "stier"]
  autoscaling_health_check_function = lookup(var.health_check_override_map, "proxy", "ELB") # Opportunity to override when deploying for the first time
  system_auth_instance_profile_id   = aws_iam_instance_profile.elb_certificatemanagement_with_s3_instance_profile.id
  certificate_arn                   = element(local.cert_list, 0)

  instance_type   = var.env_name == "prod" || var.env_name == "staging" ? "t3.medium" : "t3.micro"
  root_fs_size_gb = "16"
}

# If prod, map it to root of domain as well
resource "aws_route53_record" "ndla-no-A" {
  count   = var.env_name == "prod" ? 1 : 0
  zone_id = element(module.route53_dns.ndla-no_zone_id, 0)
  name    = ""
  type    = "A"

  alias {
    name                   = module.proxy-component.elb_dns_name
    zone_id                = module.proxy-component.elb_dns_zone_id
    evaluate_target_health = true
  }
}

# Can be removed when going live
resource "aws_route53_record" "beta" {
  count   = var.env_name == "prod" ? 1 : 0
  zone_id = element(module.route53_dns.ndla-no_zone_id, 0)
  name    = "beta"
  type    = "A"

  alias {
    name                   = module.proxy-component.elb_dns_name
    zone_id                = module.proxy-component.elb_dns_zone_id
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "stier" {
  count   = var.env_name == "prod" ? 1 : 0
  zone_id = element(module.route53_dns.ndla-no_zone_id, 0)
  name    = "stier"
  type    = "A"

  alias {
    name                   = module.proxy-component.elb_dns_name
    zone_id                = module.proxy-component.elb_dns_zone_id
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "stier-TXT" {
  count   = var.env_name == "prod" ? 1 : 0
  zone_id = element(module.route53_dns.ndla-no_zone_id, 0)
  name    = "stier"
  type    = "TXT"
  ttl     = "3600"
  records = ["facebook-domain-verification=ggxzpufxg7ykmedfzbfobqq65n8p36"]
}

resource "aws_route53_record" "ndla_frontend" {
  zone_id = aws_route53_zone.public.id
  name    = "ndla-frontend"
  type    = "A"

  alias {
    name                   = module.proxy-component.elb_dns_name
    zone_id                = module.proxy-component.elb_dns_zone_id
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "learningpath-frontend" {
  zone_id = aws_route53_zone.public.id
  name    = "learningpath-frontend"
  type    = "A"

  alias {
    name                   = module.proxy-component.elb_dns_name
    zone_id                = module.proxy-component.elb_dns_zone_id
    evaluate_target_health = true
  }
}

module "proxy-autoscaling" {
  source   = "./autoscaling_ec2_scaling_rules"
  env_name = var.env_name

  component_name                  = "proxy"
  autoscaling_group_instance_name = module.proxy-component.autoscaling_group_name
  scaling_type                    = "network_in"
}

output "proxy-endpoint" {
  value = module.proxy-component.endpoint
}

