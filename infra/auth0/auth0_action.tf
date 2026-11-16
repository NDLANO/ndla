locals {
  unreplaced_script = file("${path.root}/../../../config/auth0/actions/add_roles_to_new_user.js")
  role_script       = replace(local.unreplaced_script, "// {{roleNameToId}}", jsonencode(local.role_name_to_id))
}

resource "auth0_action" "add_custom_data_to_user" {
  code    = file("${path.root}/../../../config/auth0/actions/add_custom_data_to_user.js")
  deploy  = true
  name    = "Add custom data to user"
  runtime = "node22"
  dependencies {
    name = "uid-safe"
    # renovate: datasource=npm depName=uid-safe
    version = "2.1.5"
  }
  supported_triggers {
    id      = "post-login"
    version = "v3"
  }
}

resource "auth0_action" "add_custom_data_to_access_token" {
  code    = file("${path.root}/../../../config/auth0/actions/add_custom_data_to_access_token.js")
  deploy  = true
  name    = "Add custom data to access token"
  runtime = "node22"
  supported_triggers {
    id      = "post-login"
    version = "v3"
  }
}

resource "auth0_action" "link_accounts_with_same_email_address" {
  code    = file("${path.root}/../../../config/auth0/actions/link_accounts_with_the_same_email_address.js")
  deploy  = true
  name    = "Link accounts with same email address"
  runtime = "node22"
  dependencies {
    name = "auth0"
    # renovate: datasource=npm depName=auth0
    version = "2.44.1"
  }
  supported_triggers {
    id      = "post-login"
    version = "v3"
  }
}

resource "auth0_action" "add_roles_to_new_users" {
  code    = local.role_script
  deploy  = true
  name    = "Add roles to new users"
  runtime = "node22"
  dependencies {
    name = "auth0"
    # renovate: datasource=npm depName=auth0
    version = "4.37.2"
  }
  supported_triggers {
    id      = "post-login"
    version = "v3"
  }
}

resource "auth0_trigger_actions" "post_login" {
  trigger = "post-login"
  actions {
    display_name = auth0_action.link_accounts_with_same_email_address.name
    id           = auth0_action.link_accounts_with_same_email_address.id
  }
  actions {
    display_name = auth0_action.add_custom_data_to_access_token.name
    id           = auth0_action.add_custom_data_to_access_token.id
  }
  actions {
    display_name = auth0_action.add_custom_data_to_user.name
    id           = auth0_action.add_custom_data_to_user.id
  }
  actions {
    display_name = auth0_action.add_roles_to_new_users.name
    id           = auth0_action.add_roles_to_new_users.id
  }
}
