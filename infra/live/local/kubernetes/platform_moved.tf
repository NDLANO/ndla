moved {
  from = module.kubernetes.kubernetes_namespace_v1.aws_observability
  to   = module.platform.kubernetes_namespace_v1.aws_observability
}

moved {
  from = module.kubernetes.kubernetes_config_map_v1.aws_logging
  to   = module.platform.kubernetes_config_map_v1.aws_logging
}

moved {
  from = module.kubernetes.kubernetes_namespace.cert-manager-ns
  to   = module.platform.kubernetes_namespace.cert-manager-ns
}

moved {
  from = module.kubernetes.helm_release.cert-manager
  to   = module.platform.helm_release.cert-manager
}

moved {
  from = module.kubernetes.kubectl_manifest.self-signed-issuer
  to   = module.platform.kubectl_manifest.self-signed-issuer
}

moved {
  from = module.kubernetes.kubectl_manifest.root-ca-certificate
  to   = module.platform.kubectl_manifest.root-ca-certificate
}

moved {
  from = module.kubernetes.kubectl_manifest.ca-issuer
  to   = module.platform.kubectl_manifest.ca-issuer
}

moved {
  from = module.kubernetes.kubectl_manifest.gateway_api
  to   = module.platform.kubectl_manifest.gateway_api
}

moved {
  from = module.kubernetes.helm_release.elastic-eck
  to   = module.platform.helm_release.elastic-eck
}

moved {
  from = module.kubernetes.module.kgateway[0].kubernetes_namespace_v1.kgateway
  to   = module.platform.module.kgateway.kubernetes_namespace_v1.kgateway
}

moved {
  from = module.kubernetes.module.kgateway[0].helm_release.kgateway-crds
  to   = module.platform.module.kgateway.helm_release.kgateway-crds
}

moved {
  from = module.kubernetes.module.kgateway[0].helm_release.kgateway
  to   = module.platform.module.kgateway.helm_release.kgateway
}

moved {
  from = module.kubernetes.module.kgateway[0].kubectl_manifest.kgateway_edge_gateway
  to   = module.platform.module.kgateway.kubectl_manifest.kgateway_edge_gateway
}

moved {
  from = module.kubernetes.module.kgateway[0].kubernetes_pod_disruption_budget_v1.kgateway_edge_gateway
  to   = module.platform.module.kgateway.kubernetes_pod_disruption_budget_v1.kgateway_edge_gateway
}

moved {
  from = module.kubernetes.module.kgateway[0].kubectl_manifest.kgateway_internal_gateway
  to   = module.platform.module.kgateway.kubectl_manifest.kgateway_internal_gateway
}

moved {
  from = module.kubernetes.module.kgateway[0].kubectl_manifest.kgateway_internal_gateway_parameters
  to   = module.platform.module.kgateway.kubectl_manifest.kgateway_internal_gateway_parameters
}

moved {
  from = module.kubernetes.module.kgateway[0].kubernetes_pod_disruption_budget_v1.kgateway_internal
  to   = module.platform.module.kgateway.kubernetes_pod_disruption_budget_v1.kgateway_internal
}

moved {
  from = module.kubernetes.module.kgateway[0].kubectl_manifest.gateway-certificate
  to   = module.platform.module.kgateway.kubectl_manifest.gateway-certificate
}

moved {
  from = module.kubernetes.module.kgateway[0].kubectl_manifest.https_redirect
  to   = module.platform.module.kgateway.kubectl_manifest.https_redirect
}

moved {
  from = module.kubernetes.module.kgateway[0].kubectl_manifest.gateway_policy
  to   = module.platform.module.kgateway.kubectl_manifest.gateway_policy
}

moved {
  from = module.kubernetes.module.kgateway[0].kubectl_manifest.internal_gateway_policy
  to   = module.platform.module.kgateway.kubectl_manifest.internal_gateway_policy
}

moved {
  from = module.kubernetes.module.kgateway[0].kubectl_manifest.auth0_backend
  to   = module.platform.module.kgateway.kubectl_manifest.auth0_backend
}

moved {
  from = module.kubernetes.module.kgateway[0].kubectl_manifest.auth0_backend_tls
  to   = module.platform.module.kgateway.kubectl_manifest.auth0_backend_tls
}

moved {
  from = module.kubernetes.module.kgateway[0].kubectl_manifest.jwt_extension
  to   = module.platform.module.kgateway.kubectl_manifest.jwt_extension
}
