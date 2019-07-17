# Component security group
resource "aws_security_group" "component" {
  count = "${var.poor_mans_module_count}"
  name        = "${var.component_name}-security_group"
  description = "Security rules for ${var.component_name} instances"
  vpc_id      = "${var.vpc_id}"

  tags = {
    Customer    = "NDLA"
    Environment = "${var.env_name}"
    Name        = "${var.env_name}.component_security_group.ndla"
  }
}

resource "aws_security_group_rule" "component-outbound" {
  count = "${var.poor_mans_module_count}"
  type = "egress"
  from_port = 0
  to_port = 0
  protocol = "-1"

  security_group_id = "${aws_security_group.component[count.index].id}"
  cidr_blocks = ["0.0.0.0/0"]
}

resource "aws_security_group_rule" "ssh-component" {
  count = "${var.poor_mans_module_count}"
  type = "ingress"
  from_port = 22
  to_port = 22
  protocol = "tcp"

  security_group_id = "${aws_security_group.component[count.index].id}"
  cidr_blocks = [ "${var.management_cidr}" ]
}

resource "aws_security_group_rule" "docker-api-component" {
  count = "${var.poor_mans_module_count}"
  type = "ingress"
  from_port = 4243
  to_port = 4243
  protocol = "tcp"

  security_group_id = "${aws_security_group.component[count.index].id}"
  cidr_blocks = [ "${var.management_cidr}" ]
}

# Instances accepts traffic on ports 79 and 80 from the ELB, for http and https respectively
resource "aws_security_group_rule" "elb-component" {
  count = "${var.poor_mans_module_count}"
  type = "ingress"
  from_port = 79
  to_port = 80
  protocol = "tcp"

  security_group_id = "${aws_security_group.component[count.index].id}"
  source_security_group_id = "${aws_security_group.elb[count.index].id}"
}

# ELB security group
resource "aws_security_group" "elb" {
  count = "${var.poor_mans_module_count}"
  name = "${var.component_name}-elb-security_group"
  description = "Security rules for ${var.component_name} ELB"
  vpc_id = "${var.vpc_id}"

  tags = {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "${var.env_name}.elb_component_security_group.ndla"
  }
}

resource "aws_security_group_rule" "world-elb-http" {
  count = "${var.poor_mans_module_count}"
  type = "ingress"
  from_port = 80
  to_port = 80
  protocol = "tcp"

  security_group_id = "${aws_security_group.elb[count.index].id}"
  cidr_blocks = ["0.0.0.0/0"]
}

resource "aws_security_group_rule" "world-elb-https" {
  count = "${var.poor_mans_module_count}"
  type = "ingress"
  from_port = 443
  to_port = 443
  protocol = "tcp"

  security_group_id = "${aws_security_group.elb[count.index].id}"
  cidr_blocks = ["0.0.0.0/0"]
}

resource "aws_security_group_rule" "elb-outbound" {
  count = "${var.poor_mans_module_count}"
  type = "egress"
  from_port = 0
  to_port = 0
  protocol = "-1"

  security_group_id = "${aws_security_group.elb[count.index].id}"
  cidr_blocks = ["0.0.0.0/0"]
}
