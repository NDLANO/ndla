import {
  to = aws_route53_record.login_domain
  id = "${data.aws_route53_zone.env-ndla-no.zone_id}_login.${var.dns_root_domain}_CNAME"
}
