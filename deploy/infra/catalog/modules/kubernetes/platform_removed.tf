removed {
  from = helm_release.karpenter_crd
  lifecycle {
    destroy = false
  }
}

removed {
  from = helm_release.karpenter
  lifecycle {
    destroy = false
  }
}

removed {
  from = kubectl_manifest.karpenter-node-class-v1
  lifecycle {
    destroy = false
  }
}

removed {
  from = kubectl_manifest.karpenter-node-pool
  lifecycle {
    destroy = false
  }
}

removed {
  from = kubernetes_namespace_v1.aws_observability
  lifecycle {
    destroy = false
  }
}

removed {
  from = kubernetes_config_map_v1.aws_logging
  lifecycle {
    destroy = false
  }
}

removed {
  from = kubernetes_config_map.auth_aws
  lifecycle {
    destroy = false
  }
}

removed {
  from = helm_release.aws_load_balancer_controller
  lifecycle {
    destroy = false
  }
}

removed {
  from = kubernetes_namespace.cert-manager-ns
  lifecycle {
    destroy = false
  }
}

removed {
  from = helm_release.cert-manager
  lifecycle {
    destroy = false
  }
}

removed {
  from = kubectl_manifest.cluster-issuer
  lifecycle {
    destroy = false
  }
}

removed {
  from = kubectl_manifest.self-signed-issuer
  lifecycle {
    destroy = false
  }
}

removed {
  from = kubectl_manifest.root-ca-certificate
  lifecycle {
    destroy = false
  }
}

removed {
  from = kubectl_manifest.ca-issuer
  lifecycle {
    destroy = false
  }
}

removed {
  from = kubectl_manifest.gateway_api
  lifecycle {
    destroy = false
  }
}

removed {
  from = kubernetes_storage_class.gp3-base-storage-class
  lifecycle {
    destroy = false
  }
}

removed {
  from = kubernetes_storage_class.gp3-default-storage-class
  lifecycle {
    destroy = false
  }
}

removed {
  from = kubernetes_storage_class.gp2
  lifecycle {
    destroy = false
  }
}

removed {
  from = kubernetes_annotations.default-storageclass
  lifecycle {
    destroy = false
  }
}

removed {
  from = kubernetes_manifest.efs_storage_class
  lifecycle {
    destroy = false
  }
}

removed {
  from = kubernetes_storage_class.gp3-storage-class
  lifecycle {
    destroy = false
  }
}

removed {
  from = helm_release.metrics-server
  lifecycle {
    destroy = false
  }
}

removed {
  from = helm_release.elastic-eck
  lifecycle {
    destroy = false
  }
}

removed {
  from = module.kgateway.kubernetes_namespace_v1.kgateway
  lifecycle {
    destroy = false
  }
}

removed {
  from = module.kgateway.helm_release.kgateway-crds
  lifecycle {
    destroy = false
  }
}

removed {
  from = module.kgateway.helm_release.kgateway
  lifecycle {
    destroy = false
  }
}

removed {
  from = module.kgateway.kubectl_manifest.kgateway_edge_gateway
  lifecycle {
    destroy = false
  }
}

removed {
  from = module.kgateway.kubectl_manifest.kgateway_edge_gateway_parameters
  lifecycle {
    destroy = false
  }
}

removed {
  from = module.kgateway.kubernetes_pod_disruption_budget_v1.kgateway_edge_gateway
  lifecycle {
    destroy = false
  }
}

removed {
  from = module.kgateway.kubectl_manifest.kgateway_internal_gateway
  lifecycle {
    destroy = false
  }
}

removed {
  from = module.kgateway.kubectl_manifest.kgateway_internal_gateway_parameters
  lifecycle {
    destroy = false
  }
}

removed {
  from = module.kgateway.kubernetes_pod_disruption_budget_v1.kgateway_internal
  lifecycle {
    destroy = false
  }
}

removed {
  from = module.kgateway.kubectl_manifest.gateway-certificate
  lifecycle {
    destroy = false
  }
}

removed {
  from = module.kgateway.kubectl_manifest.https_redirect
  lifecycle {
    destroy = false
  }
}

removed {
  from = module.kgateway.kubectl_manifest.gateway_policy
  lifecycle {
    destroy = false
  }
}

removed {
  from = module.kgateway.kubectl_manifest.internal_gateway_policy
  lifecycle {
    destroy = false
  }
}

removed {
  from = module.kgateway.kubectl_manifest.auth0_backend
  lifecycle {
    destroy = false
  }
}

removed {
  from = module.kgateway.kubectl_manifest.auth0_backend_tls
  lifecycle {
    destroy = false
  }
}

removed {
  from = module.kgateway.kubectl_manifest.jwt_extension
  lifecycle {
    destroy = false
  }
}
