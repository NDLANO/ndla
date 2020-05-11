output "dashboard_ingress_service_hostname" {
  value = data.kubernetes_service.dashboard_service.load_balancer_ingress.0.hostname
}