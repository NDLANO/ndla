# Elasticsearch service
resource "aws_elasticsearch_domain" "es" {
  domain_name = "${var.env_name}-${var.component_name}"
  elasticsearch_version = "${var.elasticsearch_version}"

  cluster_config {
    #Elasticsearch 5.1 demands t2.small as minimum requirements, 2.3 need only t2.nano
    instance_type = "t2.small.elasticsearch"
    instance_count = "${var.instance_count}"
  }

  ebs_options {
    ebs_enabled = true
    volume_size = "${var.volume_size}"
    volume_type = "gp2"
  }

  tags {
    Customer = "NDLA"
    Environment = "${var.env_name}"
    Component = "${var.component_name}"
    Name = "elasticsearch.${var.env_name}-${var.component_name}.ndla"
  }
}

resource "aws_route53_record" "elasticsearch-dns" {
  zone_id = "${var.route53_id}"
  name    = "search-${var.component_name}"
  type    = "CNAME"

  ttl = "300"
  records = ["${aws_elasticsearch_domain.es.endpoint}"]
}