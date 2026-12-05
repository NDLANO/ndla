// The edge NLB is created by the AWS Load Balancer Controller for the kgateway-edge-v2 Service in the kubernetes unit,
// so find it by the tags the controller puts on it. This fails if it doesn't exist, instead of removing every DNS record.
data "aws_lb" "edge" {
  count = var.ingress_domain_name == "" && var.lookup_ingress_domain_name ? 1 : 0

  tags = {
    "elbv2.k8s.aws/cluster" = "${var.env_name}-eks-cluster-new"
    "service.k8s.aws/stack" = "kgateway-system/kgateway-edge-v2"
  }
}

locals {
  ingress_domain_name = var.ingress_domain_name != "" ? var.ingress_domain_name : try(data.aws_lb.edge[0].dns_name, "")

  // https://docs.aws.amazon.com/general/latest/gr/elb.html
  ingress_zone_id = {
    "eu-west-1" = "Z2IFOLAFXWLO4F"
  }[var.aws_region]
}
