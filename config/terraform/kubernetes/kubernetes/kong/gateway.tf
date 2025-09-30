locals {
  gateway_class_name = "kong"
  gateway_name       = "kong"
}

resource "kubectl_manifest" "gateway-class" {
  depends_on = [helm_release.kong-ingress-controller]
  yaml_body  = <<-YAML
kind: GatewayClass
apiVersion: gateway.networking.k8s.io/v1
metadata:
  name: ${local.gateway_class_name}
  namespace: ${var.kong_namespace}
  annotations:
    konghq.com/gatewayclass-unmanaged: 'true'
spec:
  controllerName: konghq.com/kic-gateway-controller
YAML
}

resource "kubectl_manifest" "kong_gateway" {
  depends_on = [helm_release.kong-ingress-controller, kubectl_manifest.gateway-class]
  yaml_body  = <<-YAML
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: ${local.gateway_name}
  namespace: ${var.kong_namespace}
spec:
  gatewayClassName: ${local.gateway_class_name}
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

