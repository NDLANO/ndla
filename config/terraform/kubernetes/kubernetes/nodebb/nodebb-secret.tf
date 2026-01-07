terraform {
  required_providers {
    onepassword = {
      source  = "1Password/onepassword"
      version = "2.2.0"
    }
  }
}


data "onepassword_item" "nodebb_admin_login" {
  vault = var.onepassword_vault_uuid
  title = "Grupper (NodeBB)"
}

data "onepassword_item" "nodebb-secret" {
  vault = var.onepassword_vault_uuid
  title = "nodebb-config-secret"
}

resource "kubernetes_secret" "nodebb-admin-secret" {
  metadata {
    name = "nodebb-admin-secret"
  }

  data = {
  }

  type = "Opaque"
}
