locals {
  kubecontext = "k3d-ndlalocal"
}

provider "helm" {
  kubernetes = {
    config_path    = "${path.module}/.kubeconfig"
    config_context = local.kubecontext
  }
}

provider "kubernetes" {
  config_path    = "${path.module}/.kubeconfig"
  config_context = local.kubecontext
}

provider "kubectl" {
  config_path    = "${path.module}/.kubeconfig"
  config_context = local.kubecontext
}

provider "onepassword" {

}
