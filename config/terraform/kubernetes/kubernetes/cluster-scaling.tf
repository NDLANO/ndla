// Gracefully drain nodes when workers receive spot termination warnings
resource "helm_release" "spot-termination-handler" {
  count      = local.aws_count
  name       = "node-termination-handler"
  repository = "oci://public.ecr.aws/aws-ec2/helm"
  chart      = "aws-node-termination-handler"
  namespace  = "kube-system"
  version    = "0.23.0"
}

resource "helm_release" "metrics-server" {
  count      = local.aws_count
  name       = "metrics-server"
  repository = local.helm_repositories.metrics-server.url
  chart      = "metrics-server"
  version    = "3.11.0"

  set = [{
    name  = "replicas"
    value = "2"
    }, {
    name  = "args"
    value = "{--kubelet-preferred-address-types=InternalIP}" #  Wrapped in {} for making array
  }]
}

locals {
  karpenter_chart_version = "1.8.4"
}

resource "helm_release" "karpenter_crd" {
  count            = local.aws_count
  name             = "karpenter-crd"
  namespace        = "karpenter"
  create_namespace = true
  repository       = local.helm_repositories.karpenter.url
  chart            = "karpenter-crd"
  version          = local.karpenter_chart_version
}

resource "helm_release" "karpenter" {
  depends_on       = [helm_release.karpenter_crd]
  count            = local.aws_count
  name             = "karpenter"
  namespace        = "karpenter"
  create_namespace = true
  repository       = local.helm_repositories.karpenter.url
  chart            = "karpenter"
  version          = local.karpenter_chart_version
  wait             = false

  values = [yamlencode({
    replicas  = 2
    dnsPolicy = "Default"
    settings = {
      clusterName       = local.environment.cluster_name
      clusterEndpoint   = local.environment.kubernetes_provider_info_cluster.host
      interruptionQueue = local.environment.karpenter_interruption_queue
    }
    controller = {
      resources = {
        requests = {
          cpu    = "0.5"
          memory = "1Gi"
        }
        limits = {
          cpu    = "0.5"
          memory = "1Gi"
        }
      }
    }
    serviceAccount = {
      annotations = {
        "eks.amazonaws.com/role-arn" = local.environment.karpenter_controller_iam_role_arn
      }
    }
    webhook = {
      enabled = false
    }
  })]
}

data "aws_ssm_parameter" "al2023_ami_version" {
  count = local.aws_count
  name  = "/aws/service/eks/optimized-ami/${local.environment.kubernetes_version}/amazon-linux-2023/x86_64/standard/recommended/release_version"
}

locals {
  ami_alias        = try(split("-", data.aws_ssm_parameter.al2023_ami_version.0.value)[1], null)
  subnet_selectors = try(join("\n", [for id in local.environment.cluster_node_subnet_ids : "- id: ${id}"]), null)
  // This is the public key of the private key called `worker_private_key` in the same directory as this file
  worker_node_public_key = "ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAAEAQC/vAXyZs9iMTYtjF50LXunA7Nlvehds1JUdRR3rd3VotqaSUXQZtBFLL0f35GaBDYVSeKqBbuktDbyh1xT0FlrRd2K4E1UEUZZ0BJ+M8f6hPPUan+SdNVMb9Oc5b/Ovv2YekgU3hDDP8aTw5Hbrlqga0hnFT0WC9AiDF/W4AvoSd18jgv13+62Wzjhp3lzTACRxjZ073uNSj3OOW91Xkhk4xs527ne1DG/XAt/OCmU1NwB+J9KmJNwZoo/ieFwFlnHb5/LO3BVh8eb+HucVd2doF0C8nwHGtW9I+c/kSmRgjLI7p97EIVNJ027hXkrd6EeRHFREtnkdgqoYoodK48k/3iydr91w2W9b37NFZqvG3g9uwwVQL3ec0I+9vBiuohnORDb1QF2A/gYYVT2NpcReuQxmrGSt0dU9PXmshxSgD5NEJoD3t2TvTQJ3LOw7mAFDCEj87szd0KWr6R4DyCTk1TpyRlY13289ANcsbGM9InZtTJpE/OxAXYILvZBlzc3TDgxNkIkb1j+10uoCdWCoBXUYC71r3G3ff9Coo+tdV3jNkY2M43ewwLO2vNPj7iksfEou3RFxnr62cOvpgHWS68eXDkfVgT5ixU+pggXRH+qFpb6uv2a0nxKEe4fIMb8AXqF+Yq2YiOADEBng66PDCqZqS4lnqrdEXk1qonQ633MISF6+Wb6tBp2R7/eYjXx8AxlC0kJ54x4xJxTbvU/0HGUXClIeNPMJljpG8+orLt8aWnV79yy9vOw/+5H6GtJBiUNOGbyZuzGGL9Mjb1WovlkHDSeynfZq2H3m2m17FK8jho0KBwUn2JRbls3jn5CKUfdqM7QrdfNnhrth8fhnjv+eUN3HplUt4Izf2n/3ZirI/C4a4oS6NJURzpPyLk1X5+rOenlOCzSgzbOmf/2NXWK0q2i1Q5HBQaM1MN+80kDQpJmdaS23sB/NM0IMqztuEwm7umtpRHGlE+DQgS9uPK3664HZAUPTWo4ralPch2bWz5zdlkRK4vxe6V2xSLbGko8QEnsJlJV5Z9YnBFA1IR1JboGI3eLvkg3ab/gPLsi7oJa1fxwiUgF0wuehjPGBE2T4t8eEljzxlBB6gZZNU/vq3RCSJtw1sub/JvFJzlEx2V15G0jRrIdrvyHFyM/bwcib7Ye8k08zsrAl1bvpPSyok2aaJg4OTWs1+lWEUFG1Ax+eZkhGk2gg3ZjO4AEw7xbja8E5tqQ12kOzbYipaQi/CCaQKBnyyldH95AZWm4uJzTLIXGcN3T4EXuJkjnzpmDUPzFZaL0ZAYgkH1HGHpJ13f7V3uiPMuj9yCrlkFtcJ4Rld0JU3FykfZT7oWSqQ1OM+Zkgcad+7kZX6+v auth@ndla.no"
  worker_node_password   = file("${path.module}/worker_node_password.txt")
}

