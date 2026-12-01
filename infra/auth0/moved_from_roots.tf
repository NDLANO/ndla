# State moves from when infra/roots/auth0 wrapped this module. Remove once applied in every environment.

moved {
  from = module.auth0.auth0_action.add_custom_data_to_user
  to   = auth0_action.add_custom_data_to_user
}

moved {
  from = module.auth0.auth0_action.add_custom_data_to_access_token
  to   = auth0_action.add_custom_data_to_access_token
}

moved {
  from = module.auth0.auth0_action.link_accounts_with_same_email_address
  to   = auth0_action.link_accounts_with_same_email_address
}

moved {
  from = module.auth0.auth0_action.add_roles_to_new_users
  to   = auth0_action.add_roles_to_new_users
}

moved {
  from = module.auth0.auth0_trigger_actions.post_login
  to   = auth0_trigger_actions.post_login
}

moved {
  from = module.auth0.auth0_attack_protection.attack_protection
  to   = auth0_attack_protection.attack_protection
}

moved {
  from = module.auth0.auth0_branding.branding
  to   = auth0_branding.branding
}

moved {
  from = module.auth0.auth0_custom_domain.login_domain
  to   = auth0_custom_domain.login_domain
}

moved {
  from = module.auth0.auth0_custom_domain_verification.login_domain_verification
  to   = auth0_custom_domain_verification.login_domain_verification
}

moved {
  from = module.auth0.auth0_client_credentials.editorial_frontend
  to   = auth0_client_credentials.editorial_frontend
}

moved {
  from = module.auth0.auth0_client_credentials.content_import
  to   = auth0_client_credentials.content_import
}

moved {
  from = module.auth0.auth0_client_credentials.ndla
  to   = auth0_client_credentials.ndla
}

moved {
  from = module.auth0.auth0_client_credentials.zendesk
  to   = auth0_client_credentials.zendesk
}

moved {
  from = module.auth0.auth0_client_credentials.default_app
  to   = auth0_client_credentials.default_app
}

moved {
  from = module.auth0.auth0_client_credentials.article_publish
  to   = auth0_client_credentials.article_publish
}

moved {
  from = module.auth0.auth0_client_credentials.management_client
  to   = auth0_client_credentials.management_client
}

moved {
  from = module.auth0.auth0_client_credentials.test_client
  to   = auth0_client_credentials.test_client
}

moved {
  from = module.auth0.auth0_client_credentials.open_public_test
  to   = auth0_client_credentials.open_public_test
}

moved {
  from = module.auth0.auth0_client_credentials.now_sh
  to   = auth0_client_credentials.now_sh
}

moved {
  from = module.auth0.auth0_client_credentials.cerpus
  to   = auth0_client_credentials.cerpus
}

moved {
  from = module.auth0.auth0_client_credentials.tv2
  to   = auth0_client_credentials.tv2
}

moved {
  from = module.auth0.auth0_client_grant.test-client-management-grant
  to   = auth0_client_grant.test-client-management-grant
}

moved {
  from = module.auth0.auth0_client_grant.test-client-ndla-grant
  to   = auth0_client_grant.test-client-ndla-grant
}

moved {
  from = module.auth0.auth0_client_grant.editorial-frontend-management
  to   = auth0_client_grant.editorial-frontend-management
}

moved {
  from = module.auth0.auth0_client_grant.management-client-grant
  to   = auth0_client_grant.management-client-grant
}

moved {
  from = module.auth0.auth0_client_grant.article-publish-grant
  to   = auth0_client_grant.article-publish-grant
}

moved {
  from = module.auth0.auth0_client_grant.open-public-test-grant
  to   = auth0_client_grant.open-public-test-grant
}

moved {
  from = module.auth0.auth0_client_grant.content-import-grant
  to   = auth0_client_grant.content-import-grant
}

moved {
  from = module.auth0.auth0_client_grant.now-sh-grant
  to   = auth0_client_grant.now-sh-grant
}

moved {
  from = module.auth0.auth0_client_grant.cerpus
  to   = auth0_client_grant.cerpus
}

moved {
  from = module.auth0.auth0_client_grant.tv2
  to   = auth0_client_grant.tv2
}

moved {
  from = module.auth0.auth0_client.article_publish
  to   = auth0_client.article_publish
}

moved {
  from = module.auth0.auth0_client.management_client
  to   = auth0_client.management_client
}

moved {
  from = module.auth0.auth0_client.ndla
  to   = auth0_client.ndla
}

moved {
  from = module.auth0.auth0_client.content_import
  to   = auth0_client.content_import
}

moved {
  from = module.auth0.auth0_client.now_sh
  to   = auth0_client.now_sh
}

moved {
  from = module.auth0.auth0_client.editorial_frontend
  to   = auth0_client.editorial_frontend
}

