
locals {
  public_key          = trimspace(file("${path.module}/public_keys/${local.lookup_env}.pub"))
  environment_secrets = yamldecode(file("${path.module}/../../../../../scripts/pyshare/Kong/environment_secrets.yml"))
  secrets             = local.environment_secrets[local.lookup_env]

  consumers = {
    personal-client = {
      id = {
        test    = "FK35FD3YHOeaYcXG80EVCbBmAfiFGziV"
        staging = "***REMOVED***"
        prod    = "***REMOVED***"
      }[local.lookup_env]
      rate_limit = "very-high"
    }
    test-client = {
      id = {
        test    = "***REMOVED***"
        staging = "***REMOVED***"
        prod    = "***REMOVED***"
      }[local.lookup_env]
      rate_limit = "very-high"
    }
    content-import = {
      id = {
        test    = "***REMOVED***"
        staging = "***REMOVED***"
        prod    = "***REMOVED***"
      }[local.lookup_env]
      rate_limit = "very-high"
    }
    article-publish = {
      id = {
        test    = "***REMOVED***"
        staging = "***REMOVED***"
        prod    = "***REMOVED***"
      }[local.lookup_env]
      rate_limit = "high"
    }
    editorial-frontend = {
      id = {
        test    = "***REMOVED***"
        staging = "***REMOVED***"
        prod    = "***REMOVED***"
      }[local.lookup_env]
      rate_limit = "high"
    }
    open-public-test = {
      id = {
        test    = "***REMOVED***"
        staging = "***REMOVED***"
        prod    = "***REMOVED***"
      }[local.lookup_env]
      rate_limit = {
        test    = "medium"
        staging = "low"
        prod    = "low"
      }[local.lookup_env]
    }
    "now.sh" = {
      id = {
        test    = "***REMOVED***"
        staging = null
        prod    = null
      }[local.lookup_env]
      rate_limit = "medium"
    }
    cerpus = {
      id = {
        test    = null
        staging = "***REMOVED***"
        prod    = "***REMOVED***"
      }[local.lookup_env]
      rate_limit = "medium"
    }
    tv2 = {
      id = {
        test    = null
        staging = null
        prod    = "***REMOVED***"
      }[local.lookup_env]
      rate_limit = "extra-high"
    }
  }
}

locals {
  consumer_data = {
    for name, info in local.consumers : name => {
      apiVersion = "configuration.konghq.com/v1"
      kind       = "KongConsumer"
      metadata = {
        name      = "${name}-consumer"
        namespace = local.service_namespace
        annotations = {
          "kubernetes.io/ingress.class" = "kong"
          "konghq.com/plugins"          = "rate-limiting-${info.rate_limit}"
        }
      }
      username    = name
      credentials = ["${name}-jwt-secret"]
    } if info.id != null
  }

  secret_data = {
    for name, info in local.consumers : name => {
      name        = name
      secret_name = "${name}-jwt-secret"
      id          = info.id
      secret      = local.secrets[name]
    } if info.id != null
  }
}

resource "kubectl_manifest" "personal-client" {
  depends_on = [helm_release.kong-ingress-controller]
  for_each   = local.consumer_data
  yaml_body  = yamlencode(each.value)
}

resource "kubernetes_secret_v1" "jwt-secret" {
  for_each = local.secret_data
  metadata {
    name      = each.value.secret_name
    namespace = local.service_namespace
    labels = {
      "konghq.com/credential" = "jwt"
    }
  }
  type = "Opaque"
  data = {
    key            = each.value.id
    algorithm      = "RS256"
    rsa_public_key = local.public_key
    secret         = each.value.secret
  }
}

resource "kubectl_manifest" "anonymous" {
  depends_on = [helm_release.kong-ingress-controller]
  yaml_body = yamlencode({
    apiVersion = "configuration.konghq.com/v1"
    kind       = "KongConsumer"
    metadata = {
      name      = "anonymous-access"
      namespace = local.service_namespace
      annotations = {
        "kubernetes.io/ingress.class" = "kong"
        "konghq.com/plugins"          = "remove-auth-header, rate-limiting-anonymous"
      }
    }
    username = "anonymous-access"
  })
}