resource "kubectl_manifest" "karpenter-node-class-v1" {
  count      = local.aws_count
  depends_on = [helm_release.karpenter]
  yaml_body = yamlencode({
    apiVersion = "karpenter.k8s.aws/v1"
    kind       = "EC2NodeClass"
    metadata = {
      name = "node-class-v1"
    }
    spec = {
      amiSelectorTerms = [{
        alias = "al2023@v${local.ami_alias}"
      }]
      role                = "karpenter-node-role-${var.env_name}"
      subnetSelectorTerms = [for id in local.environment.cluster_node_subnet_ids : { id = id }]
      securityGroupSelectorTerms = [{
        tags = {
          "karpenter.sh/discovery" = local.environment.cluster_name
        }
      }]
      metadataOptions = {
        httpPutResponseHopLimit = 2
      }
      blockDeviceMappings = [{
        deviceName = "/dev/xvda"
        ebs = {
          volumeSize          = "50Gi"
          volumeType          = "gp3"
          encrypted           = false
          deleteOnTermination = true
        }
      }]
      tags = {
        "karpenter.sh/discovery" = local.environment.cluster_name
      }
      userData = <<-EOT
        #!/bin/bash
        echo "${local.worker_node_public_key}" >> /home/ec2-user/.ssh/authorized_keys
        echo "ec2-user:${local.worker_node_password}" | chpasswd
        EOT
      kubelet = {
        systemReserved = {
          cpu    = "500m"
          memory = "1Gi"
        }
        kubeReserved = {
          cpu    = "1000m"
          memory = "1Gi"
        }
        evictionHard = {
          "memory.available"  = "500Mi"
          "nodefs.available"  = "10%"
          "nodefs.inodesFree" = "5%"
        }
      }
    }
  })

  lifecycle {
    precondition {
      condition     = length(trimspace(local.worker_node_password)) > 0
      error_message = "Worker node password cannot be empty"
    }
  }
}

resource "kubectl_manifest" "karpenter-node-pool" {
  count      = local.aws_count
  depends_on = [kubectl_manifest.karpenter-node-class-v1]
  yaml_body = yamlencode({
    apiVersion = "karpenter.sh/v1"
    kind       = "NodePool"
    metadata = {
      name = "default"
    }
    spec = {
      template = {
        spec = {
          requirements = [
            {
              key      = "kubernetes.io/arch"
              operator = "In"
              values   = ["amd64"]
            },
            {
              key      = "kubernetes.io/os"
              operator = "In"
              values   = ["linux"]
            },
            {
              key      = "karpenter.sh/capacity-type"
              operator = "In"
              values   = ["spot"]
            },
            {
              key      = "karpenter.k8s.aws/instance-family"
              operator = "In"
              values   = ["t3a", "t3", "m5a", "m5", "r5a", "r5"]
            },
            {
              key      = "karpenter.k8s.aws/instance-cpu"
              operator = "In"
              values   = ["8"]
            }
          ]
          nodeClassRef = {
            group = "karpenter.k8s.aws"
            kind  = "EC2NodeClass"
            name  = "node-class-v1"
          }
          expireAfter = "720h" // 30 * 24h = 720h
        }
      }
      limits = {
        cpu = var.max_cluster_nodes * 8
      }
      disruption = {
        consolidationPolicy = "WhenEmptyOrUnderutilized"
        consolidateAfter    = "1m"
      }
    }
  })
}
