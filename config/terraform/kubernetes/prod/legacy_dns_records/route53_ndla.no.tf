resource "aws_route53_record" "zendesk-mail1-CNAME" {
  name    = "zendesk1"
  type    = "CNAME"
  zone_id = var.tld_zone_id
  ttl     = "3600"
  records = ["mail1.zendesk.com"]
}

resource "aws_route53_record" "zendesk-mail2-CNAME" {
  name    = "zendesk2"
  type    = "CNAME"
  zone_id = var.tld_zone_id
  ttl     = "3600"
  records = ["mail2.zendesk.com"]
}

resource "aws_route53_record" "zendesk-mail3-CNAME" {
  name    = "zendesk3"
  type    = "CNAME"
  zone_id = var.tld_zone_id
  ttl     = "3600"
  records = ["mail3.zendesk.com"]
}

resource "aws_route53_record" "zendesk-mail4-CNAME" {
  name    = "zendesk4"
  type    = "CNAME"
  zone_id = var.tld_zone_id
  ttl     = "3600"
  records = ["mail4.zendesk.com"]
}

resource "aws_route53_record" "zendeskverification-TXXT" {
  name    = "zendeskverification"
  type    = "TXT"
  zone_id = var.tld_zone_id
  ttl     = "3600"
  records = ["d54afe514aff4794"]
}

resource "aws_route53_record" "github-verify-TXT" {
  zone_id = var.tld_zone_id
  name    = "_github-challenge-NDLANO"
  type    = "TXT"
  ttl     = "3600"
  records = ["19cecc1276"]
}

resource "aws_route53_record" "bing-verify-CNAME" {
  zone_id = var.tld_zone_id
  name    = "56919909720d8c37e048cc198c71f7c1"
  type    = "CNAME"
  ttl     = "3600"
  records = ["verify.bing.com."]
}

resource "aws_route53_record" "blogg-ndla-no-NS" {
  zone_id = var.tld_zone_id
  name    = "blogg"
  type    = "NS"
  ttl     = "300"
  records = [
    "ns1.wordpress.com",
    "ns2.wordpress.com",
    "ns3.wordpress.com"
  ]
}

resource "aws_route53_record" "smtpapi-_domainkey-ndla-no-TXT" {
  zone_id = var.tld_zone_id
  name    = "smtpapi._domainkey.ndla.no."
  type    = "TXT"
  ttl     = "3600"
  records = ["k=rsa; t=s; p=MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQDPtW5iwpXVPiH5FzJ7Nrl8USzuY9zqqzjE0D1r04xDN6qwziDnmgcFNNfMewVKN2D1O+2J9N14hRprzByFwfQW76yojh54Xu3uSbQ3JP0A7k8o8GutRF8zbFUA8n0ZH2y0cIEjMliXY4W4LwPA7m4q0ObmvSjhd63O9d8z1XkUBwIDAQAB"]
}

resource "aws_route53_record" "google-_domainkey-ndla-no-TXT" {
  zone_id = var.tld_zone_id
  name    = "google._domainkey.ndla.no."
  type    = "TXT"
  ttl     = "3600"
  records = ["v=DKIM1; k=rsa; p=MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCk+hfjOYOxLwHKhEWGZbEo9CQOl4CBGKg+BsIC8LBWp0meR8rol1c10L12R65Ve/g1KxaVcEH40J2eMXFQRPeKx7bIIMUaDmDy3+pPHQlC53UpV97TfMln5Zy97CODI/xgA44LeZD2uItU5/MS9BcaVwEq4WXqa3/ipVb92w4noQIDAQAB"]
}

resource "aws_route53_record" "k1-_domainkey-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "k1._domainkey.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["dkim.mcsv.net."]
}

resource "aws_route53_record" "www-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "www.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndla.no."]
}

resource "aws_route53_record" "dns-2009-arkiv-ndla-no-A" {
  zone_id = var.tld_zone_id
  name    = "2009.arkiv.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "dns-2017-arkiv-ndla-no-A" {
  zone_id = var.tld_zone_id
  name    = "2017.arkiv.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "dns-2015-arkiv-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "2015.arkiv.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "dns-2014-arkiv-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "2014.arkiv.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "dns-2013-arkiv-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "2013.arkiv.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "dns-2012-arkiv-ndla-no-A" {
  zone_id = var.tld_zone_id
  name    = "2012.arkiv.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "dns-2011-arkiv-ndla-no-A" {
  zone_id = var.tld_zone_id
  name    = "2011.arkiv.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "dns-2010-arkiv-ndla-no-A" {
  zone_id = var.tld_zone_id
  name    = "2010.arkiv.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "arkiv-ndla-no-A" {
  zone_id = var.tld_zone_id
  name    = "arkiv.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "localhost-ndla-no-A" {
  zone_id = var.tld_zone_id
  name    = "localhost.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["127.0.0.1"]
}

