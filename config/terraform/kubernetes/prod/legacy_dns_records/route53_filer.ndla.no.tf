resource "aws_route53_zone" "filer-ndla-no" {
  name              = "filer.ndla.no"
  delegation_set_id = var.delegation_set_id
  comment           = "filer.ndla.no"
  tags = {
    Customer    = "NDLA"
    Environment = var.env_name
    Name        = "filer.ndla.no"
  }
}

resource "aws_route53_record" "wildcard-filer-ndla-no-A" {
  zone_id = aws_route53_zone.filer-ndla-no.zone_id
  name    = "*.filer.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "filer-ndla-no-A" {
  zone_id = aws_route53_zone.filer-ndla-no.zone_id
  name    = "filer.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.104"]
}
