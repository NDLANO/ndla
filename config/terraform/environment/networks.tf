#
# VPC
#
resource "aws_vpc" "vpc" {
  cidr_block = "${var.vpc_cidr}"
  enable_dns_hostnames = true
  enable_dns_support = true
  tags {
    Customer    = "NDLA"
    Environment = "${var.env_name}"
    Name        = "${var.env_name}.ndla"
  }
}

resource "aws_internet_gateway" "vpc" {
  vpc_id = "${aws_vpc.vpc.id}"
  tags {
    Customer    = "NDLA"
    Environment = "${var.env_name}"
    Name        = "${var.env_name}.ndla"
  }
}

resource "aws_route_table" "public" {
  vpc_id = "${aws_vpc.vpc.id}"

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = "${aws_internet_gateway.vpc.id}"
  }
  tags {
    Customer    = "NDLA"
    Environment = "${var.env_name}"
    Name        = "${var.env_name}.public.ndla"
  }
}

resource "aws_route_table" "private" {
  vpc_id = "${aws_vpc.vpc.id}"

  route {
    cidr_block     = "0.0.0.0/0"
    nat_gateway_id = "${aws_nat_gateway.nat_gw.id}"
//    gateway_id = "${aws_internet_gateway.vpc.id}"
  }
  tags {
    Customer    = "NDLA"
    Environment = "${var.env_name}"
    Name        = "${var.env_name}.private.ndla"
  }
}

#
# NAT
#
resource "aws_nat_gateway" "nat_gw" {
  allocation_id = "${aws_eip.nat_gateway.id}"
  subnet_id     = "${aws_subnet.public_a.id}"

  depends_on    = [ "aws_internet_gateway.vpc" ]
}

resource "aws_eip" "nat_gateway" {
  vpc = true
}

#
# Management subnet
#
resource "aws_subnet" "management" {
  vpc_id            = "${aws_vpc.vpc.id}"

  cidr_block        = "${var.management_cidr}"
  availability_zone = "${var.aws_availability_zone_a}"

  tags {
    Customer    = "NDLA"
    Environment = "${var.env_name}"
    Name        = "${var.env_name}.management.ndla"
  }
}

resource "aws_route_table_association" "management" {
  subnet_id      = "${aws_subnet.management.id}"
  route_table_id = "${aws_route_table.public.id}"
}

#
# Public subnets
#
# Public subnet_a
resource "aws_subnet" "public_a" {
  vpc_id            = "${aws_vpc.vpc.id}"

  cidr_block        = "${var.public_cidr_a}"
  availability_zone = "${var.aws_availability_zone_a}"
  tags {
    Customer    = "NDLA"
    Environment = "${var.env_name}"
    Name        = "${var.env_name}.public_a.ndla"
  }
}

resource "aws_route_table_association" "public_a" {
  subnet_id      = "${aws_subnet.public_a.id}"
  route_table_id = "${aws_route_table.public.id}"
}

# Public subnet_b
resource "aws_subnet" "public_b" {
  vpc_id            = "${aws_vpc.vpc.id}"

  cidr_block        = "${var.public_cidr_b}"
  availability_zone = "${var.aws_availability_zone_b}"
  tags {
    Customer    = "NDLA"
    Environment = "${var.env_name}"
    Name        = "${var.env_name}.public_b.ndla"
  }
}

resource "aws_route_table_association" "public_b" {
  subnet_id      = "${aws_subnet.public_b.id}"
  route_table_id = "${aws_route_table.public.id}"
}

#
# Private subnets
#
# Private subnet_a
resource "aws_subnet" "private_a" {
  vpc_id            = "${aws_vpc.vpc.id}"

  cidr_block        = "${var.private_cidr_a}"
  availability_zone = "${var.aws_availability_zone_a}"
  tags {
    Customer    = "NDLA"
    Environment = "${var.env_name}"
    Name        = "${var.env_name}.private_a.ndla"
  }
}

resource "aws_route_table_association" "private_a" {
  subnet_id      = "${aws_subnet.private_a.id}"
  route_table_id = "${aws_route_table.private.id}"
}

# Private subnet_b
resource "aws_subnet" "private_b" {
  vpc_id            = "${aws_vpc.vpc.id}"

  cidr_block        = "${var.private_cidr_b}"
  availability_zone = "${var.aws_availability_zone_b}"
  tags {
    Customer    = "NDLA"
    Environment = "${var.env_name}"
    Name        = "${var.env_name}.private_b.ndla"
  }
}

resource "aws_route_table_association" "private_b" {
  subnet_id      = "${aws_subnet.private_b.id}"
  route_table_id = "${aws_route_table.private.id}"
}
