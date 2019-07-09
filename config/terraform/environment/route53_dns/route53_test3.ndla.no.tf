resource "aws_route53_zone" "test3-ndla-no" {
  name = "test3.ndla.no"
  delegation_set_id = "${var.delegation_set_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  comment = "test3.ndla.no"
  tags = {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "test3.ndla.no"
  }
}

resource "aws_route53_record" "nygiv-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "nygiv.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test3.ndla.no."]
}

resource "aws_route53_record" "vhosts-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "vhosts.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlat4vhosts03v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "fyr-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "fyr.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test3.ndla.no."]
}

resource "aws_route53_record" "solr-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "solr.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test3.ndla.no."]
}

resource "aws_route53_record" "crusher-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "crusher.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.test3.ndla.no."]
}

resource "aws_route53_record" "grep-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "grep.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test3.ndla.no."]
}

resource "aws_route53_record" "min-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "min.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test3.ndla.no."]
}

resource "aws_route53_record" "mycurriculum-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "mycurriculum.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.test3.ndla.no."]
}

resource "aws_route53_record" "cm-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cm.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlat4cm03v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "m-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "m.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.test3.ndla.no."]
}

resource "aws_route53_record" "bruk-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "bruk.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "feedback-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "feedback.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test3.ndla.no."]
}

resource "aws_route53_record" "wiki-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "wiki.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["appf.test3.ndla.no."]
}

resource "aws_route53_record" "auth-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "auth.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test3.ndla.no."]
}

resource "aws_route53_record" "cm-varnish-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cm-varnish.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.test3.ndla.no."]
}

resource "aws_route53_record" "search-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "search.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test3.ndla.no."]
}

resource "aws_route53_record" "bug-test3-ndla-no-A" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "bug.test3.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["127.0.0.224"]
}

resource "aws_route53_record" "deling-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "deling.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test3.ndla.no."]
}

resource "aws_route53_record" "relate-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "relate.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test3.ndla.no."]
}

resource "aws_route53_record" "cm-backend-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cm-backend.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.test3.ndla.no."]
}

resource "aws_route53_record" "red-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "red.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test3.ndla.no."]
}

resource "aws_route53_record" "sync-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "sync.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.test3.ndla.no."]
}

resource "aws_route53_record" "admin-topic-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "admin.topic.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.test3.ndla.no."]
}

resource "aws_route53_record" "api-topic-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "api.topic.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.test3.ndla.no."]
}

resource "aws_route53_record" "ontopia-topic-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia.topic.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.test3.ndla.no."]
}

resource "aws_route53_record" "topic-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "topic.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlat4topics03v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "ontopia-8080b-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia-8080b.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test3.ndla.no."]
}

resource "aws_route53_record" "delingfyrd7-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "delingfyrd7.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test3.ndla.no."]
}

resource "aws_route53_record" "fyrd7-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "fyrd7.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test3.ndla.no."]
}

resource "aws_route53_record" "delingd7-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "delingd7.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test3.ndla.no."]
}

resource "aws_route53_record" "topic-9080-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "topic-9080.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.test3.ndla.no."]
}

resource "aws_route53_record" "topic-8080-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "topic-8080.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.test3.ndla.no."]
}

resource "aws_route53_record" "ontopia-8080-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia-8080.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test3.ndla.no."]
}

resource "aws_route53_record" "ontopia-8050-test3-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia-8050.test3.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test3.ndla.no."]
}

resource "aws_route53_record" "test3-ndla-no-A" {
  zone_id = "${aws_route53_zone.test3-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "test3.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["127.0.0.207"]
}
