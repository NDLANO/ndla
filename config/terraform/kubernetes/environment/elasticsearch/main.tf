resource "aws_elasticsearch_domain" "es" {
  domain_name = "${replace(var.env_name, "_", "-")}-${var.component_name}"
  elasticsearch_version = "${var.elasticsearch_version}"

  cluster_config {
    #Elasticsearch 5.1 demands t2.small as minimum requirements, 2.3 need only t2.nano
    instance_type = "${var.instance_type}"
    instance_count = "${var.instance_count}"
  }

  ebs_options {
    ebs_enabled = true
    volume_size = "${var.volume_size}"
    volume_type = "gp2"
  }

  vpc_options {
    subnet_ids = ["${var.subnet_id}"]
    security_group_ids = ["${var.security_group_ids}"]
  }

  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Component = "${var.component_name}"
    Name = "${var.env_name}-${var.component_name}"
  }
}
