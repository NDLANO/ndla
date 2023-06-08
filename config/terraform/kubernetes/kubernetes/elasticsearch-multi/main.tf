terraform {
  required_providers {
    kubectl = {
      source  = "gavinbunney/kubectl"
    }
  }
}

locals {
  image               = "950645517739.dkr.ecr.eu-central-1.amazonaws.com/ndla/search-engine"
  version             = "3ca7147"
  es_version          = "8.5.2"
  elasticsearch_image = "${local.image}:${local.version}"
  cluster_name        = "eck-${var.component_name}-${var.env_name}"
  endpoint            = "${local.cluster_name}-es-client.${var.elasticsearch_namespace}.svc.cluster.local:9200"

  master_count = 3
  client_count = 2
  data_count   = var.data_node_count

  init_container_spec = {
    initContainers = [
      {
        name = "sysctl"
        securityContext = {
          privileged = true
          runAsUser  = 0
        }
        command = ["sh", "-c", "sysctl -w vm.max_map_count=262144"]
      }
    ]
  }

  data_container_spec = {
    containers = [
      {
        name      = "elasticsearch"
        resources = var.resources
        env = [
          {
            name  = "ES_JAVA_OPTS"
            value = var.es-java-opts
          }
        ]
      }
    ]
  }

  default_pod_template = {
    podTemplate = {
      spec = local.init_container_spec
    }
  }


  data_pod_template = {
    podTemplate = {
      spec = merge(
        local.init_container_spec,
        local.data_container_spec
      )
    }
  }

  storage_object = {
    volumeClaimTemplates = [
      {
        metadata = {
          name = "elasticsearch-data"
        }
        spec = {
          accessModes = ["ReadWriteOnce"]
          resources = {
            requests = {
              storage = "3Gi"
            }
          }
          storageClassName = "gp3-elasticsearch-sc"
        }
      }
    ]
  }

  squait = {
   nodeSets = [
    merge({
      name  = "master"
      count = local.master_count
      config = {
        "node.roles"       = ["master"]
        "xpack.ml.enabled" = false
      } },
      local.storage_object,
      local.default_pod_template
    ),
    merge({
      name  = "client"
      count = local.client_count
      config = {
        "node.roles"       = []
        "xpack.ml.enabled" = false
        "xpack.security.authc" = {
          anonymous = {
            username        = "anonymous"
            roles           = "superuser"
            authz_exception = false
          }
        }
      } },
      local.storage_object,
      local.default_pod_template
    ),
    merge({
      name  = "data"
      count = local.data_count
      config = {
        "node.roles"       = ["data", "ingest"]
        "xpack.ml.enabled" = false
      } },
      local.storage_object,
      local.data_pod_template
    )
  ]
  }
}

resource "kubectl_manifest" "elasticsearch-cluster-resource" {
  count     = var.eck_status ? 1 : 0
  yaml_body = <<YAML
apiVersion: elasticsearch.k8s.elastic.co/v1
kind: "Elasticsearch"
metadata:
  name: ${local.cluster_name}
  namespace: ${var.elasticsearch_namespace}
spec:
  version: ${local.es_version}
  image: ${local.elasticsearch_image}
  http:
    tls:
      selfSignedCertificate:
        disabled: true
  nodeSets:
    - name: "master"
      count: ${local.master_count}
      config:
        node.roles: ["master"]
        xpack.ml.enabled: false
      ${indent(6, yamlencode(local.default_pod_template))}
      ${indent(6, yamlencode(local.storage_object))}
    - name: "client"
      count: ${local.client_count}
      config:
        node.roles: []
        xpack.ml.enabled: false
        xpack.security.authc:
          anonymous:
            username: anonymous
            roles: superuser
            authz_exception: false
      ${indent(6, yamlencode(local.default_pod_template))}
      ${indent(6, yamlencode(local.storage_object))}
    - name: "data"
      count: ${local.data_count}
      config:
        node.roles: ["data", "ingest"]
        xpack.ml.enabled: false
      ${indent(6, yamlencode(local.data_pod_template))}
      ${indent(6, yamlencode(local.storage_object))}

YAML
}
