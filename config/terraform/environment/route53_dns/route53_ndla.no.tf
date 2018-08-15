resource "aws_route53_zone" "ndla-no" {
  name = "ndla.no"
  delegation_set_id = "${var.delegation_set_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  comment = "ndla.no"
  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "ndla.no"
  }
}

resource "aws_route53_record" "ny-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ny.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["193.169.42.69"]
}

resource "aws_route53_record" "smtpapi-_domainkey-ndla-no-TXT" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "smtpapi._domainkey.ndla.no."
  type = "TXT"
  ttl = "3600"
  records = ["k=rsa; t=s; p=MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQDPtW5iwpXVPiH5FzJ7Nrl8USzuY9zqqzjE0D1r04xDN6qwziDnmgcFNNfMewVKN2D1O+2J9N14hRprzByFwfQW76yojh54Xu3uSbQ3JP0A7k8o8GutRF8zbFUA8n0ZH2y0cIEjMliXY4W4LwPA7m4q0ObmvSjhd63O9d8z1XkUBwIDAQAB"]
}

resource "aws_route53_record" "google-_domainkey-ndla-no-TXT" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "google._domainkey.ndla.no."
  type = "TXT"
  ttl = "3600"
  records = ["v=DKIM1; k=rsa; p=MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCk+hfjOYOxLwHKhEWGZbEo9CQOl4CBGKg+BsIC8LBWp0meR8rol1c10L12R65Ve/g1KxaVcEH40J2eMXFQRPeKx7bIIMUaDmDy3+pPHQlC53UpV97TfMln5Zy97CODI/xgA44LeZD2uItU5/MS9BcaVwEq4WXqa3/ipVb92w4noQIDAQAB"]
}

resource "aws_route53_record" "k1-_domainkey-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "k1._domainkey.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["dkim.mcsv.net."]
}

resource "aws_route53_record" "www-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "www.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndla.no."]
}

resource "aws_route53_record" "overflow-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "overflow.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["amazon-frontend.ndlap3.seria.net."]
}

resource "aws_route53_record" "2009-arkiv-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "2009.arkiv.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "2015-arkiv-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "2015.arkiv.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "2014-arkiv-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "2014.arkiv.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "2013-arkiv-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "2013.arkiv.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "2012-arkiv-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "2012.arkiv.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "2011-arkiv-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "2011.arkiv.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "2010-arkiv-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "2010.arkiv.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "arkiv-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "arkiv.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "nygiv-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "nygiv.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "localhost-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "localhost.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["127.0.0.1"]
}

resource "aws_route53_record" "cdntest-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cdntest.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cdn.ndla.no."]
}

resource "aws_route53_record" "bugtest-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "bugtest.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["bug.test.ndla.no."]
}

resource "aws_route53_record" "crowdtest-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "crowdtest.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["crowd.test.ndla.no."]
}

resource "aws_route53_record" "h5p-test-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "h5p-test.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["facadeapi-test-2055867592.eu-west-1.elb.amazonaws.com."]
}

resource "aws_route53_record" "tokt-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "tokt.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["transatlanticseaexpedition.wips.no."]
}

resource "aws_route53_record" "contacts-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "contacts.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ghs.google.com."]
}

resource "aws_route53_record" "kurs-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "kurs.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "docs-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "docs.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ghs.google.com."]
}

resource "aws_route53_record" "fyr-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "fyr.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "solr-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "solr.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "alerter-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "alerter.ndla.no."
  type = "A"
  ttl = "3600"
  records = [
    "146.192.239.79",
    "146.192.239.78",
  ]
}

resource "aws_route53_record" "grupper-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "grupper.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ghs.google.com."]
}

resource "aws_route53_record" "pakker-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "pakker.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "sider-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "sider.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ghs.google.com."]
}

resource "aws_route53_record" "calendar-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "calendar.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ghs.google.com."]
}

resource "aws_route53_record" "www-ftp-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "www.ftp.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["63.247.140.181"]
}

