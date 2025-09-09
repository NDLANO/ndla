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
  name             = "karpenter"
  namespace        = "karpenter"
  create_namespace = true
  repository       = local.helm_repositories.karpenter.url
  chart            = "karpenter"
  version          = "1.6.2"
  wait             = false

  values = [
    <<-EOT
    replicas: 2
    dnsPolicy: Default
    settings:
      clusterName: ${local.environment.cluster_name}-new
      clusterEndpoint: ${local.environment.kubernetes_provider_info_cluster.host}
      interruptionQueue: ${local.environment.karpenter_interruption_queue}
    serviceAccount:
      annotations:
        eks.amazonaws.com/role-arn: ${local.environment.karpenter_controller_iam_role_arn}
    webhook:
      enabled: false
    EOT
  ]
}

locals {
  subnet_selectors = join("\n", [for id in local.environment.cluster_node_subnet_ids : "- id: ${id}"])
}

moved {
  from = kubectl_manifest.karpenter-node-class
  to   = kubectl_manifest.karpenter-node-class-old
}

resource "kubectl_manifest" "karpenter-node-class-old" {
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
  userData: |
    #!/bin/bash
    echo "${local.environment.worker_node_key_pair}" >> /home/ec2-user/.ssh/authorized_keys
YAML
}

resource "kubectl_manifest" "karpenter-node-class-v1" {
  depends_on = [helm_release.karpenter]
  yaml_body  = <<YAML
apiVersion: karpenter.k8s.aws/v1
kind: EC2NodeClass
metadata:
  name: node-class-v1
spec:
  amiSelectorTerms:
    - alias: al2023@v20250821
  role: karpenter-node-role-${var.env_name}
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
  userData: |
    #!/bin/bash
    echo "${local.environment.worker_node_key_pair}" >> /home/ec2-user/.ssh/authorized_keys
YAML
}

resource "kubectl_manifest" "karpenter-node-pool" {
  depends_on = [kubectl_manifest.karpenter-node-class-v1]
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
        name: node-class-v1
      expireAfter: 720h # 30 * 24h = 720h
  limits:
    cpu: "${var.max_cluster_nodes * 8}"
  disruption:
    consolidationPolicy: WhenEmptyOrUnderutilized
    consolidateAfter: 1m
YAML
}
