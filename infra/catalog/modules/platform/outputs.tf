output "kgateway" {
  description = "The namespace and Gateways that HTTPRoutes attach to, and the request header holding the `sub` claim of a validated JWT"
  value       = module.kgateway.gateway
}

output "eck-operator-name" {
  value = helm_release.elastic-eck.name
}
