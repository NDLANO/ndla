locals {
  monitoring_zone = "eu-west-1a"
}
resource "aws_ebs_volume" "grafana_volume" {
  availability_zone = local.monitoring_zone
  size              = 20
  type              = "gp3"
  tags = {
    Name = "grafana-volume"
  }
}
resource "aws_ebs_volume" "prometheus_volume" {
  availability_zone = local.monitoring_zone
  size              = 200
  type              = "gp3"
  tags = {
    Name = "grafana-volume"
  }
}
output "grafana_volume_id" {
  value = aws_ebs_volume.grafana_volume.id
}

output "grafana_volume_availability_zone" {
  value = aws_ebs_volume.grafana_volume.availability_zone
}

output "prometheus_volume_id" {
  value = aws_ebs_volume.prometheus_volume.id
}

output "prometheus_volume_availability_zone" {
  value = aws_ebs_volume.prometheus_volume.availability_zone
}
