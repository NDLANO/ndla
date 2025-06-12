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
