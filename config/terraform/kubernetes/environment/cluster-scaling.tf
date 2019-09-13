// This attempts to reschedule pods from on-demand instances to spot instances if possible
resource "helm_release" "spot-rescheduler" {
  name       = "spot-rescheduler"
  repository = data.helm_repository.stable.metadata.0.name
  chart      = "k8s-spot-rescheduler"
  namespace  = "kube-system"
  version    = "0.4.2"
}

// Gracefully drain nodes when workers recieve spot termination warnings
resource "helm_release" "spot-termination-handler" {
  name       = "spot-termination-handler"
  repository = data.helm_repository.stable.metadata.0.name
  chart      = "k8s-spot-termination-handler"
  namespace  = "kube-system"
  version    = "1.4.3"
}

// Scale cluster nodes automatically
resource "helm_release" "cluster-autoscaler" {
  name       = "cluster-autoscaler"
  repository = data.helm_repository.stable.metadata.0.name
  chart      = "cluster-autoscaler"
  namespace  = "kube-system"
  version    = "3.2.0"

  values = [
    file("${path.module}/cluster-autoscaler-values.yaml")
  ]

  set {
    name  = "autoDiscovery.clusterName"
    value = local.cluster_name
  }

  set {
    name  = "image.tag"
    value = "v1.16.0"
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
  - .*spotscalinggroup.*
10:
  - .*ondemandscalinggroup.*
PRI
  }
}