resource "aws_route53_record" "h5p-test-ndla-no-A" {
  zone_id = var.tld_zone_id
  name    = "h5p-test"
  type    = "A"
  ttl     = "3600"
  records = ["134.90.151.149", "134.90.151.150"]
}

resource "aws_route53_record" "h5p-test-ndla-no-AAAA" {
  zone_id = var.tld_zone_id
  name    = "h5p-test"
  type    = "AAAA"
  ttl     = "3600"
  records = ["2a02:20c8:2020:1::25", "2a02:20c8:2020:1::26"]
}

resource "aws_route53_record" "wildcard-h5p-test-ndla-no-A" {
  zone_id = var.tld_zone_id
  name    = "*.h5p-test"
  type    = "A"
  ttl     = "3600"
  records = ["134.90.151.149", "134.90.151.150"]
}

resource "aws_route53_record" "wildcard-h5p-test-ndla-no-AAAA" {
  zone_id = var.tld_zone_id
  name    = "*.h5p-test"
  type    = "AAAA"
  ttl     = "3600"
  records = ["2a02:20c8:2020:1::25", "2a02:20c8:2020:1::26"]
}


resource "aws_route53_record" "h5p-staging-ndla-no-A" {
  zone_id = var.tld_zone_id
  name    = "h5p-staging"
  type    = "A"
  ttl     = "3600"
  records = ["134.90.151.149", "134.90.151.150"]
}

resource "aws_route53_record" "h5p-staging-ndla-no-AAAA" {
  zone_id = var.tld_zone_id
  name    = "h5p-staging"
  type    = "AAAA"
  ttl     = "3600"
  records = ["2a02:20c8:2020:1::25", "2a02:20c8:2020:1::26"]
}

resource "aws_route53_record" "wildcard-h5p-staging-ndla-no-A" {
  zone_id = var.tld_zone_id
  name    = "*.h5p-staging"
  type    = "A"
  ttl     = "3600"
  records = ["134.90.151.149", "134.90.151.150"]
}

resource "aws_route53_record" "wildcard-h5p-staging-ndla-no-AAAA" {
  zone_id = var.tld_zone_id
  name    = "*.h5p-staging"
  type    = "AAAA"
  ttl     = "3600"
  records = ["2a02:20c8:2020:1::25", "2a02:20c8:2020:1::26"]
}

resource "aws_route53_record" "h5p-ndla-no-A" {
  zone_id = var.tld_zone_id
  name    = "h5p"
  type    = "A"
  ttl     = "3600"
  records = ["134.90.151.149", "134.90.151.150"]
}

resource "aws_route53_record" "h5p-ndla-no-AAAA" {
  zone_id = var.tld_zone_id
  name    = "h5p"
  type    = "AAAA"
  ttl     = "3600"
  records = ["2a02:20c8:2020:1::25", "2a02:20c8:2020:1::26"]
}

resource "aws_route53_record" "wildcard-h5p-ndla-no-A" {
  zone_id = var.tld_zone_id
  name    = "*.h5p"
  type    = "A"
  ttl     = "3600"
  records = ["134.90.151.149", "134.90.151.150"]
}

resource "aws_route53_record" "wildcard-h5p-ndla-no-AAAA" {
  zone_id = var.tld_zone_id
  name    = "*.h5p"
  type    = "AAAA"
  ttl     = "3600"
  records = ["2a02:20c8:2020:1::25", "2a02:20c8:2020:1::26"]
}

resource "aws_route53_record" "fyr-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "fyr.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "bamboo-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "bamboo.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "mycurriculum-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "mycurriculum.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["revproxy-external1.cerpus.net."]
}

resource "aws_route53_record" "zeit-verify-CNAME" {
  zone_id = var.tld_zone_id
  name    = "_now"
  type    = "TXT"
  ttl     = "3600"
  records = ["QmVAZQTUQBQYaRjcMV4u1UWnsz3oodFK3NvHvQDUjmqxRL"]
}

