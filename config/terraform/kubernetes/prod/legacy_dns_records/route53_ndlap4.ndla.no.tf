resource "aws_route53_zone" "ndlap4-ndla-no" {
  name              = "ndlap4.ndla.no"
  delegation_set_id = var.delegation_set_id
  comment           = "ndlap4.ndla.no"
  tags = {
    Customer    = "NDLA"
    Environment = var.env_name
    Name        = "ndlap4.ndla.no"
  }
}

resource "aws_route53_record" "ndlap4arkiv02v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4arkiv02v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.175"]
}

resource "aws_route53_record" "ndlap4auth01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4auth01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.164"]
}

resource "aws_route53_record" "ndlap4mysql01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4mysql01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.177"]
}

resource "aws_route53_record" "ndlap4solr01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4solr01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.61"]
}

resource "aws_route53_record" "ndlap4delingnygiv01v-ndlap4-ndla-no-A" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "ndlap4delingnygiv01v.ndlap4.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["10.125.1.104"]
}

resource "aws_route53_record" "solr-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "solr.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "search-ndlap4-ndla-no-CNAME" {
  zone_id = aws_route53_zone.ndlap4-ndla-no.zone_id
  name    = "search.ndlap4.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndla.no."]
}
