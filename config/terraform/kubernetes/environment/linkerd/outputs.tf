output "dashboard_ingress_service_hostname" {
  value = var.enabled ? data.kubernetes_service.dashboard_service.0.status.0.load_balancer.0.ingress.0.hostname : null
}
