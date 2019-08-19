/*# Explanation-frontend urls
resource "aws_route53_record" "explanation-frontend-staging-A" {
  zone_id = module.staging.route53_zone_id
  name    = "explanations-frontend"
  type    = "A"
  alias {
    evaluate_target_health = false
    name                   = "explanations-app-staging-258631996.eu-west-1.elb.amazonaws.com"
    zone_id                = "Z32O12XQLNTSW2" // should use module.environment. elb_route53_zone_ids instead (staging env must be configured first)
  }
}
*/

