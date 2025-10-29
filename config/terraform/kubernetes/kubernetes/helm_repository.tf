locals {
  repo_secret_path = "${path.root}/../../../../secrets/ndla-chartmuseum.secrets.yml"
  repo_secret_yaml = yamldecode(file(local.repo_secret_path))

  repo_username = local.repo_secret_yaml.test.BASIC_AUTH_USERNAME
  repo_password = local.repo_secret_yaml.test.BASIC_AUTH_PASSWORD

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

    chartmuseum = {
      url = "https://chartmuseum.github.io/charts"
    }

    ndla-charts = {
      url      = "https://charts.test.ndla.no"
      username = local.repo_username
      password = local.repo_password
    }

    eks = {
      url = "https://aws.github.io/eks-charts/"
    }

    metrics-server = {
      url = "https://kubernetes-sigs.github.io/metrics-server/"
    }

    airbyte = {
      url = "https://airbytehq.github.io/helm-charts"
    }

    airbyte-v2 = {
      url = "https://airbytehq.github.io/charts"
    }

    fairwinds = {
      url = "https://charts.fairwinds.com/stable"
    }

    ingress-nginx = {
      url = "https://kubernetes.github.io/ingress-nginx"
    }

    karpenter = {
      url = "oci://public.ecr.aws/karpenter"
    }

    kong = {
      url = "https://charts.konghq.com"
    }
  }
}
