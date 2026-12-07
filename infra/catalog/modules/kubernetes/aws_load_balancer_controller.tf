resource "helm_release" "aws_load_balancer_controller" {
  count      = local.aws_count
  name       = "aws-load-balancer-controller"
  namespace  = "kube-system"
  repository = "https://aws.github.io/eks-charts"
  chart      = "aws-load-balancer-controller"
  version    = "3.7.1"

  values = [yamlencode({
    clusterName = local.environment.cluster_name
    region      = local.environment.aws_region
    // Pods can't reach the instance metadata service (hop limit 1), so the VPC can't be discovered
    vpcId = local.environment.vpc_id
    serviceAccount = {
      // Must match the Pod Identity association in the environment unit
      name = "aws-load-balancer-controller"
    }
    // Only take over Services that opt in through annotations, instead of every new LoadBalancer Service
    enableServiceMutatorWebhook = false
    podDisruptionBudget = {
      maxUnavailable = 1
    }
  })]
}
