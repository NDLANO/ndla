# DNS record for Auth0 custom login domain
resource "aws_route53_record" "auth0_login_domain" {
  zone_id = module.test.route53_zone_id
  name    = "login"
  type    = "CNAME"
  ttl     = 300
  records = ["ndla-test-cd-nlvfe014qwsrltzn.edge.tenants.eu.auth0.com"]
}
