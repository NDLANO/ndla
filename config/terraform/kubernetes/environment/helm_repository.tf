locals {
  repo_secret_path = "${path.root}/../../../secrets/ndla-chartmuseum.secrets.yml"
  repo_secret_yaml = yamldecode(file(local.repo_secret_path))

  repo_username = local.repo_secret_yaml.test.BASIC_AUTH_USERNAME
  repo_password = local.repo_secret_yaml.test.BASIC_AUTH_PASSWORD

  helm_repositories = {
    stable = {
      url = "https://kubernetes-charts.storage.googleapis.com"
    }

    incubator = {
      url = "https://kubernetes-charts-incubator.storage.googleapis.com"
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

    ndla-charts = {
      url      = "https://charts.test.api.ndla.no"
      username = local.repo_username
      password = local.repo_password
    }
  }
}

