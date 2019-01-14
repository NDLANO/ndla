resource "kubernetes_service" "editorial-frontend-service" {
  metadata {
    name = "editorial-frontend"
    labels = {
      app = "editorial-frontend"
    }
  }

  spec {
    type = "LoadBalancer"

    selector {
      app = "editorial-frontend"
    }

    port {
      port = 80
      target_port = "editorial"
    }
  }
}

resource "aws_route53_record" "editorial_frontend" {
  zone_id = "${aws_route53_zone.public.zone_id}"
  name    = "editorial-frontend"
  type    = "A"

  alias {
    name                   = "${kubernetes_service.editorial-frontend-service.load_balancer_ingress.0.hostname}"
    zone_id                = "${local.elb_route_53_zone_ids[local.aws_region]}"
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "ed" {
  zone_id = "${aws_route53_zone.public.zone_id}"
  name    = "ed"
  type    = "A"

  alias {
    name                   = "${kubernetes_service.editorial-frontend-service.load_balancer_ingress.0.hostname}"
    zone_id                = "${local.elb_route_53_zone_ids[local.aws_region]}"
    evaluate_target_health = true
  }
}

