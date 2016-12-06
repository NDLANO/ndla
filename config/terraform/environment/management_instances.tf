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