moved {
  from = module.auth0.auth0_client.zendesk
  to   = auth0_client.zendesk
}

moved {
  from = module.auth0.auth0_client.default_app
  to   = auth0_client.default_app
}

moved {
  from = module.auth0.auth0_client.open_public_test
  to   = auth0_client.open_public_test
}

moved {
  from = module.auth0.auth0_client.test_client
  to   = auth0_client.test_client
}

moved {
  from = module.auth0.auth0_client.cerpus
  to   = auth0_client.cerpus
}

moved {
  from = module.auth0.auth0_client.tv2
  to   = auth0_client.tv2
}

moved {
  from = module.auth0.auth0_connection_clients.google_oauth2
  to   = auth0_connection_clients.google_oauth2
}

moved {
  from = module.auth0.auth0_connection_clients.username_password_authentication
  to   = auth0_connection_clients.username_password_authentication
}

moved {
  from = module.auth0.auth0_connection.google_oauth2
  to   = auth0_connection.google_oauth2
}

moved {
  from = module.auth0.auth0_connection.username_password_authentication
  to   = auth0_connection.username_password_authentication
}

moved {
  from = module.auth0.auth0_guardian.guardian
  to   = auth0_guardian.guardian
}

moved {
  from = module.auth0.auth0_pages.pages
  to   = auth0_pages.pages
}

moved {
  from = module.auth0.auth0_prompt.prompts
  to   = auth0_prompt.prompts
}

moved {
  from = module.auth0.auth0_resource_server_scopes.ndla_system_auth
  to   = auth0_resource_server_scopes.ndla_system_auth
}

moved {
  from = module.auth0.auth0_resource_server.auth0_management_api
  to   = auth0_resource_server.auth0_management_api
}

moved {
  from = module.auth0.auth0_resource_server.ndla_system_auth
  to   = auth0_resource_server.ndla_system_auth
}

moved {
  from = module.auth0.auth0_role_permissions.ai_users
  to   = auth0_role_permissions.ai_users
}

moved {
  from = module.auth0.auth0_role_permissions.image_batch_users
  to   = auth0_role_permissions.image_batch_users
}

moved {
  from = module.auth0.auth0_role_permissions.knowit
  to   = auth0_role_permissions.knowit
}

moved {
  from = module.auth0.auth0_role_permissions.edlib_admin
  to   = auth0_role_permissions.edlib_admin
}

moved {
  from = module.auth0.auth0_role_permissions.cerpus
  to   = auth0_role_permissions.cerpus
}

moved {
  from = module.auth0.auth0_role_permissions.bouvet
  to   = auth0_role_permissions.bouvet
}

moved {
  from = module.auth0.auth0_role_permissions.testusers
  to   = auth0_role_permissions.testusers
}

moved {
  from = module.auth0.auth0_role_permissions.editors
  to   = auth0_role_permissions.editors
}

moved {
  from = module.auth0.auth0_role_permissions.advisers
  to   = auth0_role_permissions.advisers
}

moved {
  from = module.auth0.auth0_role_permissions.admins
  to   = auth0_role_permissions.admins
}

moved {
  from = module.auth0.auth0_role_permissions.evry
  to   = auth0_role_permissions.evry
}

moved {
  from = module.auth0.auth0_role_permissions.publishers
  to   = auth0_role_permissions.publishers
}

moved {
  from = module.auth0.auth0_role.ai_users
  to   = auth0_role.ai_users
}

moved {
  from = module.auth0.auth0_role.image_batch_users
  to   = auth0_role.image_batch_users
}

moved {
  from = module.auth0.auth0_role.editors
  to   = auth0_role.editors
}

moved {
  from = module.auth0.auth0_role.knowit
  to   = auth0_role.knowit
}

moved {
  from = module.auth0.auth0_role.admins
  to   = auth0_role.admins
}

moved {
  from = module.auth0.auth0_role.edlib_admin
  to   = auth0_role.edlib_admin
}

moved {
  from = module.auth0.auth0_role.testusers
  to   = auth0_role.testusers
}

moved {
  from = module.auth0.auth0_role.bouvet
  to   = auth0_role.bouvet
}

moved {
  from = module.auth0.auth0_role.advisers
  to   = auth0_role.advisers
}

moved {
  from = module.auth0.auth0_role.publishers
  to   = auth0_role.publishers
}

moved {
  from = module.auth0.auth0_role.evry
  to   = auth0_role.evry
}

moved {
  from = module.auth0.auth0_role.cerpus
  to   = auth0_role.cerpus
}

moved {
  from = module.auth0.auth0_tenant.tenant
  to   = auth0_tenant.tenant
}

moved {
  from = module.auth0.terraform_data.users_data
  to   = terraform_data.users_data
}
