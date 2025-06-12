resource "auth0_client_grant" "test-client-management-grant" {
  count     = var.env_name == "test" ? 1 : 0
  audience  = auth0_resource_server.auth0_management_api.identifier
  client_id = auth0_client.test_client.client_id
  scopes    = ["read:users"]
}

resource "auth0_client_grant" "test-client-ndla-grant" {
  audience  = auth0_resource_server.ndla_system_auth.identifier
  client_id = auth0_client.test_client.client_id
  scopes = {
    test    = ["articles:publish", "articles:write", "audio:write", "concept:admin", "concept:write", "drafts:admin", "drafts:publish", "drafts:write", "frontpage:write", "frontpage:admin", "images:write", "learningpath:admin", "learningpath:publish", "learningpath:write", "taxonomy:admin", "taxonomy:write"]
    staging = ["articles:publish", "articles:write", "audio:write", "concept:admin", "concept:write", "drafts:admin", "drafts:publish", "drafts:write", "frontpage:write", "frontpage:admin", "images:write", "learningpath:admin", "learningpath:publish", "learningpath:write", "taxonomy:admin", "taxonomy:write"]
    prod    = []
  }[var.env_name]
}

resource "auth0_client_grant" "editorial-frontend-ndla" {
  audience  = auth0_resource_server.ndla_system_auth.identifier
  client_id = auth0_client.editorial_frontend.client_id
  scopes = {
    test    = ["concept:write", "drafts:admin", "drafts:html", "drafts:write", "taxonomy:admin", "frontpage:write"]
    staging = []
    prod    = []
  }[var.env_name]
}

resource "auth0_client_grant" "editorial-frontend-management" {
  audience  = auth0_resource_server.auth0_management_api.identifier
  client_id = auth0_client.editorial_frontend.client_id
  scopes = {
    test    = ["read:users", "read:user_idp_tokens"]
    staging = ["read:users", "read:user_idp_tokens"]
    prod    = ["read:users", "read:user_idp_tokens"]
  }[var.env_name]
}

resource "auth0_client_grant" "learningpath-frontend-ndla" {
  client_id = auth0_client.learningpath_frontend.client_id
  audience  = auth0_resource_server.ndla_system_auth.identifier
  scopes = {
    test    = []
    staging = []
    prod    = []
  }[var.env_name]
}

resource "auth0_client_grant" "learningpath-frontend-management" {
  client_id = auth0_client.learningpath_frontend.client_id
  audience  = auth0_resource_server.auth0_management_api.identifier
  scopes = {
    test    = ["read:users", "read:user_idp_tokens"]
    staging = ["read:users", "read:user_idp_tokens"]
    prod    = ["read:users", "read:user_idp_tokens"]
  }[var.env_name]
}

