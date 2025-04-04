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

resource "aws_route53_record" "zendesk-domainkey1-CNAME" {
  zone_id = var.tld_zone_id
  name    = "zendesk1._domainkey"
  type    = "CNAME"
  ttl     = "300"
  records = ["zendesk1._domainkey.zendesk.com"]
}

resource "aws_route53_record" "zendesk-domainkey2-CNAME" {
  zone_id = var.tld_zone_id
  name    = "zendesk2._domainkey"
  type    = "CNAME"
  ttl     = "300"
  records = ["zendesk2._domainkey.zendesk.com"]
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

resource "aws_route53_record" "nyhetsbrev-CNAME" {
  zone_id = var.tld_zone_id
  name    = "nyhetsbrev"
  type    = "CNAME"
  ttl     = "300"
  records = ["dns-mx.sndr.no"]
}

resource "aws_route53_record" "domainkey-nyhetsbrev-CNAME" {
  zone_id = var.tld_zone_id
  name    = "key1._domainkey.nyhetsbrev"
  type    = "CNAME"
  ttl     = "300"
  records = ["dkim.sndr.no"]
}

resource "aws_route53_record" "dmarc-nyhetsbrev-CNAME" {
  zone_id = var.tld_zone_id
  name    = "_dmarc.nyhetsbrev"
  type    = "TXT"
  ttl     = "300"
  records = ["v=DMARC1; p=reject;"]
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

resource "aws_route53_record" "k2-_domainkey-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "k2._domainkey.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["dkim2.mcsv.net"]
}

resource "aws_route53_record" "k3-_domainkey-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "k3._domainkey.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["dkim3.mcsv.net"]
}

resource "aws_route53_record" "key1-_domainkey-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "key1._domainkey.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["dkim.sndr.no"]
}

resource "aws_route53_record" "_dmarc-TXT" {
  zone_id = var.tld_zone_id
  name    = "_dmarc"
  type    = "TXT"
  ttl     = "3600"
  records = ["v=DMARC1; p=quarantine; rua=mailto:hjelp+dmarc@ndla.no"]
}

resource "aws_route53_record" "www-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "www.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndla.no."]
}

resource "aws_route53_record" "h5p-test-ndla-no-NS" {
  zone_id = var.tld_zone_id
  name    = "h5p-test"
  type    = "NS"
  ttl     = "300"
  records = [
    "ns-1203.awsdns-22.org",
    "ns-1831.awsdns-36.co.uk",
    "ns-42.awsdns-05.com",
    "ns-631.awsdns-14.net"
  ]
}

resource "aws_route53_record" "h5p-staging-ndla-no-NS" {
  zone_id = var.tld_zone_id
  name    = "h5p-staging"
  type    = "NS"
  ttl     = "300"
  records = [
    "ns-324.awsdns-40.com",
    "ns-904.awsdns-49.net",
    "ns-1235.awsdns-26.org",
    "ns-1910.awsdns-46.co.uk",
  ]
}

resource "aws_route53_record" "h5p-ndla-no-NS" {
  zone_id = var.tld_zone_id
  name    = "h5p"
  type    = "NS"
  ttl     = "300"
  records = [
    "ns-261.awsdns-32.com",
    "ns-941.awsdns-53.net",
    "ns-1362.awsdns-42.org",
    "ns-2011.awsdns-59.co.uk"
  ]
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

resource "aws_route53_record" "google6bb0d0e41f284fef-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "google6bb0d0e41f284fef.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["google.com."]
}

resource "aws_route53_record" "red-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "red.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["legacy-red.ndlah5p.com"]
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
    "v=spf1 include:_spf.google.com include:servers.mcsv.net include:mail.zendesk.com include:_spf.sndr.no ip4:5.226.160.192/26 ip4:5.226.160.11 ip4:146.192.239.64/26 ip4:146.192.239.128/26 ip4:146.192.239.4 ~all",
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
  records = ["ndlano.github.io"]
}

resource "aws_route53_record" "support-ndla-no-CNAME" {
  zone_id = var.tld_zone_id
  name    = "support.ndla.no."
  type    = "CNAME"
  ttl     = "3600"
  records = ["ndla.zendesk.com"]
}

resource "aws_route53_record" "utforske-ndla-no-NS" {
  zone_id = var.tld_zone_id
  name    = "utforske"
  type    = "NS"
  ttl     = "3600"
  records = [
    "ns1.wordpress.com",
    "ns2.wordpress.com",
    "ns3.wordpress.com"
  ]
}

resource "aws_route53_record" "explore-ndla-no-NS" {
  zone_id = var.tld_zone_id
  name    = "explore"
  type    = "NS"
  ttl     = "3600"
  records = [
    "ns1.wordpress.com",
    "ns2.wordpress.com",
    "ns3.wordpress.com"
  ]
}
