
provider "helm" {
  kubernetes {
    host                   = data.terraform_remote_state.kubernetes.outputs.kubernetes_provider_info_cluster.host
    cluster_ca_certificate = data.terraform_remote_state.kubernetes.outputs.kubernetes_provider_info_cluster.cluster_ca_certificate

    exec {
      api_version = "client.authentication.k8s.io/v1beta1"
      args        = ["--region", "eu-west-1", "eks", "get-token", "--cluster-name", "${local.env_name}-eks-cluster-new"]
      command     = "aws"
    }
  }
}

provider "kubernetes" {
  host                   = data.terraform_remote_state.kubernetes.outputs.kubernetes_provider_info_cluster.host
  cluster_ca_certificate = data.terraform_remote_state.kubernetes.outputs.kubernetes_provider_info_cluster.cluster_ca_certificate

  exec {
    api_version = "client.authentication.k8s.io/v1beta1"
    args        = ["--region", "eu-west-1", "eks", "get-token", "--cluster-name", "${local.env_name}-eks-cluster-new"]
    command     = "aws"
  }
}

provider "aws" {
  region = "eu-west-1"
}

provider "kubectl" {
  host                   = data.terraform_remote_state.kubernetes.outputs.kubernetes_provider_info_cluster.host
  cluster_ca_certificate = data.terraform_remote_state.kubernetes.outputs.kubernetes_provider_info_cluster.cluster_ca_certificate

  exec {
    api_version = "client.authentication.k8s.io/v1beta1"
    args        = ["--region", "eu-west-1", "eks", "get-token", "--cluster-name", "${local.env_name}-eks-cluster-new"]
    command     = "aws"
  }
}
