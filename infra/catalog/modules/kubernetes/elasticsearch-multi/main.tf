terraform {
  required_providers {
    kubectl = {
      source = "alekc/kubectl"
    }
  }
}

locals {
  cluster_name = "eck-${var.component_name}-${var.env_name}"
  service_name = kubernetes_service_v1.client_node_service.metadata.0.name
  endpoint     = "${local.service_name}.${var.elasticsearch_namespace}.svc.cluster.local:9200"
  storage      = var.storage_size

  data_count   = var.env_name == "prod" ? 5 : 2 # Scale up to 10 in prod during exam periods
  master_count = 3
  client_count = 2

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

  dictionary_volumes = [
    {
      name = "hyph"
      configMap = {
        name = var.hyph_config_map_name
      }
    },
    {
      name = "compound-words"
      configMap = {
        name = var.compound_words_config_map_name
      }
    },
  ]

  dictionary_mounts = [
    {
      name      = "hyph"
      mountPath = "/usr/share/elasticsearch/config/hyph"
      readOnly  = true
    },
    {
      name      = "compound-words"
      mountPath = "/usr/share/elasticsearch/config/compound-words-norwegian-wordlist.txt"
      subPath   = "compound-words-norwegian-wordlist.txt"
      readOnly  = true
    },
  ]

  dictionary_container_spec = {
    containers = [
      {
        name         = "elasticsearch"
        volumeMounts = local.dictionary_mounts
      }
    ]
    volumes = local.dictionary_volumes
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
        volumeMounts = local.dictionary_mounts
      }
    ]
    volumes = local.dictionary_volumes
  }

  default_pod_spec = merge(
    local.init_container_spec,
    local.dictionary_container_spec
  )

  data_pod_spec = merge(
    local.init_container_spec,
    local.data_container_spec
  )

  # Replaces ECK's default anti-affinity, which spreads every pod in the cluster onto its own node. Karpenter treats
  # that preference as required when it can launch a new node, so it would keep one node per Elasticsearch pod.
  nodeset_affinity = {
    for nodeset in ["master", "client", "data"] : nodeset => {
      podAntiAffinity = {
        preferredDuringSchedulingIgnoredDuringExecution = [
          {
            weight = 100
            podAffinityTerm = {
              labelSelector = {
                matchLabels = {
                  "elasticsearch.k8s.elastic.co/statefulset-name" = "${local.cluster_name}-es-${nodeset}"
                }
              }
              topologyKey = "kubernetes.io/hostname"
            }
          }
        ]
      }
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
              storage = local.storage
            }
          }
          storageClassName = "gp3-elasticsearch-sc"
        }
      }
    ]
  }

  multi_node_set = [
    merge({
      name  = "master"
      count = local.master_count
      config = {
        "node.roles"       = ["master"]
        "xpack.ml.enabled" = false
      }
      podTemplate = {
        spec = merge(local.default_pod_spec, { affinity = local.nodeset_affinity["master"] })
      }
    }, local.storage_object),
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
      }
      podTemplate = {
        spec = merge(local.default_pod_spec, { affinity = local.nodeset_affinity["client"] })
      }
    }, local.storage_object),
    merge({
      name  = "data"
      count = local.data_count
      config = {
        "node.roles"       = ["data", "ingest"]
        "xpack.ml.enabled" = false
      }
      podTemplate = {
        spec = merge(local.data_pod_spec, { affinity = local.nodeset_affinity["data"] })
      }
    }, local.storage_object)
  ]

  single_node_set = [
    merge({
      name  = "all-in-one"
      count = 1
      config = {
        "node.roles"       = ["master", "data", "ingest"]
        "xpack.ml.enabled" = true
        "xpack.security.authc" = {
          anonymous = {
            username        = "anonymous"
            roles           = "superuser"
            authz_exception = false
          }
        }
      }
      podTemplate = {
        spec = local.data_pod_spec
      }
    })
  ]
}

locals {
  # NOTE: Conditional yamlencode to avoid issues with terraform typing, this is a hacky workaround
  #       If you have a better solution please let me know :^)
  nodesetsyaml = var.single_node ? yamlencode(local.single_node_set) : yamlencode(local.multi_node_set)
}

resource "kubectl_manifest" "elasticsearch-cluster-resource" {
  count = var.eck_status ? 1 : 0
  yaml_body = yamlencode({
    apiVersion = "elasticsearch.k8s.elastic.co/v1"
    kind       = "Elasticsearch"
    metadata = {
      name      = local.cluster_name
      namespace = var.elasticsearch_namespace
    }
    spec = {
      version = var.es-version
      http = {
        tls = {
          selfSignedCertificate = {
            disabled = true
          }
        }
      }
      nodeSets = yamldecode(local.nodesetsyaml)
    }
  })
}
