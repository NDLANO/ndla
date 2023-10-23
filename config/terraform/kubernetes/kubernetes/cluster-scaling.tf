locals {
  cluster_name = "${var.env_name}-eks-cluster-new"
}

// Gracefully drain nodes when workers receive spot termination warnings
resource "helm_release" "spot-termination-handler" {
  name       = "node-termination-handler"
  repository = "oci://public.ecr.aws/aws-ec2/helm"
  chart      = "aws-node-termination-handler"
  namespace  = "kube-system"
  version    = "0.22.0"
}

// Scale cluster nodes automatically
resource "helm_release" "cluster-autoscaler" {
  name       = "cluster-autoscaler"
  repository = local.helm_repositories.autoscaler.url
  chart      = "cluster-autoscaler"
  namespace  = "kube-system"
  version    = "9.28.0"

  values = [
    file("${path.module}/cluster-autoscaler-values.yaml")
  ]

  set {
    name = "autoDiscovery.clusterName"
    #value = local.cluster_name-new
    value = local.cluster_name
  }

  set {
    name  = "image.tag"
    value = "v1.25.0"
  }

  set {
    name  = "extraArgs.expander"
    value = "priority"
  }

  set {
    name  = "extraArgs.max-node-provision-time"
    value = "5m0s"
  }
}

resource "kubernetes_config_map" "autoscaler-expander-map" {
  metadata {
    name      = "cluster-autoscaler-priority-expander"
    namespace = helm_release.cluster-autoscaler.namespace
  }
  data = {
    priorities = <<PRI
50:
  - .*main_scaling_group.*
10:
  - .*spotscalinggroup.*
PRI
  }
}

resource "helm_release" "metrics-server" {
  name       = "metrics-server"
  repository = local.helm_repositories.metrics-server.url
  chart      = "metrics-server"
  version    = "3.11.0"

  set {
    name  = "replicas"
    value = "2"
  }

  set {
    name  = "args"
    value = "{--kubelet-preferred-address-types=InternalIP}" #  Wrapped in {} for making array
  }
}
