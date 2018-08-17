#
# Configuration for instances created by autoscaling
#
resource "aws_launch_configuration" "instance" {
  count = "${var.poor_mans_module_count}"
  name_prefix                 = "${var.env_name}-${var.component_name}-"
  image_id                    = "${var.ami_id}"
  instance_type               = "${var.instance_type}"
  enable_monitoring           = false
  associate_public_ip_address = false
  iam_instance_profile        = "${var.system_auth_instance_profile_id}"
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
  count = "${var.poor_mans_module_count}"
  name                      = "${var.env_name}-${var.component_name}"
  launch_configuration      = "${aws_launch_configuration.instance.name}"

  lifecycle {
    create_before_destroy = true
  }

  max_size                  = "${var.autoscaling_max_size}"
  min_size                  = "${var.autoscaling_min_size}"
  health_check_grace_period = "${var.autoscaling_grace_period}"
  health_check_type         = "${var.autoscaling_health_check_function}"
  vpc_zone_identifier       = [ "${split(",", var.private_subnets)}" ]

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
resource "aws_autoscaling_attachment" "asg_public_elb" {
  count = "${var.poor_mans_module_count}"
  autoscaling_group_name = "${aws_autoscaling_group.instance.id}"
  elb                    = "${aws_elb.instance.id}"
}

resource "aws_autoscaling_attachment" "asg_internal_elb" {
  count = "${var.component_name == "api-gateway" ? 1 : 0}"
  autoscaling_group_name = "${aws_autoscaling_group.instance.id}"
  elb                    = "${aws_elb.api-gateway-internal.id}"
}

resource "aws_autoscaling_notification" "slack_autoscaling_notifier" {
  count = "${var.poor_mans_module_count}"
  group_names   = [ "${aws_autoscaling_group.instance.name}" ]

  notifications = [
    "autoscaling:EC2_INSTANCE_LAUNCH",
    "autoscaling:EC2_INSTANCE_TERMINATE",
    "autoscaling:EC2_INSTANCE_LAUNCH_ERROR",
    "autoscaling:EC2_INSTANCE_TERMINATE_ERROR",
    "autoscaling:TEST_NOTIFICATION" ]

  topic_arn     = "${var.autoscaling_notification_arn}"
}

#
# DNS validation of ACM certificates.
#

locals {
  lookup_variable = "${format("%s.%s", var.component_name, var.env_name)}"
  domain_list = "${compact(split(",",lookup(var.additional_domains, local.lookup_variable, "")))}" # List of additional domains
  zoneid_list = "${compact(split(",",lookup(var.additional_zoneids, local.lookup_variable, "")))}" # List of zoneids for the additional domains
  domain_to_zoneid = "${zipmap(local.domain_list, local.zoneid_list)}"
}

resource "aws_acm_certificate" "cert" {
  count = "${var.poor_mans_module_count}"
  domain_name = "${var.certificate_name}"
  subject_alternative_names = "${local.domain_list}"
  validation_method = "DNS"
}

resource "aws_route53_record" "cert_validation" {
  count = "${var.poor_mans_module_count == 0 ? 0 : length(local.domain_list) + 1}" # One record for each additional domain + one for the main domain
  name = "${lookup(aws_acm_certificate.cert.domain_validation_options[count.index], "resource_record_name")}"
  type = "${lookup(aws_acm_certificate.cert.domain_validation_options[count.index], "resource_record_type")}"

  # Look up zone_id for the domain. Default to var.route53_public_zone_id
  zone_id = "${lookup(local.domain_to_zoneid, lookup(aws_acm_certificate.cert.domain_validation_options[count.index], "domain_name"), var.route53_public_zone_id)}"
  records = ["${lookup(aws_acm_certificate.cert.domain_validation_options[count.index], "resource_record_value")}"]
  ttl = 60
}

resource "aws_acm_certificate_validation" "cert_validation" {
  count = "${var.poor_mans_module_count}"
  certificate_arn = "${aws_acm_certificate.cert.arn}"
}

#
# ELB for autoscaling group
#

resource "aws_elb" "instance" {
  count = "${var.poor_mans_module_count}"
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

  # Https-trafikk rutes til port 80
  listener {
    instance_port     = 80
    instance_protocol = "${var.forward_https == "true" ? "https" : "http" }"
    lb_port           = 443
    lb_protocol       = "https"
    ssl_certificate_id = "${aws_acm_certificate_validation.cert_validation.certificate_arn}"
  }

  health_check {
    healthy_threshold   = 2
    unhealthy_threshold = 2
    timeout             = 3
    target              = "${var.health_port_and_endpoint}"
    interval            = 30
  }

  security_groups             = [ "${aws_security_group.elb.id}" ]
  subnets                     = [ "${split(",", var.public_subnets)}" ]
  cross_zone_load_balancing   = true
  idle_timeout                = 400
  connection_draining         = true
  connection_draining_timeout = 400
  internal                    = false

  tags {
    Customer    = "NDLA"
    Environment = "${var.env_name}"
    Name        = "${var.env_name}.${var.component_name}.ndla"
  }
}

# api-documentation komponenten vår bygger dynamisk opp en liste over APIer.
# Denne listen hentes fra api-gateway sitt admin grensesnitt.  api-gateway sin ELB
# står i public subnettet og siden vi ikke har lyst til å eksponere admin-grenseenittet public har vi en
# egen intern ELB som api-documentation kan bruke
resource "aws_elb" "api-gateway-internal" {
  count = "${var.component_name == "api-gateway" ? 1 : 0}"
  name = "${var.env_name}-${var.component_name}-internal"

  access_logs {
    bucket        = "${var.accesslogs_bucketname}"
    bucket_prefix = "${var.component_name}.internal"
    interval      = 60
  }

  # Kong admin port
  listener {
    instance_port     = 8001
    instance_protocol = "http"
    lb_port           = 8001
    lb_protocol       = "http"
  }

  listener {
    instance_port     = 80
    instance_protocol = "http"
    lb_port           = 80
    lb_protocol       = "http"
  }

  health_check {
    healthy_threshold   = 2
    unhealthy_threshold = 2
    timeout             = 3
    target              = "${var.health_port_and_endpoint}"
    interval            = 30
  }

  security_groups             = [ "${aws_security_group.elb.id}" ]
  subnets                     = [ "${split(",", var.private_subnets)}" ]
  cross_zone_load_balancing   = true
  idle_timeout                = 400
  connection_draining         = true
  connection_draining_timeout = 400
  internal                    = true

  tags {
    Customer    = "NDLA"
    Environment = "${var.env_name}"
    Name        = "${var.env_name}.${var.component_name}.internal.ndla"
  }
}

#
# Codedeploy configuration for all instances inn autoscaling group
#
resource "aws_codedeploy_app" "instance" {
  count = "${var.poor_mans_module_count}"
  name = "${var.env_name}.${var.component_name}"
}

resource "aws_codedeploy_deployment_group" "instance" {
  count = "${var.poor_mans_module_count}"
  deployment_group_name  = "${var.env_name}.${var.component_name}"
  app_name               = "${aws_codedeploy_app.instance.name}"
  service_role_arn       = "${var.codedeploy_auth_role}"

  deployment_config_name = "CodeDeployDefault.OneAtATime"
  autoscaling_groups     = [ "${aws_autoscaling_group.instance.name}" ]

  trigger_configuration {
    trigger_events     = [ "DeploymentStart", "DeploymentSuccess", "DeploymentFailure", "DeploymentStop",
      "InstanceStart", "InstanceSuccess", "InstanceFailure" ]
    trigger_name       = "${var.component_name}-deployment"
    trigger_target_arn = "${var.deployment_notification_arn}"
  }
}

#
# Route 53 records
#

# api-documentation komponenten vår bygger dynamisk opp en liste over APIer.
# Den kontakter api-gateway basert på et internt domenenavn.
# Denne setter opp et internt domene som peker på den interne ELBen til api-gateway
resource "aws_route53_record" "instance-internal" {
  count = "${var.component_name == "api-gateway" ? 1 : 0}"
  zone_id = "${var.route53_private_zone_id}"
  name    = "${var.component_name}"
  type    = "A"

  alias {
    name                   = "${aws_elb.api-gateway-internal.dns_name}"
    zone_id                = "${aws_elb.api-gateway-internal.zone_id}"
    evaluate_target_health = true
  }
}
resource "aws_route53_record" "instance" {
  count = "${var.poor_mans_module_count}"
  zone_id = "${var.route53_public_zone_id}"
  name    = "${var.component_name}"
  type    = "A"

  alias {
    name                   = "${aws_elb.instance.dns_name}"
    zone_id                = "${aws_elb.instance.zone_id}"
    evaluate_target_health = true
  }
}

# Friendly urls
resource "aws_route53_record" "friendly" {
  count = "${var.poor_mans_module_count}"
  zone_id = "${var.route53_public_zone_id}"
  name    = "${var.route53_public_url_name}"
  type    = "A"

  alias {
    name                   = "${aws_elb.instance.dns_name}"
    zone_id                = "${aws_elb.instance.zone_id}"
    evaluate_target_health = true
  }
}

# If proxy component, maps it to root of domain as well
resource "aws_route53_record" "root_record" {
  count = "${var.component_name == "api-gateway" ? 1 : 0}"
  zone_id = "${var.route53_public_zone_id}"
  name    = "${replace("${var.env_name}.api.ndla.no", "prod.", "")}"
  type    = "A"

  alias {
    name                   = "${aws_elb.instance.dns_name}"
    zone_id                = "${aws_elb.instance.zone_id}"
    evaluate_target_health = true
  }
}
