locals {
  goldilocks_repository = "https://charts.fairwinds.com/stable"
  # renovate: datasource=helm depName=goldilocks registryUrl=https://charts.fairwinds.com/stable
  goldilocks_version = "11.3.3"
  goldilocks_values = [{
    name  = "vpa.enabled"
    value = "true"
  }]
}

resource "kubernetes_namespace_v1" "goldilocks-namespace" {
  metadata {
    name = "goldilocks"
  }
}

# Helm only installs the CRDs in a chart's crds/ directory, and never upgrades them, so they are applied separately.
data "helm_template" "goldilocks" {
  count        = local.aws_count
  name         = "goldilocks"
  repository   = local.goldilocks_repository
  chart        = "goldilocks"
  namespace    = "goldilocks"
  version      = local.goldilocks_version
  kube_version = local.environment.kubernetes_version # The default is too old for the chart
  set          = local.goldilocks_values
}

data "kubectl_file_documents" "goldilocks_crds" {
  count   = local.aws_count
  content = join("\n---\n", data.helm_template.goldilocks[0].crds)
}

resource "kubectl_manifest" "goldilocks_crds" {
  for_each          = local.is_aws ? data.kubectl_file_documents.goldilocks_crds[0].manifests : {}
  yaml_body         = each.value
  server_side_apply = true
  force_conflicts   = true # The existing CRDs were created by Helm
}

resource "helm_release" "goldilocks" {
  depends_on = [kubectl_manifest.goldilocks_crds]
  count      = local.aws_count # TODO: Consider this locally later
  name       = "goldilocks"
  repository = local.goldilocks_repository
  chart      = "goldilocks"
  namespace  = kubernetes_namespace_v1.goldilocks-namespace.metadata.0.name
  version    = local.goldilocks_version
  set        = local.goldilocks_values
}
