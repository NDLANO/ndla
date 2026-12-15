resource "aws_ses_domain_identity" "domain" {
  domain = var.dns_root_domain
}

resource "aws_route53_record" "ses_verification" {
  count   = local.create_dns_records ? 1 : 0
  zone_id = data.aws_route53_zone.env-ndla-no.zone_id
  name    = "_amazonses.${var.dns_root_domain}"
  type    = "TXT"
  ttl     = 300
  records = [aws_ses_domain_identity.domain.verification_token]
}

resource "aws_ses_domain_identity_verification" "verify" {
  count  = local.create_dns_records ? 1 : 0
  domain = aws_ses_domain_identity.domain.domain

  depends_on = [aws_route53_record.ses_verification[0]]
}

resource "aws_ses_domain_dkim" "dkim" {
  count  = local.create_dns_records ? 1 : 0
  domain = aws_ses_domain_identity.domain.domain
}

resource "aws_route53_record" "dkim" {
  count   = local.create_dns_records ? 3 : 0
  zone_id = data.aws_route53_zone.env-ndla-no.zone_id
  name    = "${aws_ses_domain_dkim.dkim[0].dkim_tokens[count.index]}._domainkey.${var.dns_root_domain}"
  type    = "CNAME"
  ttl     = 300
  records = ["${aws_ses_domain_dkim.dkim[0].dkim_tokens[count.index]}.dkim.amazonses.com"]
}

resource "aws_ses_domain_mail_from" "mail_from" {
  count            = local.create_dns_records ? 1 : 0
  domain           = aws_ses_domain_identity.domain.domain
  mail_from_domain = "mail.${var.dns_root_domain}"
}

resource "aws_route53_record" "mail_from_mx" {
  count   = local.create_dns_records ? 1 : 0
  zone_id = data.aws_route53_zone.env-ndla-no.zone_id
  name    = "mail.${var.dns_root_domain}"
  type    = "MX"
  ttl     = 300
  records = ["10 feedback-smtp.eu-west-1.amazonses.com"]
}

resource "aws_route53_record" "mail_from_spf" {
  count   = local.create_dns_records ? 1 : 0
  zone_id = data.aws_route53_zone.env-ndla-no.zone_id
  name    = "mail.${var.dns_root_domain}"
  type    = "TXT"
  ttl     = 300
  records = ["v=spf1 include:amazonses.com -all"]
}

resource "aws_route53_record" "txt-dns-record" {
  count   = local.create_dns_records ? 1 : 0
  zone_id = data.aws_route53_zone.env-ndla-no.zone_id
  name    = var.dns_root_domain
  type    = "TXT"
  ttl     = "3600"
  records = [
    "google-site-verification=d9oK3HixHGsU9IMsDP_xN17PqiAMbX6xzHBqK0Mpfw0",
    "facebook-domain-verification=2eq8la02awym5oztmznyv5zvm73ciu",
    "slack-domain-verification=fFAfNYu0hA0G7Lr1G3s0UE8Nb3DuDwbAO5X09bOq",
    "v=spf1 include:amazonses.com include:_spf.google.com include:mail.zendesk.com include:_spf.sndr.no ip4:5.226.160.192/26 ip4:5.226.160.11 ip4:146.192.239.64/26 ip4:146.192.239.128/26 ip4:146.192.239.4 ~all",
  ]
}

resource "aws_route53_record" "dmarc" {
  count   = local.create_dns_records ? 1 : 0
  zone_id = data.aws_route53_zone.env-ndla-no.zone_id
  name    = "_dmarc.${var.dns_root_domain}"
  type    = "TXT"
  ttl     = 300
  records = ["v=DMARC1; p=reject; rua=mailto:hjelp+dmarc@ndla.no"]
}
