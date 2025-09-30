resource "kubectl_manifest" "jwt" {
  yaml_body = <<-YAML
apiVersion: configuration.konghq.com/v1
kind: KongPlugin
metadata:
  name: jwt
  namespace: ${local.service_namespace}
plugin: jwt
config:
  anonymous: anonymous-access
  claims_to_verify: ["exp"]
  key_claim_name: azp
  secret_is_base64: false
  uri_param_names: ["jwt"]
YAML
}
