resource "aws_route53_zone" "test2-ndla-no" {
  name              = "test2.ndla.no"
  delegation_set_id = var.delegation_set_id
  comment           = "test2.ndla.no"
  tags = {
    Customer    = "NDLA"
    Environment = var.env_name
    Name        = "test2.ndla.no"
  }
}

resource "aws_route53_record" "nygiv-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "nygiv.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "vhosts-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "vhosts.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlat4vhosts02v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "fyr-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "fyr.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "solr-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "solr.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "crusher-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "crusher.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["cm.test2.ndla.no."]
}

resource "aws_route53_record" "grep-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "grep.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "min-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "min.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "cm-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "cm.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlat4cm02v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "m-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "m.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["cm.test2.ndla.no."]
}

resource "aws_route53_record" "bruk-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "bruk.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "feedback-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "feedback.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "wiki-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "wiki.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["appf.test2.ndla.no."]
}

resource "aws_route53_record" "auth-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "auth.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "cm-varnish-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "cm-varnish.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["cm.test2.ndla.no."]
}

resource "aws_route53_record" "search-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "search.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "bug-test2-ndla-no-A" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "bug.test2.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["127.0.0.224"]
}

resource "aws_route53_record" "deling-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "deling.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "relate-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "relate.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "cm-backend-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "cm-backend.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["cm.test2.ndla.no."]
}

resource "aws_route53_record" "red-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "red.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "sync-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "sync.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["cm.test2.ndla.no."]
}

resource "aws_route53_record" "admin-topic-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "admin.topic.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["topic.test2.ndla.no."]
}

resource "aws_route53_record" "api-topic-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "api.topic.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["topic.test2.ndla.no."]
}

resource "aws_route53_record" "ontopia-topic-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "ontopia.topic.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["topic.test2.ndla.no."]
}

resource "aws_route53_record" "topic-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "topic.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlat4topics02v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "ontopia-8080b-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "ontopia-8080b.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "delingfyrd7-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "delingfyrd7.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "fyrd7-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "fyrd7.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "delingd7-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "delingd7.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "topic-9080-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "topic-9080.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["topic.test2.ndla.no."]
}

resource "aws_route53_record" "topic-8080-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "topic-8080.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["topic.test2.ndla.no."]
}

resource "aws_route53_record" "ontopia-8080-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "ontopia-8080.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "ontopia-8050-test2-ndla-no-CNAME" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "ontopia-8050.test2.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "test2-ndla-no-A" {
  zone_id = aws_route53_zone.test2-ndla-no.zone_id
  name    = "test2.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["127.0.0.207"]
}
