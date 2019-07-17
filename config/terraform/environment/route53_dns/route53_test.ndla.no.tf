resource "aws_route53_zone" "test-ndla-no" {
  name = "test.ndla.no"
  delegation_set_id = "${var.delegation_set_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  comment = "test.ndla.no"
  tags = {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "test.ndla.no"
  }
}

resource "aws_route53_record" "nygiv-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "nygiv.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test.ndla.no."]
}

resource "aws_route53_record" "vhosts-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "vhosts.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlat4vhosts01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "kurs-test-ndla-no-A" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "kurs.test.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.170"]
}

resource "aws_route53_record" "fyr-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "fyr.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test.ndla.no."]
}

resource "aws_route53_record" "solr-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "solr.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test.ndla.no."]
}

resource "aws_route53_record" "crusher-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "crusher.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.test.ndla.no."]
}

resource "aws_route53_record" "grep-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "grep.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test.ndla.no."]
}

resource "aws_route53_record" "mycurriculum-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "mycurriculum.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.test.ndla.no."]
}

resource "aws_route53_record" "cm-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cm.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlat4cm01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "m-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "m.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.test.ndla.no."]
}

resource "aws_route53_record" "bruk-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "bruk.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "sti-test-ndla-no-A" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "sti.test.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.170"]
}

resource "aws_route53_record" "wiki-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "wiki.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["bug.test.ndla.no."]
}

resource "aws_route53_record" "auth-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "auth.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test.ndla.no."]
}

resource "aws_route53_record" "cm-varnish-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cm-varnish.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.test.ndla.no."]
}

resource "aws_route53_record" "search-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "search.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test.ndla.no."]
}

resource "aws_route53_record" "bug-test-ndla-no-A" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "bug.test.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.141"]
}

resource "aws_route53_record" "deling-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "deling.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test.ndla.no."]
}

resource "aws_route53_record" "relate-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "relate.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test.ndla.no."]
}

resource "aws_route53_record" "crowd-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "crowd.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["bug.test.ndla.no."]
}

resource "aws_route53_record" "cm-backend-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cm-backend.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.test.ndla.no."]
}

resource "aws_route53_record" "red-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "red.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test.ndla.no."]
}

resource "aws_route53_record" "sync-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "sync.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.test.ndla.no."]
}

resource "aws_route53_record" "admin-topic-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "admin.topic.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.test.ndla.no."]
}

resource "aws_route53_record" "api-topic-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "api.topic.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.test.ndla.no."]
}

resource "aws_route53_record" "ontopia-topic-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia.topic.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.test.ndla.no."]
}

resource "aws_route53_record" "topic-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "topic.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlat4topics01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "ontopia-8080b-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia-8080b.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test.ndla.no."]
}

resource "aws_route53_record" "delingfyrd7-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "delingfyrd7.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test.ndla.no."]
}

resource "aws_route53_record" "fyrd7-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "fyrd7.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test.ndla.no."]
}

resource "aws_route53_record" "delingd7-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "delingd7.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test.ndla.no."]
}

resource "aws_route53_record" "topic-9080-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "topic-9080.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.test.ndla.no."]
}

resource "aws_route53_record" "topic-8080-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "topic-8080.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.test.ndla.no."]
}

resource "aws_route53_record" "ontopia-8080-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia-8080.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test.ndla.no."]
}

resource "aws_route53_record" "ontopia-8050-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia-8050.test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.test.ndla.no."]
}

resource "aws_route53_record" "test-ndla-no-A" {
  zone_id = "${aws_route53_zone.test-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "test.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["127.0.0.207"]
}
