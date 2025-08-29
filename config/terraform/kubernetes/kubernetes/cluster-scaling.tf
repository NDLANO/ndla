locals {
  cluster_name = "${var.env_name}-eks-cluster-new"
}

// Gracefully drain nodes when workers receive spot termination warnings
resource "helm_release" "spot-termination-handler" {
  name       = "node-termination-handler"
  repository = "oci://public.ecr.aws/aws-ec2/helm"
  chart      = "aws-node-termination-handler"
  namespace  = "kube-system"
  version    = "0.23.0"
}

// Scale cluster nodes automatically
resource "helm_release" "cluster-autoscaler" {
  name       = "cluster-autoscaler"
  repository = local.helm_repositories.autoscaler.url
  chart      = "cluster-autoscaler"
  namespace  = "kube-system"
  version    = "9.47.0"

  values = [
    file("${path.module}/cluster-autoscaler-values.yaml")
  ]

  set {
    name = "autoDiscovery.clusterName"
    #value = local.cluster_name-new
    value = local.cluster_name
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

resource "helm_release" "karpenter" {
  name       = "karpenter"
  namespace  = "kube-system"
  repository = local.helm_repositories.karpenter.url
  chart      = "karpenter"
  version    = "1.6.2"
  wait       = false

  values = [
    <<-EOT
    replicas: 3
    nodeSelector:
      karpenter.sh/controller: 'true'
    dnsPolicy: Default
    settings:
      clusterName: ${local.environment.cluster_name}-new
      clusterEndpoint: ${local.environment.kubernetes_provider_info_cluster.host}
      interruptionQueue: ${local.environment.karpenter_interruption_queue}
    webhook:
      enabled: false
    EOT
  ]
}

locals {
  subnet_selectors = join("\n", [for id in local.environment.cluster_node_subnet_ids : "- id: ${id}"])
}

// The following EC2NodeClass spec should match the config of the managed node group in
// `config/terraform/kubernetes/environment/main.tf`
resource "kubectl_manifest" "karpenter-node-class" {
  depends_on = [helm_release.karpenter]
  yaml_body  = <<YAML
apiVersion: karpenter.k8s.aws/v1
kind: EC2NodeClass
metadata:
  name: default
spec:
  amiSelectorTerms:
    - alias: al2023@v20250821
  role: cluster-node-role-${var.env_name}
  subnetSelectorTerms:
    ${indent(4, local.subnet_selectors)}
  securityGroupSelectorTerms:
    - tags:
        karpenter.sh/discovery: ${local.cluster_name}
  metadataOptions:
    httpPutResponseHopLimit: 2
  blockDeviceMappings:
    - deviceName: /dev/xvda
      ebs:
        volumeSize: 50Gi
        volumeType: gp3
        encrypted: false
        deleteOnTermination: true
  tags:
    karpenter.sh/discovery: ${local.cluster_name}
YAML
}

resource "kubectl_manifest" "karpenter-node-pool" {
  depends_on = [kubectl_manifest.karpenter-node-class]
  yaml_body  = <<YAML
apiVersion: karpenter.sh/v1
kind: NodePool
metadata:
  name: default
spec:
  template:
    spec:
      requirements:
        - key: kubernetes.io/arch
          operator: In
          values: ["amd64"]
        - key: kubernetes.io/os
          operator: In
          values: ["linux"]
        - key: karpenter.sh/capacity-type
          operator: In
          values: ["spot"]
        - key: karpenter.k8s.aws/instance-family
          operator: In
          values: ["t3a", "t3", "m5a", "m5", "r5a", "r5"]
        - key: "karpenter.k8s.aws/instance-cpu"
          operator: In
          values: ["8"]
      nodeClassRef:
        group: karpenter.k8s.aws
        kind: EC2NodeClass
        name: default
      expireAfter: 720h # 30 * 24h = 720h
  limits:
    cpu: "${var.max_additional_cluster_nodes * 8}"
  disruption:
    consolidationPolicy: WhenEmptyOrUnderutilized
    consolidateAfter: 1m
YAML
}
