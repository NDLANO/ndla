resource "aws_route53_delegation_set" "main" {
}

resource "aws_route53_zone" "public" {
  name              = local.domain_name
  delegation_set_id = aws_route53_delegation_set.main.id
  comment           = "${local.domain_name} (k8s)"

  tags = {
    Customer    = "NDLA"
    Environment = var.env_name
    Name        = local.domain_name
  }
}

