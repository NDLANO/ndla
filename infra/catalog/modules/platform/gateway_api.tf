locals {
  # renovate: datasource=github-releases depName=kubernetes-sigs/gateway-api
  gateway_api_version = "v1.7.1"
}

data "http" "gateway_api" {
  url = "https://github.com/kubernetes-sigs/gateway-api/releases/download/${local.gateway_api_version}/standard-install.yaml"
}

data "kubectl_file_documents" "gateway_api" {
  content = data.http.gateway_api.response_body
}

resource "kubectl_manifest" "gateway_api" {
  for_each          = data.kubectl_file_documents.gateway_api.manifests
  yaml_body         = each.value
  server_side_apply = true
}
