output "host_name" {
  value = "${element(concat(aws_route53_record.instance.*.name, list("")), 0)}"
}

output "endpoint" {
  value = "${element(concat(aws_route53_record.instance.*.name, list("")), 0)}.${var.route53_public_zone_name}"
}

output "instance_security_group_id" {
  value = "${element(concat(aws_security_group.component.*.id, list("")), 0)}"
}

output "elb_security_group_id" {
  value = "${element(concat(aws_security_group.elb.*.id, list("")), 0)}"
}

output "autoscaling_group_name" {
  value = "${element(concat(aws_autoscaling_group.instance.*.name, list("")), 0)}"
}

output "elb_dns_name" {
  value = "${element(concat(aws_elb.instance.*.dns_name, list("")), 0)}"
}

output "elb_dns_zone_id" {
  value = "${element(concat(aws_elb.instance.*.zone_id, list("")), 0)}"
}
