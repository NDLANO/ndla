# Explanation-frontend urls
resource "aws_route53_record" "explanation-frontend-test-A" {
  zone_id = "${aws_route53_zone.public.id}"
  name    = "explanations-frontend"
  type    = "A"
  alias {
    evaluate_target_health = false
    name = "explanations-app-test-133112103.eu-west-1.elb.amazonaws.com"
    zone_id = "Z32O12XQLNTSW2"
  }
}
