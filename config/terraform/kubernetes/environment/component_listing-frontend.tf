resource "kubernetes_service" "listing-frontend-service" {
  metadata {
    name = "listing-frontend"
    labels = {
      app = "listing-frontend"
    }
  }

  spec {
    type = "LoadBalancer"

    selector {
      app = "listing-frontend"
    }

    port {
      port = 80
      target_port = "listing"
    }
  }
}

resource "aws_route53_record" "listing_frontend" {
  zone_id = "${aws_route53_zone.public.zone_id}"
  name    = "listing-frontend"
  type    = "A"

  alias {
    name                   = "${kubernetes_service.listing-frontend-service.load_balancer_ingress.0.hostname}"
    zone_id                = "${local.elb_route_53_zone_ids[local.aws_region]}"
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "liste" {
  zone_id = "${aws_route53_zone.public.zone_id}"
  name    = "liste"
  type    = "A"

  alias {
    name                   = "${kubernetes_service.listing-frontend-service.load_balancer_ingress.0.hostname}"
    zone_id                = "${local.elb_route_53_zone_ids[local.aws_region]}"
    evaluate_target_health = true
  }
}

