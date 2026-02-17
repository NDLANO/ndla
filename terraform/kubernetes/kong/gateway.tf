locals {
  gateway_api_version = "v1.3.0"
}

data "http" "gateway_api" {
  url = "https://github.com/kubernetes-sigs/gateway-api/releases/download/${local.gateway_api_version}/standard-install.yaml"
}

data "kubectl_file_documents" "gateway_api" {
  content = data.http.gateway_api.response_body
}

resource "kubectl_manifest" "gateway_api" {
  for_each  = data.kubectl_file_documents.gateway_api.manifests
  yaml_body = each.value
  lifecycle { prevent_destroy = true }
}

resource "kubectl_manifest" "gateway-class" {
  depends_on = [kubectl_manifest.gateway_api]
  yaml_body  = <<-YAML
kind: GatewayClass
apiVersion: gateway.networking.k8s.io/v1
metadata:
  name: kong
  namespace: ${local.kong_namespace}
  annotations:
    konghq.com/gatewayclass-unmanaged: 'true'
spec:
  controllerName: konghq.com/kic-gateway-controller
YAML
}

resource "kubectl_manifest" "kong_gateway" {
  yaml_body = <<-YAML
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: kong
  namespace: ${local.kong_namespace}
spec:
  gatewayClassName: ${kubectl_manifest.gateway-class.name}
  listeners:
    - name: https
      port: 443
      protocol: HTTPS
      allowedRoutes:
        namespaces:
          from: All
      tls:
        mode: Terminate
        certificateRefs:
        - kind: Secret
          name: ${local.gateway_certificate_name}
YAML
}

