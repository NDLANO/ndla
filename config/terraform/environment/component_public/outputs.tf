output "host_name" {
  value = "${aws_route53_record.instance.name}"
}

output "endpoint" {
  value = "${aws_route53_record.instance.name}.${var.route53_public_zone_name}"
}

output "instance_security_group_id" {
  value = "${aws_security_group.component.id}"
}

output "elb_security_group_id" {
  value = "${aws_security_group.elb.id}"
}

output "autoscaling_group_name" {
  value = "${aws_autoscaling_group.instance.name}"
}

output "aws_acm_certificate_ndlano" {
  value = "${data.aws_acm_certificate.ndlano.arn}"
}

output "aws_acm_certificate_listing" {
  value = "${data.aws_acm_certificate.listing.arn}"
}