resource "auth0_client_grant" "management-client-grant" {
  client_id = auth0_client.management_client.client_id
  audience  = auth0_resource_server.auth0_management_api.identifier
  scopes = {
    test    = ["read:client_grants", "create:client_grants", "delete:client_grants", "update:client_grants", "create:users", "delete:users", "read:users", "update:users", "read:clients", "update:clients", "delete:clients", "create:clients", "read:client_keys", "update:client_keys", "delete:client_keys", "create:client_keys", "read:connections", "update:connections", "delete:connections", "create:connections", "read:resource_servers", "update:resource_servers", "delete:resource_servers", "create:resource_servers", "read:rules", "update:rules", "delete:rules", "create:rules", "read:rules_configs", "update:rules_configs", "delete:rules_configs", "read:hooks", "update:hooks", "delete:hooks", "create:hooks", "read:actions", "update:actions", "delete:actions", "create:actions", "read:email_provider", "update:email_provider", "delete:email_provider", "create:email_provider", "read:tenant_settings", "update:tenant_settings", "read:grants", "delete:grants", "read:guardian_factors", "update:guardian_factors", "read:custom_domains", "delete:custom_domains", "create:custom_domains", "update:custom_domains", "read:email_templates", "create:email_templates", "update:email_templates", "read:mfa_policies", "update:mfa_policies", "read:roles", "create:roles", "delete:roles", "update:roles", "read:prompts", "update:prompts", "read:branding", "update:branding", "delete:role_members", "read:attack_protection", "update:attack_protection", "read:organizations", "update:organizations", "create:organizations", "delete:organizations", "create:organization_connections", "read:organization_connections", "update:organization_connections", "delete:organization_connections"]
    staging = ["read:client_grants", "create:client_grants", "delete:client_grants", "update:client_grants", "create:users", "delete:users", "read:users", "update:users", "read:clients", "update:clients", "delete:clients", "create:clients", "read:client_keys", "update:client_keys", "delete:client_keys", "create:client_keys", "read:connections", "update:connections", "delete:connections", "create:connections", "read:resource_servers", "update:resource_servers", "delete:resource_servers", "create:resource_servers", "read:rules", "update:rules", "delete:rules", "create:rules", "read:rules_configs", "update:rules_configs", "delete:rules_configs", "read:hooks", "update:hooks", "delete:hooks", "create:hooks", "read:actions", "update:actions", "delete:actions", "create:actions", "read:email_provider", "update:email_provider", "delete:email_provider", "create:email_provider", "read:tenant_settings", "update:tenant_settings", "read:grants", "delete:grants", "read:guardian_factors", "update:guardian_factors", "read:custom_domains", "delete:custom_domains", "create:custom_domains", "update:custom_domains", "read:email_templates", "create:email_templates", "update:email_templates", "read:mfa_policies", "update:mfa_policies", "read:roles", "create:roles", "delete:roles", "update:roles", "read:prompts", "update:prompts", "read:branding", "update:branding", "delete:role_members", "read:attack_protection", "update:attack_protection", "read:organizations", "update:organizations", "create:organizations", "delete:organizations", "create:organization_connections", "read:organization_connections", "update:organization_connections", "delete:organization_connections"]
    prod    = ["read:client_grants", "create:client_grants", "delete:client_grants", "update:client_grants", "create:users", "delete:users", "read:users", "update:users", "read:clients", "update:clients", "delete:clients", "create:clients", "read:client_keys", "update:client_keys", "delete:client_keys", "create:client_keys", "read:connections", "update:connections", "delete:connections", "create:connections", "read:resource_servers", "update:resource_servers", "delete:resource_servers", "create:resource_servers", "read:rules", "update:rules", "delete:rules", "create:rules", "read:rules_configs", "update:rules_configs", "delete:rules_configs", "read:hooks", "update:hooks", "delete:hooks", "create:hooks", "read:actions", "update:actions", "delete:actions", "create:actions", "read:email_provider", "update:email_provider", "delete:email_provider", "create:email_provider", "read:tenant_settings", "update:tenant_settings", "read:grants", "delete:grants", "read:guardian_factors", "update:guardian_factors", "read:custom_domains", "delete:custom_domains", "create:custom_domains", "update:custom_domains", "read:email_templates", "create:email_templates", "update:email_templates", "read:mfa_policies", "update:mfa_policies", "read:roles", "create:roles", "delete:roles", "update:roles", "read:prompts", "update:prompts", "read:branding", "update:branding", "delete:role_members", "read:attack_protection", "update:attack_protection", "read:organizations", "update:organizations", "create:organizations", "delete:organizations", "create:organization_connections", "read:organization_connections", "update:organization_connections", "delete:organization_connections"]
  }[var.env_name]
}

resource "auth0_client_grant" "article-publish-grant" {
  client_id = auth0_client.article_publish.client_id
  audience  = auth0_resource_server.ndla_system_auth.identifier
  scopes    = ["articles:publish", "articles:write", "concept:write", "drafts:admin", "drafts:publish", "drafts:write", "taxonomy:write"]
}

resource "auth0_client_grant" "open-public-test-grant" {
  audience  = auth0_resource_server.ndla_system_auth.identifier
  client_id = auth0_client.open_public_test.client_id
  scopes = {
    test    = ["articles:write", "concept:write", "concept:admin", "drafts:admin", "drafts:html", "drafts:publish", "drafts:write", "taxonomy:admin", "taxonomy:write", "frontpage:write", "frontpage:admin"]
    staging = []
    prod    = []
  }[var.env_name]
}

resource "auth0_client_grant" "content-import-grant" {
  audience  = auth0_resource_server.ndla_system_auth.identifier
  client_id = auth0_client.content_import.client_id
  scopes    = ["articles:publish", "articles:write", "audio:write", "concept:write", "concept:admin", "drafts:admin", "drafts:publish", "drafts:write", "images:write", "learningpath:admin", "learningpath:publish", "learningpath:write", "taxonomy:admin", "taxonomy:write"]
}

resource "auth0_client_grant" "now-sh-grant" {
  count     = var.env_name == "test" ? 1 : 0
  audience  = auth0_resource_server.ndla_system_auth.identifier
  client_id = auth0_client.now_sh[count.index].client_id
  scopes    = []
}

resource "auth0_client_grant" "cerpus" {
  count     = contains(["staging", "prod"], var.env_name) ? 1 : 0
  audience  = auth0_resource_server.ndla_system_auth.identifier
  client_id = auth0_client.cerpus[count.index].client_id
  scopes    = []
}

resource "auth0_client_grant" "tv2" {
  count     = var.env_name == "prod" ? 1 : 0
  audience  = auth0_resource_server.ndla_system_auth.identifier
  client_id = auth0_client.tv2[count.index].client_id
  scopes    = []
}


