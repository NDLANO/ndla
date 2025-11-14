
provider "helm" {
  kubernetes = {
    host                   = local.environment.kubernetes_provider_info_cluster.host
    cluster_ca_certificate = local.environment.kubernetes_provider_info_cluster.cluster_ca_certificate

    exec = {
      api_version = "client.authentication.k8s.io/v1beta1"
      args        = ["--region", "eu-west-1", "eks", "get-token", "--cluster-name", "${local.env_name}-eks-cluster-new"]
      command     = "aws"
    }
  }
}

provider "kubernetes" {
  host                   = local.environment.kubernetes_provider_info_cluster.host
  cluster_ca_certificate = local.environment.kubernetes_provider_info_cluster.cluster_ca_certificate

  exec {
    api_version = "client.authentication.k8s.io/v1beta1"
    args        = ["--region", "eu-west-1", "eks", "get-token", "--cluster-name", "${local.env_name}-eks-cluster-new"]
    command     = "aws"
  }
}

provider "kubectl" {
  host                   = local.environment.kubernetes_provider_info_cluster.host
  cluster_ca_certificate = local.environment.kubernetes_provider_info_cluster.cluster_ca_certificate

  exec {
    api_version = "client.authentication.k8s.io/v1beta1"
    args        = ["--region", "eu-west-1", "eks", "get-token", "--cluster-name", "${local.env_name}-eks-cluster-new"]
    command     = "aws"
  }
}

provider "onepassword" {
  account = "knowit.1password.eu"
}
