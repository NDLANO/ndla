resource "kubectl_manifest" "gateway-class" {
  yaml_body = <<-YAML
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

