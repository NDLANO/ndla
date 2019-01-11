output "route53_zone_name" {
  value = "${aws_route53_zone.public.name}"
}

output "route53_zone_id" {
  value = "${aws_route53_zone.public.id}"
}

output "route53_name_servers" {
  value = "${aws_route53_zone.public.name_servers}"
}

output "route53_delegation_set_id" {
  value = "${aws_route53_delegation_set.main.id}"
}

output "elb_route53_zone_ids" {
  description = "A map of elb route53 zone ids based on aws region"
  value = "${local.elb_route_53_zone_ids}"
}

output "public_services_hostnames" {
  description = "A map of internet-facing service hostnames"
  value = {
    proxy = "${kubernetes_service.proxy-service.load_balancer_ingress.0.hostname}"
    api_gateway = "${kubernetes_service.api-gateway-service.load_balancer_ingress.0.hostname}"
    listing_frontend = "${kubernetes_service.listing-frontend-service.load_balancer_ingress.0.hostname}"
    editorial_frontend = "${kubernetes_service.editorial-frontend-service.load_balancer_ingress.0.hostname}"
  }
}
