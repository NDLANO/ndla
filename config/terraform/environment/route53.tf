# prod dns should not have env_name-prefix
resource "aws_route53_zone" "public" {
  name = "${replace("${var.env_name}.api.ndla.no", "prod.", "")}"
  comment = "${var.env_name}.api.ndla.no"

  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "${var.env_name}.api.ndla.no"
  }
}

resource "aws_route53_zone" "private" {
  name   = "ndla-local"
  vpc_id = "${aws_vpc.vpc.id}"
  comment = "${var.env_name}.local"

  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "${var.env_name}.local"
  }
}

output "public_dns_name" {
  value = "${aws_route53_zone.public.name}"
}

output "public_nameservers" {
  value = "${aws_route53_zone.public.name_servers}"
}