resource "aws_route53_record" "ftp-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ftp.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["63.247.140.181"]
}

resource "aws_route53_record" "grep-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "grep.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "h5p-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "h5p.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["facadeapi-prod-1664760036.eu-west-1.elb.amazonaws.com."]
}

resource "aws_route53_record" "bamboo-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "bamboo.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "svn-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "svn.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["code.ndla.no."]
}

resource "aws_route53_record" "admin-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "admin.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlap4prodadm01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "min-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "min.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "cdn-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cdn.ndla.no."
  type = "A"
  ttl = "3600"
  records = [
    "146.192.239.78",
    "146.192.239.79",
  ]
}

resource "aws_route53_record" "mycurriculum-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "mycurriculum.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "brukskvalitetsplattform-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "brukskvalitetsplattform.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["static.ndla.no."]
}

resource "aws_route53_record" "www-om-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "www.om.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["om.ndla.no."]
}

resource "aws_route53_record" "om-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "om.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["193.107.29.224"]
}

resource "aws_route53_record" "cm-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cm.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.ndlap4.ndla.no."]
}

resource "aws_route53_record" "stream-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "stream.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlap4stream01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "m-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "m.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndla.no."]
}

resource "aws_route53_record" "mail-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "mail.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ghs.google.com."]
}

resource "aws_route53_record" "bruk-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "bruk.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "trafikk-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "trafikk.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "feedback-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "feedback.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "sti-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "sti.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.74"]
}

resource "aws_route53_record" "knowitapi-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "knowitapi.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlap4knowit01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "wiki-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "wiki.ndla.no."
  type = "CNAME"
  ttl = "600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "i-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "i.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["193.107.31.149"]
}

resource "aws_route53_record" "auth-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "auth.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.74"]
}

resource "aws_route53_record" "search-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "search.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.74"]
}

resource "aws_route53_record" "bug-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "bug.ndla.no."
  type = "CNAME"
  ttl = "600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "deling-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "deling.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.83"]
}

resource "aws_route53_record" "google6bb0d0e41f284fef-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "google6bb0d0e41f284fef.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["google.com."]
}

resource "aws_route53_record" "samskrive-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "samskrive.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.83"]
}

resource "aws_route53_record" "wave-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "wave.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ghs.google.com."]
}

resource "aws_route53_record" "relate-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "relate.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "konkurranse-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "konkurranse.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["87.238.48.171"]
}

resource "aws_route53_record" "store-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "store.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "www-nettskole-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "www.nettskole.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["transatlanticseaexpedition.wips.no."]
}

resource "aws_route53_record" "nettskole-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "nettskole.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["transatlanticseaexpedition.wips.no."]
}

resource "aws_route53_record" "skole-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "skole.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "fyr-stage-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "fyr.stage.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlas4revproxy01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "solr-stage-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "solr.stage.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlas4revproxy01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "min-stage-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "min.stage.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlas4revproxy01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "mycurriculum-stage-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "mycurriculum.stage.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlas4revproxy01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "cm-stage-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cm.stage.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlas4cm01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "search-stage-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "search.stage.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlas4revproxy01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "deling-stage-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "deling.stage.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.167.102"]
}

resource "aws_route53_record" "cm-backend-stage-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cm-backend.stage.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.stage.ndla.no."]
}

resource "aws_route53_record" "red-stage-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "red.stage.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlas4revproxy01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "sync-stage-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "sync.stage.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.stage.ndla.no."]
}

resource "aws_route53_record" "admin-topic-stage-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "admin.topic.stage.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.stage.ndla.no."]
}

resource "aws_route53_record" "api-topic-stage-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "api.topic.stage.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.stage.ndla.no."]
}

resource "aws_route53_record" "topic-stage-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "topic.stage.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlas4revproxy01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "stage-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "stage.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlas4frontend01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "code-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "code.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["admin.ndla.no."]
}

resource "aws_route53_record" "crowd-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "crowd.ndla.no."
  type = "CNAME"
  ttl = "600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "frontend-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "frontend.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["frontend1.ndla.no."]
}

