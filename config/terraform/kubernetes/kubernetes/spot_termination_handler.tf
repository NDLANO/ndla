// Gracefully drain nodes when workers receive spot termination warnings
resource "helm_release" "spot-termination-handler" {
  count      = local.aws_count
  name       = "node-termination-handler"
  repository = "oci://public.ecr.aws/aws-ec2/helm"
  chart      = "aws-node-termination-handler"
  namespace  = "kube-system"
  version    = "0.23.0"
}
