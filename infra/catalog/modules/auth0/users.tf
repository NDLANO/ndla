data "onepassword_item" "auth0_role_emails" {
  vault = data.onepassword_vault.ndla-vault.uuid
  title = "AUTH0_ROLE_EMAILS"
}

locals {
  role_emails = jsondecode(nonsensitive(data.onepassword_item.auth0_role_emails.note_value))

  role_name_to_id = {
    admins = {
      id          = auth0_role.admins.id
      permissions = auth0_role_permissions.admins.permissions.*.name
      emails      = local.role_emails["admins"]
    }
    edlib-admin = {
      id          = auth0_role.edlib_admin.id
      permissions = auth0_role_permissions.edlib_admin.permissions.*.name
      emails      = local.role_emails["edlib-admin"]
    }
    ai_users = {
      id          = auth0_role.ai_users.id
      permissions = auth0_role_permissions.ai_users.permissions.*.name
      emails      = local.role_emails["ai_users"]
    }
    image_batch_users = {
      id          = auth0_role.image_batch_users.id
      permissions = auth0_role_permissions.image_batch_users.permissions.*.name
      emails      = local.role_emails["image_batch_users"]
    }
    publishers = {
      id          = auth0_role.publishers.id
      permissions = auth0_role_permissions.publishers.permissions.*.name
      emails      = local.role_emails["publishers"]
    }
    advisers = {
      id          = auth0_role.advisers.id
      permissions = auth0_role_permissions.advisers.permissions.*.name
      emails      = local.role_emails["advisers"]
    }
    editors = {
      id          = auth0_role.editors.id
      permissions = auth0_role_permissions.editors.permissions.*.name
      emails      = local.role_emails["editors"]
    }
    knowit = {
      id          = auth0_role.knowit.id
      permissions = auth0_role_permissions.knowit.permissions.*.name
      emails      = local.role_emails["knowit"]
    }
    cerpus = {
      id          = auth0_role.cerpus.id
      permissions = auth0_role_permissions.cerpus.permissions.*.name
      emails      = local.role_emails["cerpus"]
    }
    bouvet = {
      id          = auth0_role.bouvet.id
      permissions = auth0_role_permissions.bouvet.permissions.*.name
      emails      = local.role_emails["bouvet"]
    }
    evry = {
      id          = auth0_role.evry.id
      permissions = auth0_role_permissions.evry.permissions.*.name
      emails      = local.role_emails["evry"]
    }
    testusers = {
      id          = auth0_role.testusers.id
      permissions = auth0_role_permissions.testusers.permissions.*.name
      emails      = local.role_emails["testusers"]
    }
  }
}

resource "terraform_data" "users_data" {
  input = local.role_name_to_id
}
