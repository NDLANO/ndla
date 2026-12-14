# Kept in the unit rather than the platform module, since live/local/kubernetes uses the module as a child module,
# and import blocks are only allowed in the root module. Terragrunt copies this file into the module.

import {
  to = helm_release.karpenter_crd[0]
  id = "karpenter/karpenter-crd"
}

import {
  to = helm_release.karpenter[0]
  id = "karpenter/karpenter"
}

import {
  to = kubectl_manifest.karpenter-node-class-v1[0]
  id = "karpenter.k8s.aws/v1//EC2NodeClass//node-class-v1"
}

import {
  to = kubectl_manifest.karpenter-node-pool[0]
  id = "karpenter.sh/v1//NodePool//default"
}

import {
  to = kubernetes_namespace_v1.aws_observability
  id = "aws-observability"
}

import {
  to = kubernetes_config_map_v1.aws_logging
  id = "aws-observability/aws-logging"
}

import {
  to = kubernetes_config_map.auth_aws[0]
  id = "kube-system/aws-auth"
}

import {
  to = helm_release.aws_load_balancer_controller[0]
  id = "kube-system/aws-load-balancer-controller"
}

import {
  to = kubernetes_namespace.cert-manager-ns
  id = "cert-manager"
}

import {
  to = helm_release.cert-manager
  id = "cert-manager/cert-manager"
}

import {
  for_each = toset(["staging", "prod"])
  to       = kubectl_manifest.cluster-issuer[each.key]
  id       = "cert-manager.io/v1//ClusterIssuer//letsencrypt-${each.key}-cluster-issuer"
}

import {
  for_each = { for key, manifest in data.kubectl_file_documents.gateway_api.manifests : key => yamldecode(manifest) }
  to       = kubectl_manifest.gateway_api[each.key]
  id       = join("//", compact([each.value.apiVersion, each.value.kind, each.value.metadata.name, try(each.value.metadata.namespace, "")]))
}

import {
  to = kubernetes_storage_class.gp3-base-storage-class[0]
  id = "gp3"
}

import {
  to = kubernetes_storage_class.gp3-default-storage-class[0]
  id = "gp3-default"
}

import {
  to = kubernetes_storage_class.gp2[0]
  id = "gp2"
}

import {
  to = kubernetes_manifest.efs_storage_class[0]
  id = "apiVersion=storage.k8s.io/v1,kind=StorageClass,name=efs-sc"
}

import {
  to = kubernetes_storage_class.gp3-storage-class[0]
  id = "gp3-elasticsearch-sc"
}

import {
  to = helm_release.metrics-server[0]
  id = "default/metrics-server"
}

import {
  to = helm_release.elastic-eck
  id = "elastic-system/elastic-operator"
}

import {
  to = module.kgateway.kubernetes_namespace_v1.kgateway
  id = "kgateway-system"
}

import {
  to = module.kgateway.helm_release.kgateway-crds
  id = "kgateway-system/kgateway-crds"
}

import {
  to = module.kgateway.helm_release.kgateway
  id = "kgateway-system/kgateway"
}

import {
  to = module.kgateway.kubectl_manifest.kgateway_edge_gateway
  id = "gateway.networking.k8s.io/v1//Gateway//kgateway-edge-v2//kgateway-system"
}

import {
  to = module.kgateway.kubectl_manifest.kgateway_edge_gateway_parameters[0]
  id = "gateway.kgateway.dev/v1alpha1//GatewayParameters//kgateway-edge-v2-aws//kgateway-system"
}

import {
  to = module.kgateway.kubernetes_pod_disruption_budget_v1.kgateway_edge_gateway
  id = "kgateway-system/kgateway-edge-v2"
}

import {
  to = module.kgateway.kubectl_manifest.kgateway_internal_gateway
  id = "gateway.networking.k8s.io/v1//Gateway//kgateway-internal//kgateway-system"
}

import {
  to = module.kgateway.kubectl_manifest.kgateway_internal_gateway_parameters
  id = "gateway.kgateway.dev/v1alpha1//GatewayParameters//kgateway-internal//kgateway-system"
}

import {
  to = module.kgateway.kubernetes_pod_disruption_budget_v1.kgateway_internal
  id = "kgateway-system/kgateway-internal"
}

import {
  to = module.kgateway.kubectl_manifest.gateway-certificate
  id = "cert-manager.io/v1//Certificate//kgateway-certificate//kgateway-system"
}

import {
  to = module.kgateway.kubectl_manifest.https_redirect
  id = "gateway.networking.k8s.io/v1//HTTPRoute//https-redirect-kgateway//kgateway-system"
}

import {
  to = module.kgateway.kubectl_manifest.gateway_policy
  id = "gateway.kgateway.dev/v1alpha1//TrafficPolicy//kgateway//kgateway-system"
}

import {
  to = module.kgateway.kubectl_manifest.internal_gateway_policy
  id = "gateway.kgateway.dev/v1alpha1//TrafficPolicy//kgateway-internal//kgateway-system"
}

import {
  to = module.kgateway.kubectl_manifest.auth0_backend
  id = "gateway.kgateway.dev/v1alpha1//Backend//auth0-jwks//kgateway-system"
}

import {
  to = module.kgateway.kubectl_manifest.auth0_backend_tls
  id = "gateway.kgateway.dev/v1alpha1//BackendConfigPolicy//auth0-jwks-tls//kgateway-system"
}

import {
  to = module.kgateway.kubectl_manifest.jwt_extension
  id = "gateway.kgateway.dev/v1alpha1//GatewayExtension//ndla-auth0-jwt//kgateway-system"
}
