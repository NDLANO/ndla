resource "kubernetes_config_map" "taxonomy_api_runtime" {
  metadata {
    name      = "taxonomy-api-config-runtime"
    namespace = "default"
    labels = {
      component = "taxonomy-api"
      name      = "taxonomy-api"
    }
  }

  data = {
    SERVICE = "ndla-taxonomy-${var.env_name}"
  }
}

module "deployment_taxonomy_api" {
  source = "../modules/deployment"
  count  = local.deployment_count

  name      = "taxonomy-api"
  component = "taxonomy-api"
  image     = local.component_images["taxonomy-api"]
  resources = local.kubernetes_resources["taxonomy-api"]

  ports = [
    {
      name           = "http"
      container_port = 5000
    },
    {
      name           = "management"
      container_port = 5001
    }
  ]

  env_from_config_maps = [
    "common",
    kubernetes_config_map.taxonomy_api_runtime.metadata[0].name,
    "taxonomy-api-config",
  ]

  env_from_secrets = [
    "taxonomy-api-secrets",
  ]

  env = [
    {
      name  = "HEAPSPACE_MAX"
      value = "4G"
    },
    {
      name = "SPRING_DATASOURCE_USERNAME"
      value_from_secret = {
        name = "taxonomy-api-database"
        key  = "META_USER_NAME"
      }
    },
    {
      name  = "SPRING_PROFILES_ACTIVE"
      value = "auth"
    },
    {
      name = "SPRING_DATASOURCE_PASSWORD"
      value_from_secret = {
        name = "taxonomy-api-database"
        key  = "META_PASSWORD"
      }
    },
    {
      name = "SPRING_DATASOURCE_HIKARI_SCHEMA"
      value_from_secret = {
        name = "taxonomy-api-database"
        key  = "META_SCHEMA"
      }
    },
    {
      name = "META_SERVER"
      value_from_secret = {
        name = "taxonomy-api-database"
        key  = "META_SERVER"
      }
    },
    {
      name = "META_PORT"
      value_from_secret = {
        name = "taxonomy-api-database"
        key  = "META_PORT"
      }
    },
    {
      name = "META_RESOURCE"
      value_from_secret = {
        name = "taxonomy-api-database"
        key  = "META_RESOURCE"
      }
    },
    {
      name  = "SPRING_DATASOURCE_URL"
      value = "jdbc:postgresql://$(META_SERVER):$(META_PORT)/$(META_RESOURCE)"
    },
  ]

  startup_probe = {
    path = "/actuator/health/liveness"
    port = 5001
  }

  liveness_probe = {
    path = "/actuator/health/liveness"
    port = 5001
  }

  readiness_probe = {
    path = "/actuator/health/readiness"
    port = 5001
  }

  pre_stop_command = ["sleep", "10"]
}

resource "kubernetes_service_v1" "taxonomy_api" {
  count = local.deployment_service_count
  metadata {
    name      = "taxonomy-api"
    namespace = "default"
    labels = {
      component = "taxonomy-api"
      name      = "taxonomy-api"
    }
    annotations = {
      "helm.sh/resource-policy" = "keep"
    }
  }

  spec {
    selector = {
      component = "taxonomy-api"
    }

    type = "ClusterIP"

    port {
      name        = "http"
      port        = 80
      target_port = 5000
    }

    port {
      name        = "management"
      port        = 5001
      target_port = 5001
    }
  }
}
