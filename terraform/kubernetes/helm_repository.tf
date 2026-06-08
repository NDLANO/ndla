locals {
  helm_repositories = {
    stable = {
      url = "https://charts.helm.sh/stable"
    }

    incubator = {
      url = "https://charts.helm.sh/incubator"
    }

    autoscaler = {
      url = "https://kubernetes.github.io/autoscaler"
    }

    elastic = {
      url = "https://helm.elastic.co"
    }

    jetstack = {
      url = "https://charts.jetstack.io"
    }

    prometheus_community = {
      url = "https://prometheus-community.github.io/helm-charts"
    }

    eks = {
      url = "https://aws.github.io/eks-charts/"
    }

    metrics-server = {
      url = "https://kubernetes-sigs.github.io/metrics-server/"
    }

    airbyte-v2 = {
      url = "https://airbytehq.github.io/charts"
    }

    fairwinds = {
      url = "https://charts.fairwinds.com/stable"
    }

    karpenter = {
      url = "oci://public.ecr.aws/karpenter"
    }

    kong = {
      url = "https://charts.konghq.com"
    }

    kgateway = {
      url = "oci://cr.kgateway.dev/kgateway-dev/charts"
    }

    grafana_community = {
      url = "https://grafana-community.github.io/helm-charts"
    }

    opentelemetry = {
      url = "https://open-telemetry.github.io/opentelemetry-helm-charts"
    }
  }
}
