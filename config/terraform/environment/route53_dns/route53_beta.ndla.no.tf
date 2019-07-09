/*resource "aws_route53_zone" "beta-ndla-no" {
  name = "beta.ndla.no"
  delegation_set_id = "${var.delegation_set_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  comment = "beta.ndla.no"
  tags = {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "beta.ndla.no"
  }
}

resource "aws_route53_record" "auth-beta-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "auth.beta.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.beta.ndla.no."]
}

resource "aws_route53_record" "beta-ndla-no-A" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "beta.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["5.226.160.219"]
}

resource "aws_route53_record" "cm-backend-beta-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cm-backend.beta.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.beta.ndla.no."]
}

resource "aws_route53_record" "cm-beta-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cm.beta.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.beta.ndlap3.seria.net."]
}

resource "aws_route53_record" "deling-beta-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "deling.beta.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.beta.ndla.no."]
}

resource "aws_route53_record" "feedback-beta-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "feedback.beta.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.beta.ndla.no."]
}

resource "aws_route53_record" "fyr-beta-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "fyr.beta.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.beta.ndla.no."]
}

resource "aws_route53_record" "grep-beta-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "grep.beta.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["grep.beta.ndlap3.seria.net."]
}

resource "aws_route53_record" "m-beta-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "m.beta.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.beta.ndla.no."]
}

resource "aws_route53_record" "min-beta-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "min.beta.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.beta.ndla.no."]
}

resource "aws_route53_record" "nygiv-beta-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "nygiv.beta.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.beta.ndla.no."]
}

resource "aws_route53_record" "ontopia-8050-beta-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia-8050.beta.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.beta.ndla.no."]
}

resource "aws_route53_record" "ontopia-8080-beta-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia-8080.beta.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.beta.ndla.no."]
}

resource "aws_route53_record" "ontopia-8080b-beta-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia-8080b.beta.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.beta.ndla.no."]
}

resource "aws_route53_record" "red-beta-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "red.beta.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.beta.ndla.no."]
}

resource "aws_route53_record" "relate-beta-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "relate.beta.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.beta.ndla.no."]
}

resource "aws_route53_record" "search-beta-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "search.beta.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["search.beta.ndlap3.seria.net."]
}

resource "aws_route53_record" "sync-beta-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "sync.beta.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.beta.ndla.no."]
}

resource "aws_route53_record" "vhosts-beta-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.beta-ndla-no[0].zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "vhosts.beta.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["vhosts.beta.ndlap3.seria.net."]
}*/
