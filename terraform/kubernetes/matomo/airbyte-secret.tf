terraform {
  required_providers {
    onepassword = {
      source = "1Password/onepassword"
    }
    kubernetes = {
      source = "hashicorp/kubernetes"
    }
  }
}

data "onepassword_item" "airbyte-v2-auth-credentials" {
  vault = var.onepassword_vault_uuid
  title = "Airbyte Basic Auth"
}

resource "kubernetes_secret" "basic_auth_secret-v2" {
  type = "Opaque"
  metadata {
    name      = "airbyte-auth"
    namespace = local.airbyte_v2_namespace
  }
  data = {
    "auth" : data.onepassword_item.airbyte-v2-auth-credentials.section_map.htpasswd.field_map.password.value
    ".htpasswd" = data.onepassword_item.airbyte-v2-auth-credentials.section_map.htpasswd-sha1.field_map.password.value
  }
}


resource "kubernetes_secret_v1" "airbyte-v2-auth-credentials" {
  metadata {
    name      = "airbyte-auth-credentials"
    namespace = local.airbyte_v2_namespace
    labels = {
      "konghq.com/credential" = "basic-auth"
    }
  }

  data = {
    kongCredType = "basic-auth"
    username     = data.onepassword_item.airbyte-v2-auth-credentials.username
    password     = data.onepassword_item.airbyte-v2-auth-credentials.password
  }
}