resource "aws_route53_record" "designmanual-CNAME" {
  zone_id = var.tld_zone_id
  name    = "designmanual"
  type    = "CNAME"
  ttl     = "3600"
  records = ["alias.zeit.co"]
}

resource "aws_route53_record" "brukskvalitet-CNAME" {
  zone_id = var.tld_zone_id
  name    = "brukskvalitet"
  type    = "CNAME"
  ttl     = "3600"
  records = ["alias.zeit.co"]
}

resource "aws_route53_record" "brukskvalitetsplattform-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "brukskvalitetsplattform"
  type    = "CNAME"
  ttl     = "3600"
  records = ["alias.zeit.co"]
}

resource "aws_route53_record" "om-ndla-no-NS" {
  zone_id = var.tld_zone_id
  name    = "om"
  type    = "NS"
  ttl     = "300"
  records = [
    "ns1.wordpress.com",
    "ns2.wordpress.com",
    "ns3.wordpress.com"
  ]
}

resource "aws_route53_record" "trafikk-ndla-no-A" {
  zone_id = var.tld_zone_id
  name    = "trafikk.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "knowitapi-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "knowitapi.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndlap4knowit01v.ndlap4.ndla.no."]
}

resource "aws_route53_record" "wiki-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "wiki.ndla.no."
  type    = "CNAME"
  ttl     = "600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "auth-ndla-no-A" {
  zone_id = var.tld_zone_id
  name    = "auth.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.74"]
}

resource "aws_route53_record" "bug-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "bug.ndla.no."
  type    = "CNAME"
  ttl     = "600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "deling-ndla-no-A" {
  zone_id = var.tld_zone_id
  name    = "deling.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.83"]
}

resource "aws_route53_record" "google6bb0d0e41f284fef-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "google6bb0d0e41f284fef.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["google.com."]
}

resource "aws_route53_record" "crowd-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "crowd.ndla.no."
  type    = "CNAME"
  ttl     = "600"
  records = ["revproxy1.ndla.no."]
}

resource "aws_route53_record" "red-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "red.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["legacy-red.ndlah5p.com"]
}

resource "aws_route53_record" "static-ndla-no-A" {
  zone_id = var.tld_zone_id
  name    = "static.ndla.no."
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.104"]
}

resource "aws_route53_record" "f893fde9b029b8b43f3c45f6799d6fb7-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "f893fde9b029b8b43f3c45f6799d6fb7.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["verify.bing.com."]
}

resource "aws_route53_record" "ndla-no-TXT" {
  zone_id = var.tld_zone_id
  name    = "ndla.no."
  type    = "TXT"
  ttl     = "3600"
  records = [
    "google-site-verification=d9oK3HixHGsU9IMsDP_xN17PqiAMbX6xzHBqK0Mpfw0",
    "facebook-domain-verification=2eq8la02awym5oztmznyv5zvm73ciu",
    "v=spf1 include:_spf.google.com include:servers.mcsv.net a:bug.ndla.no ip4:5.226.160.192/26 ip4:5.226.160.11 ip4:146.192.239.64/26 ip4:146.192.239.128/26 ip4:146.192.239.4 ~all",
  ]
}

resource "aws_route53_record" "stier-TXT" {
  count   = var.env_name == "prod" ? 1 : 0
  zone_id = var.tld_zone_id
  name    = "stier"
  type    = "TXT"
  ttl     = "3600"
  records = ["facebook-domain-verification=ggxzpufxg7ykmedfzbfobqq65n8p36"]
}

resource "aws_route53_record" "ndla-no-MX" {
  zone_id = var.tld_zone_id
  name    = "ndla.no."
  type    = "MX"
  ttl     = "3600"
  records = [
    "5 ALT2.ASPMX.L.GOOGLE.COM.",
    "5 ALT1.ASPMX.L.GOOGLE.COM.",
    "10 ASPMX3.GOOGLEMAIL.COM.",
    "10 ASPMX2.GOOGLEMAIL.COM.",
    "1 ASPMX.L.GOOGLE.COM.",
  ]
}

resource "aws_route53_record" "status-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "status.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["uptime.statuscake.com"]
}

resource "aws_route53_record" "revproxy1-ndla-no-A" {
  zone_id = var.tld_zone_id
  name    = "revproxy1"
  type    = "A"
  ttl     = "3600"
  records = ["146.192.239.83"]
}

resource "aws_route53_record" "status-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "arena"
  type    = "CNAME"
  ttl     = "3600"
  records = ["arenandla.wordpress.com"]
}