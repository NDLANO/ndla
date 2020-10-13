// This attempts to reschedule pods from on-demand instances to spot instances if possible
resource "helm_release" "spot-rescheduler" {
  name       = "spot-rescheduler"
  repository = local.helm_repositories.stable.url
  chart      = "k8s-spot-rescheduler"
  namespace  = "kube-system"
  version    = "0.4.4"
}

// Gracefully drain nodes when workers receive spot termination warnings
resource "helm_release" "spot-termination-handler" {
  name       = "spot-termination-handler"
  repository = local.helm_repositories.stable.url
  chart      = "k8s-spot-termination-handler"
  namespace  = "kube-system"
  version    = "1.4.9"
}

// Scale cluster nodes automatically
resource "helm_release" "cluster-autoscaler" {
  name       = "cluster-autoscaler"
  repository = local.helm_repositories.autoscaler.url
  chart      = "cluster-autoscaler-chart"
  namespace  = "kube-system"
  version    = "1.0.3"

  values = [
    file("${path.module}/cluster-autoscaler-values.yaml")
  ]

  set {
    name  = "autoDiscovery.clusterName"
    value = local.cluster_name
  }

  set {
    name  = "image.tag"
    value = "v1.17.3"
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

resource "helm_release" "metrics-server" {
  name       = "metrics-server"
  repository = local.helm_repositories.stable.url
  chart      = "metrics-server"
  version    = "2.11.2"

  set {
    name  = "args"
    value = "{--kubelet-preferred-address-types=InternalIP}" #  Wrapped in {} for making array
  }
}
