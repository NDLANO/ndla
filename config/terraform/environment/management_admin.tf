# Jumpserver

resource "aws_instance" "jumpserver" {
  ami                    = "${var.aws_jumpserver_ami}"
  availability_zone      = "${var.aws_availability_zone_a}"
  instance_type          = "t2.nano"
  vpc_security_group_ids = [ "${aws_security_group.jumpserver_security.id}" ]
  subnet_id              = "${aws_subnet.management.id}"
  associate_public_ip_address = true

  tags {
    Customer    = "NDLA"
    Environment = "${var.env_name}"
    Name        = "${var.env_name}.jumpserver.ndla"
  }
}

resource "aws_security_group" "jumpserver_security" {
  name        = "jumpserver_security_group"
  description = "Security rules for jumpserver"
  vpc_id      = "${aws_vpc.vpc.id}"

  # Allow inbound traffic on port 22 (SSH)
  ingress {
    protocol    = "tcp"
    from_port   = 22
    to_port     = 22
    cidr_blocks = [ "${var.knowit_cidr}" ]
  }

  # Allow outbound connections within the VPC
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = [ "${var.global_cidr}" ]
  }

  tags {
    Customer    = "NDLA"
    Environment = "${var.env_name}"
    Name        = "${var.env_name}.component_security_group.ndla"
  }
}
