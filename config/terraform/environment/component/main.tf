#
# Configuration for instances created by autoscaling
#
resource "aws_launch_configuration" "instance" {
  count = "${var.resource_count}"
  name_prefix                 = "${var.env_name}-${var.component_name}-"
  image_id                    = "${var.ami_id}"
  instance_type               = "${var.instance_type}"
  enable_monitoring           = false
  associate_public_ip_address = "${var.associate_public_ip_address}"
  iam_instance_profile        = "${var.instance_profile_id}"
  security_groups             = [ "${aws_security_group.component.id}" ]

  lifecycle {
    create_before_destroy = true
  }
  user_data                   = "${data.template_file.instance-init.rendered}"
}

data "template_file" "instance-init" {
  template = "${file("${path.root}/${var.userdata_instance_path}")}"

  vars {
    env = "${var.env_name}"
  }
}

resource "aws_autoscaling_group" "instance" {
  count = "${var.resource_count}"
  name                      = "${var.env_name}-${var.component_name}"
  launch_configuration      = "${aws_launch_configuration.instance.name}"

  lifecycle {
    create_before_destroy = true
  }

  max_size                  = "${var.autoscaling_max_size}"
  min_size                  = "${var.autoscaling_min_size}"
  health_check_grace_period = "${var.autoscaling_grace_period}"
  health_check_type         = "${var.health_check_type}"
  load_balancers            = [ "${aws_elb.instance.name}" ]
  vpc_zone_identifier       = [ "${split(",", var.subnets)}" ]

  tag {
    key                 = "Customer"
    value               = "NDLA"
    propagate_at_launch = true
  }

  tag {
    key                 = "Environment"
    value               = "${var.env_name}"
    propagate_at_launch = true
  }

  tag {
    key                 = "Name"
    value               = "${var.env_name}.${var.component_name}.ndla"
    propagate_at_launch = true
  }

}

resource "aws_autoscaling_notification" "slack_autoscaling_notifier" {
  count = "${var.resource_count}"
  group_names   = [ "${aws_autoscaling_group.instance.name}" ]

  notifications = [
    "autoscaling:EC2_INSTANCE_LAUNCH",
    "autoscaling:EC2_INSTANCE_TERMINATE",
    "autoscaling:EC2_INSTANCE_LAUNCH_ERROR",
    "autoscaling:EC2_INSTANCE_TERMINATE_ERROR",
    "autoscaling:TEST_NOTIFICATION" ]

  topic_arn     = "${var.autoscaling_sns_arn}"
}

#
# ELB for autoscaling group
#
# Merk at pt må sertifikater importeres manuelt i hvert miljø (typisk test, prod og staging) hvor de skal brukes.
# Dette gjøres her: https://eu-central-1.console.aws.amazon.com/acm/home
#
data "aws_acm_certificate" "ndlano" {
  domain = "*.ndla.no"
  statuses = ["ISSUED"]
}

resource "aws_elb" "instance" {
  count = "${var.resource_count}"
  name                        = "${var.env_name}-${var.component_name}"

  access_logs {
    bucket        = "${var.accesslogs_bucketname}"
    bucket_prefix = "${var.component_name}"
    interval      = 60
  }

  # Http-trafikk rutes til port 79 for å redirigeres til https
  listener {
    instance_port     = 79
    instance_protocol = "http"
    lb_port           = 80
    lb_protocol       = "http"
  }

  listener {
    instance_port     = 8001
    instance_protocol = "http"
    lb_port           = 8001
    lb_protocol       = "http"
  }

  # Https-trafikk rutes til port 80
  listener {
    instance_port     = 80
    instance_protocol = "http"
    lb_port           = 443
    lb_protocol       = "https"
    ssl_certificate_id = "${data.aws_acm_certificate.ndlano.arn}"
  }

  health_check {
    healthy_threshold   = 2
    unhealthy_threshold = 2
    timeout             = 3
    target              = "HTTP:${var.health_port_and_endpoint}"
    interval            = 30
  }

  security_groups             = [ "${aws_security_group.elb.id}" ]
  subnets                     = [ "${split(",", var.elb_subnets)}" ]
  cross_zone_load_balancing   = true
  idle_timeout                = 400
  connection_draining         = true
  connection_draining_timeout = 400
  internal                    = "${var.internal_elb}"

  tags {
    Customer    = "NDLA"
    Environment = "${var.env_name}"
    Name        = "${var.env_name}.${var.component_name}.ndla"
  }
}

#
# Codedeploy configuration for all instances inn autoscaling group
#
resource "aws_codedeploy_app" "instance" {
  count = "${var.resource_count}"
  name = "${var.env_name}.${var.component_name}"
}

resource "aws_codedeploy_deployment_group" "instance" {
  count = "${var.resource_count}"
  deployment_group_name  = "${var.env_name}.${var.component_name}"
  app_name               = "${aws_codedeploy_app.instance.name}"
  service_role_arn       = "${var.codedeploy_service_role}"

  deployment_config_name = "CodeDeployDefault.OneAtATime"
  autoscaling_groups     = [ "${aws_autoscaling_group.instance.name}" ]

  trigger_configuration {
    trigger_events     = [ "DeploymentStart", "DeploymentSuccess", "DeploymentFailure", "DeploymentStop",
      "InstanceStart", "InstanceSuccess", "InstanceFailure" ]
    trigger_name       = "${var.component_name}-deployment"
    trigger_target_arn = "${var.deployment_sns_arn}"
  }
}

#
# Route 53 record
#
resource "aws_route53_record" "instance" {
  count = "${var.resource_count}"
  zone_id = "${var.route53_id}"
  name    = "${var.component_name}"
  type    = "A"

  alias {
    name                   = "${aws_elb.instance.dns_name}"
    zone_id                = "${aws_elb.instance.zone_id}"
    evaluate_target_health = true
  }
}
# If proxy component, maps it to root of domain as well (inspired by https://blog.gruntwork.io/terraform-tips-tricks-loops-if-statements-and-gotchas-f739bbae55f9#.nx713vro8)
resource "aws_route53_record" "root_record" {
  count = "${replace(replace(var.component_name, "proxy", "1"), "/^[^1].*/", "0")}"
  zone_id = "${var.route53_id}"
  name    = ""
  type    = "A"

  alias {
    name                   = "${aws_elb.instance.dns_name}"
    zone_id                = "${aws_elb.instance.zone_id}"
    evaluate_target_health = true
  }
}