resource "aws_route53_record" "cm-backend-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cm-backend.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.ndla.no."]
}

resource "aws_route53_record" "bold-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "bold.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["213.167.121.44"]
}

resource "aws_route53_record" "old-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "old.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["195.225.8.22"]
}

resource "aws_route53_record" "red-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "red.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "sync-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "sync.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cm.ndla.no."]
}

resource "aws_route53_record" "static-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "static.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "admin-topic-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "admin.topic.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.ndla.no."]
}

resource "aws_route53_record" "api-topic-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "api.topic.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.ndla.no."]
}

resource "aws_route53_record" "ontopia-topic-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia.topic.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["topic.ndla.no."]
}

resource "aws_route53_record" "topic-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "topic.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "trac-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "trac.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["admin.ndla.no."]
}

resource "aws_route53_record" "cdntest-c-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cdntest-c.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cdntest.ndla.no."]
}

resource "aws_route53_record" "cdn-c-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cdn-c.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cdn.ndla.no."]
}

resource "aws_route53_record" "ontopia-8080b-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia-8080b.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "cdntest-b-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cdntest-b.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cdntest.ndla.no."]
}

resource "aws_route53_record" "cdn-b-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cdn-b.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cdn.ndla.no."]
}

resource "aws_route53_record" "www-jira-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "www.jira.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["63.247.140.181"]
}

resource "aws_route53_record" "jira-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "jira.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["63.247.140.181"]
}

resource "aws_route53_record" "xn--sk-lka-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "xn--sk-lka.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["search.ndla.no."]
}

resource "aws_route53_record" "cdntest-a-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cdntest-a.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cdntest.ndla.no."]
}

resource "aws_route53_record" "cdn-a-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "cdn-a.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["cdn.ndla.no."]
}

resource "aws_route53_record" "f893fde9b029b8b43f3c45f6799d6fb7-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "f893fde9b029b8b43f3c45f6799d6fb7.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["verify.bing.com."]
}

resource "aws_route53_record" "dns3-ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "dns3.ndla.no."
  type = "A"
  ttl = "3600"
  records = ["91.123.200.230"]
}

resource "aws_route53_record" "frontend2-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "frontend2.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["frontend2.ndlap4.ndla.no."]
}

resource "aws_route53_record" "revproxy1-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "revproxy1.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["ndlap4revproxy01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "frontend1-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "frontend1.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["frontend1.ndlap4.ndla.no."]
}

resource "aws_route53_record" "ontopia-8080-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia-8080.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "ontopia-8050-ndla-no-CNAME" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ontopia-8050.ndla.no."
  type = "CNAME"
  ttl = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "ndla-no-TXT" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ndla.no."
  type = "TXT"
  ttl = "3600"
  records = [
    "google-site-verification=3v09uCMzeipwep2jSdG-GaLrxtLfuwqzz5b9mkMtXxQ",
    "v=spf1 include:_spf.google.com include:servers.mcsv.net a:bug.ndla.no ip4:5.226.160.192/26 ip4:5.226.160.11 ip4:146.192.239.64/26 ip4:146.192.239.128/26 ip4:146.192.239.4 a:o1.email.megalytic.com ~all",
  ]
}

resource "aws_route53_record" "ndla-no-MX" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ndla.no."
  type = "MX"
  ttl = "3600"
  records = [
    "5 ALT2.ASPMX.L.GOOGLE.COM.",
    "5 ALT1.ASPMX.L.GOOGLE.COM.",
    "10 ASPMX3.GOOGLEMAIL.COM.",
    "10 ASPMX2.GOOGLEMAIL.COM.",
    "1 ASPMX.L.GOOGLE.COM.",
  ]
}

resource "aws_route53_record" "ndla-no-A" {
  zone_id = "${aws_route53_zone.ndla-no.zone_id}"
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "ndla.no."
  type = "A"
  ttl = "3600"
  records = [
    "146.192.239.79",
    "146.192.239.78",
  ]
}
