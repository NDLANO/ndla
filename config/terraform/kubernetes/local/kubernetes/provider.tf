locals {
  kubecontext = "k3d-ndlalocal"
}

provider "helm" {
  kubernetes = {
    config_path    = "~/.kube/config"
    config_context = local.kubecontext
  }
}

provider "kubernetes" {
  config_path    = "~/.kube/config"
  config_context = local.kubecontext
}

provider "kubectl" {
  config_path    = "~/.kube/config"
  config_context = local.kubecontext
}

provider "onepassword" {
  account = "knowit.1password.eu"
}
