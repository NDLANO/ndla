resource "aws_route53_zone" "test2-ndla-no" {
  name = "test2.ndla.no"
  delegation_set_id = "${var.delegation_set_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  comment = "test2.ndla.no"
  tags = {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "test2.ndla.no"
  }
}

resource "aws_route53_record" "nygiv-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "nygiv.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "vhosts-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "vhosts.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlat4vhosts02v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "fyr-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "fyr.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "solr-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "solr.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "crusher-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "crusher.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.test2.ndla.no."]
}

resource "aws_route53_record" "grep-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "grep.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "min-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "min.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "cm-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cm.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlat4cm02v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "m-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "m.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.test2.ndla.no."]
}

resource "aws_route53_record" "bruk-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "bruk.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "feedback-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "feedback.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "wiki-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "wiki.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["appf.test2.ndla.no."]
}

resource "aws_route53_record" "auth-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "auth.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "cm-varnish-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cm-varnish.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.test2.ndla.no."]
}

resource "aws_route53_record" "search-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "search.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "bug-test2-ndla-no-A" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "bug.test2.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["127.0.0.224"]
}

resource "aws_route53_record" "deling-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "deling.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "relate-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "relate.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "cm-backend-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cm-backend.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.test2.ndla.no."]
}

resource "aws_route53_record" "red-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "red.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "sync-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "sync.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.test2.ndla.no."]
}

resource "aws_route53_record" "admin-topic-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "admin.topic.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.test2.ndla.no."]
}

resource "aws_route53_record" "api-topic-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "api.topic.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.test2.ndla.no."]
}

resource "aws_route53_record" "ontopia-topic-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia.topic.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.test2.ndla.no."]
}

resource "aws_route53_record" "topic-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "topic.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlat4topics02v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "ontopia-8080b-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia-8080b.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "delingfyrd7-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "delingfyrd7.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "fyrd7-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "fyrd7.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "delingd7-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "delingd7.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "topic-9080-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "topic-9080.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.test2.ndla.no."]
}

resource "aws_route53_record" "topic-8080-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "topic-8080.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.test2.ndla.no."]
}

resource "aws_route53_record" "ontopia-8080-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia-8080.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "ontopia-8050-test2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia-8050.test2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test2.ndla.no."]
}

resource "aws_route53_record" "test2-ndla-no-A" {
  zone_id = "${aws_route53_zone.test2-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "test2.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["127.0.0.207"]
}
