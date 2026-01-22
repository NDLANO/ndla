
locals {
  public_key = trimspace(file("${path.module}/public_keys/${local.lookup_env}.pub"))

  consumers = {
    personal-client = {
      rate_limit = "very-high"
    }
    test-client = {
      rate_limit = "very-high"
    }
    content-import = {
      rate_limit = "very-high"
    }
    article-publish = {
      rate_limit = "high"
    }
    editorial-frontend = {
      rate_limit = "high"
    }
    open-public-test = {
      rate_limit = {
        test    = "medium"
        staging = "low"
        prod    = "low"
      }[local.lookup_env]
    }
    "now.sh" = {
      enabled    = local.lookup_env == "test"
      rate_limit = "medium"
    }
    cerpus = {
      enabled    = contains(["staging", "prod"], local.lookup_env)
      rate_limit = "medium"
    }
    tv2 = {
      enabled    = local.lookup_env == "prod"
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
    } if try(info.enabled, true) != false
  }
}

data "onepassword_item" "onepassword-secret" {
  for_each = { for name, info in local.consumers : name => info if try(info.enabled, true) != false }
  vault    = var.onepassword_vault_uuid
  title    = "kong-${each.key}-${local.lookup_env}"
}

resource "kubectl_manifest" "personal-client" {
  depends_on = [helm_release.kong-ingress-controller]
  for_each   = local.consumer_data
  yaml_body  = yamlencode(each.value)
}

resource "kubernetes_secret_v1" "jwt-secret" {
  for_each = { for name, info in local.consumers : name => info if try(info.enabled, true) != false }
  metadata {
    name      = "${each.key}-jwt-secret"
    namespace = local.service_namespace
    labels = {
      "konghq.com/credential" = "jwt"
    }
  }
  type = "Opaque"
  data = {
    key            = data.onepassword_item.onepassword-secret[each.key].username
    algorithm      = "RS256"
    rsa_public_key = local.public_key
    secret         = data.onepassword_item.onepassword-secret[each.key].password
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
