resource "kubernetes_service" "proxy-service" {
  metadata {
    name = "proxy"
    labels = {
      app = "proxy"
    }
  }

  spec {
    type = "LoadBalancer"

    selector {
      app = "proxy"
    }

    port {
      port = 80
      target_port = "proxy"
    }
  }
}

resource "aws_route53_record" "proxy" {
  zone_id = "${aws_route53_zone.public.zone_id}"
  name    = "proxy"
  type    = "A"

  alias {
    name                   = "${kubernetes_service.proxy-service.load_balancer_ingress.0.hostname}"
    zone_id                = "${local.elb_route_53_zone_ids[local.aws_region]}"
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "www" {
  zone_id = "${aws_route53_zone.public.zone_id}"
  name    = "www"
  type    = "A"

  alias {
    name                   = "${kubernetes_service.proxy-service.load_balancer_ingress.0.hostname}"
    zone_id                = "${local.elb_route_53_zone_ids[local.aws_region]}"
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "ndla-frontend" {
  zone_id = "${aws_route53_zone.public.zone_id}"
  name    = "ndla-frontend"
  type    = "A"

  alias {
    name                   = "${kubernetes_service.proxy-service.load_balancer_ingress.0.hostname}"
    zone_id                = "${local.elb_route_53_zone_ids[local.aws_region]}"
    evaluate_target_health = true
  }
}


resource "aws_route53_record" "learningpath-frontend" {
  zone_id = "${aws_route53_zone.public.zone_id}"
  name    = "learningpath-frontend"
  type    = "A"

  alias {
    name                   = "${kubernetes_service.proxy-service.load_balancer_ingress.0.hostname}"
    zone_id                = "${local.elb_route_53_zone_ids[local.aws_region]}"
    evaluate_target_health = true
  }
}

