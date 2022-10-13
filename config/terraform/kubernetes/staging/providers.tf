provider "aws" {
  region = "eu-west-1"
}

provider "helm" {
  kubernetes {
    host                   = module.staging.kubernetes_provider_info.host
    cluster_ca_certificate = module.staging.kubernetes_provider_info.cluster_ca_certificate

    exec {
      api_version = "client.authentication.k8s.io/v1beta1"
      args        = ["--region", "eu-west-1", "eks", "get-token", "--cluster-name", "${local.env_name}-eks-cluster"]
      command     = "aws"
    }
  }
}

// Kanskje problem?
// https://itnext.io/terraform-dont-use-kubernetes-provider-with-your-cluster-resource-d8ec5319d14a
provider "kubernetes" {
  host                   = module.staging.kubernetes_provider_info.host
  cluster_ca_certificate = module.staging.kubernetes_provider_info.cluster_ca_certificate

  exec {
    api_version = "client.authentication.k8s.io/v1beta1"
    args        = ["--region", "eu-west-1", "eks", "get-token", "--cluster-name", "${local.env_name}-eks-cluster"]
    command     = "aws"
  }
}
