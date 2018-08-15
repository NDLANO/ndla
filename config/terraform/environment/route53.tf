resource "aws_route53_delegation_set" "main" {}

resource "aws_route53_zone" "beta_sti" {
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "beta.sti.ndla.no"
  delegation_set_id = "${aws_route53_delegation_set.main.id}"
  comment = "beta.sti.ndla.no"

  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "beta.sti.ndla.no"
  }

}

resource "aws_route53_zone" "beta" {
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "beta.ndla.no"
  delegation_set_id = "${aws_route53_delegation_set.main.id}"
  comment = "beta.ndla.no"

  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "beta.ndla.no"
  }
}

resource "aws_route53_zone" "liste" {
  count = "${var.env_name == "prod" ? 1 : 0}"
  name = "liste.ndla.no"
  delegation_set_id = "${aws_route53_delegation_set.main.id}"
  comment = "liste.ndla.no"

  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Name = "liste.ndla.no"
  }
}

# prod dns should not have env_name-prefix
resource "aws_route53_zone" "public" {
  name = "${replace("${var.env_name}.api.ndla.no", "prod.", "")}"
  delegation_set_id = "${aws_route53_delegation_set.main.id}"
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

# Module is used simply to keep the code separated
module "route53_dns" {
  source = "./route53_dns"
  delegation_set_id = "${aws_route53_delegation_set.main.id}"
  env_name = "${var.env_name}"
}
