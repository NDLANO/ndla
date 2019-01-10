module "api-gateway-postgres" {
  source = "./database"

  name = "api-gateway"
  env_name = "${var.env_name}"

  subnet_ids = ["${module.vpc.private_subnets}"]
  security_group_id = "${module.eks.worker_security_group_id}"

  instance_class = "${lookup(var.db_components, "api_gateway_instance_type", "db.t2.micro")}"
}

resource "kubernetes_service" "api-gateway-service" {
  metadata {
    name = "api-gateway"
    labels = {
      app = "api-gateway"
    }
  }

  spec {
    selector {
      app = "api-gateway"
    }

    type = "LoadBalancer"

    port {
      port = 80
      target_port = "api-gateway"
    }

  }
}