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
  security_groups             = [ "${aws_security_group.component[count.index].id}" ]

  root_block_device {
    volume_size = "${var.root_fs_size_gb}"
  }

  lifecycle {
    create_before_destroy = true
  }
  user_data                   = "${data.template_file.instance-init.rendered}"
}

data "template_file" "instance-init" {
  template = "${file("${path.root}/${var.userdata_instance_path}")}"

  vars = {
    env = "${var.env_name}"
    component = "${var.component_name}"
  }
}

resource "aws_autoscaling_group" "instance" {
  count = "${var.poor_mans_module_count}"
  name                      = "${var.env_name}-${var.component_name}"
  launch_configuration      = "${aws_launch_configuration.instance[count.index].name}"

  lifecycle {
    create_before_destroy = true
  }

  max_size                  = "${var.autoscaling_max_size}"
  min_size                  = "${var.autoscaling_min_size}"
  health_check_grace_period = "${var.autoscaling_grace_period}"
  health_check_type         = "${var.autoscaling_health_check_function}"
  vpc_zone_identifier       = "${split(",", var.private_subnets)}"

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
  autoscaling_group_name = "${aws_autoscaling_group.instance[count.index].id}"
  elb                    = "${aws_elb.instance[count.index].id}"
}

resource "aws_autoscaling_attachment" "asg_internal_elb" {
  count = "${var.component_name == "api-gateway" ? 1 : 0}"
  autoscaling_group_name = "${aws_autoscaling_group.instance[count.index].id}"
  elb                    = "${aws_elb.api-gateway-internal[0].id}"
}

resource "aws_autoscaling_notification" "slack_autoscaling_notifier" {
  count = "${var.poor_mans_module_count}"
  group_names   = [ "${aws_autoscaling_group.instance[count.index].name}" ]

  notifications = [
    "autoscaling:EC2_INSTANCE_LAUNCH",
    "autoscaling:EC2_INSTANCE_TERMINATE",
    "autoscaling:EC2_INSTANCE_LAUNCH_ERROR",
    "autoscaling:EC2_INSTANCE_TERMINATE_ERROR",
    "autoscaling:TEST_NOTIFICATION" ]

  topic_arn     = "${var.autoscaling_notification_arn}"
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
    ssl_certificate_id = "${var.certificate_arn}"
  }

  health_check {
    healthy_threshold   = 2
    unhealthy_threshold = 4
    timeout             = 3
    target              = "${var.health_port_and_endpoint}"
    interval            = 30
  }

  security_groups             = [ "${aws_security_group.elb[count.index].id}" ]
  subnets                     = "${split(",", var.public_subnets)}"
  cross_zone_load_balancing   = true
  idle_timeout                = 400
  connection_draining         = true
  connection_draining_timeout = 400
  internal                    = false

  tags = {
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

  security_groups             = [ "${aws_security_group.elb[count.index].id}" ]
  subnets                     = "${split(",", var.private_subnets)}"
  cross_zone_load_balancing   = true
  idle_timeout                = 400
  connection_draining         = true
  connection_draining_timeout = 400
  internal                    = true

  tags = {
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
  app_name               = "${aws_codedeploy_app.instance[count.index].name}"
  service_role_arn       = "${var.codedeploy_auth_role}"

  deployment_config_name = "CodeDeployDefault.OneAtATime"
  autoscaling_groups     = [ "${aws_autoscaling_group.instance[count.index].name}" ]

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
    name                   = "${aws_elb.api-gateway-internal[0].dns_name}"
    zone_id                = "${aws_elb.api-gateway-internal[0].zone_id}"
    evaluate_target_health = true
  }
}
resource "aws_route53_record" "instance" {
  count = "${var.poor_mans_module_count}"
  zone_id = "${var.route53_public_zone_id}"
  name    = "${var.component_name}"
  type    = "A"

  alias {
    name                   = "${aws_elb.instance[count.index].dns_name}"
    zone_id                = "${aws_elb.instance[count.index].zone_id}"
    evaluate_target_health = true
  }
}

# Friendly urls
resource "aws_route53_record" "friendly" {
  count = "${length(var.friendly_url_names)}"
  zone_id = "${var.route53_public_zone_id}"
  name    = "${var.friendly_url_names[count.index]}"
  type    = "A"

  alias {
    name                   = "${aws_elb.instance[0].dns_name}"
    zone_id                = "${aws_elb.instance[0].zone_id}"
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
    name                   = "${aws_elb.instance[0].dns_name}"
    zone_id                = "${aws_elb.instance[0].zone_id}"
    evaluate_target_health = true
  }
}
