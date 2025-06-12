resource "auth0_resource_server_scopes" "auth0_management_api" {
  resource_server_identifier = {
    test    = "https://ndla-test.eu.auth0.com/api/v2/"
    staging = "https://ndla-staging.eu.auth0.com/api/v2/"
    prod    = "https://ndla.eu.auth0.com/api/v2/"
  }[var.env_name]

  scopes {
    description = "Blacklist Tokens"
    name        = "blacklist:tokens"
  }
  scopes {
    description = "Configure new custom domains"
    name        = "create:custom_domains"
  }
  scopes {
    description = "Create Actions"
    name        = "create:actions"
  }
  scopes {
    description = "Create Authentication Methods"
    name        = "create:authentication_methods"
  }
  scopes {
    description = "Create Client Credentials"
    name        = "create:client_credentials"
  }
  scopes {
    description = "Create Client Grants"
    name        = "create:client_grants"
  }
  scopes {
    description = "Create Client Keys"
    name        = "create:client_keys"
  }
  scopes {
    description = "Create Clients"
    name        = "create:clients"
  }
  scopes {
    description = "Create Connections"
    name        = "create:connections"
  }
  scopes {
    description = "Create Custom User Blocks"
    name        = "create:user_custom_blocks"
  }
  scopes {
    description = "Create Customer Provided Public Signing Keys"
    name        = "create:custom_signing_keys"
  }
  scopes {
    description = "Create Device Credentials"
    name        = "create:device_credentials"
  }
  scopes {
    description = "Create Email Provider"
    name        = "create:email_provider"
  }
  scopes {
    description = "Create Event Streams"
    name        = "create:event_streams"
  }
  scopes {
    description = "Create Flows Vault connections"
    name        = "create:flows_vault_connections"
  }
  scopes {
    description = "Create Flows"
    name        = "create:flows"
  }
  scopes {
    description = "Create Forms"
    name        = "create:forms"
  }
  scopes {
    description = "Create Hooks"
    name        = "create:hooks"
  }
  scopes {
    description = "Create Network ACLs"
    name        = "create:network_acls"
  }
  scopes {
    description = "Create Organization Client Grants"
    name        = "create:organization_client_grants"
  }
  scopes {
    description = "Create Organizations"
    name        = "create:organizations"
  }
  scopes {
    description = "Create Resource Servers"
    name        = "create:resource_servers"
  }
  scopes {
    description = "Create Rules"
    name        = "create:rules"
  }
  scopes {
    description = "Create SCIM configuration"
    name        = "create:scim_config"
  }
  scopes {
    description = "Create SCIM token"
    name        = "create:scim_token"
  }
  scopes {
    description = "Create SSO Access Tickets"
    name        = "create:sso_access_tickets"
  }
  scopes {
    description = "Create Self Service Profiles"
    name        = "create:self_service_profiles"
  }
  scopes {
    description = "Create Shields"
    name        = "create:shields"
  }
  scopes {
    description = "Create User Attribute Profiles"
    name        = "create:user_attribute_profiles"
  }
  scopes {
    description = "Create User Tickets"
    name        = "create:user_tickets"
  }
  scopes {
    description = "Create Users App Metadata"
    name        = "create:users_app_metadata"
  }
  scopes {
    description = "Create Users"
    name        = "create:users"
  }
  scopes {
    description = "Create Verifiable Digital Credential Templates"
    name        = "create:vdcs_templates"
  }
  scopes {
    description = "Create a Phone Notification Provider"
    name        = "create:phone_providers"
  }
  scopes {
    description = "Create a Phone Notification Template"
    name        = "create:phone_templates"
  }
  scopes {
    description = "Create email templates"
    name        = "create:email_templates"
  }
  scopes {
    description = "Create encryption keys"
    name        = "create:encryption_keys"
  }
  scopes {
    description = "Create enrollment tickets for Guardian"
    name        = "create:guardian_enrollment_tickets"
  }
  scopes {
    description = "Create log_streams"
    name        = "create:log_streams"
  }
  scopes {
    description = "Create organization connections"
    name        = "create:organization_connections"
  }
  scopes {
    description = "Create organization invitations"
    name        = "create:organization_invitations"
  }
  scopes {
    description = "Create organization member roles"
    name        = "create:organization_member_roles"
  }
  scopes {
    description = "Create organization members"
    name        = "create:organization_members"
  }
  scopes {
    description = "Create password checking jobs"
    name        = "create:passwords_checking_job"
  }
  scopes {
    description = "Create role members"
    name        = "create:role_members"
  }
  scopes {
    description = "Create roles"
    name        = "create:roles"
  }
  scopes {
    description = "Create signing keys"
    name        = "create:signing_keys"
  }
  scopes {
    description = "Delete Actions"
    name        = "delete:actions"
  }
  scopes {
    description = "Delete Anomaly Detection Blocks"
    name        = "delete:anomaly_blocks"
  }
  scopes {
    description = "Delete Authentication Methods"
    name        = "delete:authentication_methods"
  }
  scopes {
    description = "Delete Client Grants"
    name        = "delete:client_grants"
  }
  scopes {
    description = "Delete Client Keys"
    name        = "delete:client_keys"
  }
  scopes {
    description = "Delete Clients"
    name        = "delete:clients"
  }
  scopes {
    description = "Delete Connections"
    name        = "delete:connections"
  }
  scopes {
    description = "Delete Custom User Blocks"
    name        = "delete:user_custom_blocks"
  }
  scopes {
    description = "Delete Customer Provided Public Signing Keys"
    name        = "delete:custom_signing_keys"
  }
  scopes {
    description = "Delete Device Credentials"
    name        = "delete:device_credentials"
  }
  scopes {
    description = "Delete Email Provider"
    name        = "delete:email_provider"
  }
  scopes {
    description = "Delete Event Streams"
    name        = "delete:event_streams"
  }
  scopes {
    description = "Delete Federated Connections Tokensets belonging to a user"
    name        = "delete:federated_connections_tokens"
  }
  scopes {
    description = "Delete Flows Executions"
    name        = "delete:flows_executions"
  }
  scopes {
    description = "Delete Flows Vault connections"
    name        = "delete:flows_vault_connections"
  }
  scopes {
    description = "Delete Flows"
    name        = "delete:flows"
  }
  scopes {
    description = "Delete Forms"
    name        = "delete:forms"
  }
  scopes {
    description = "Delete Guardian enrollments"
    name        = "delete:guardian_enrollments"
  }
  scopes {
    description = "Delete Hooks"
    name        = "delete:hooks"
  }
  scopes {
    description = "Delete Network ACLs"
    name        = "delete:network_acls"
  }
  scopes {
    description = "Delete Organization Client Grants"
    name        = "delete:organization_client_grants"
  }
  scopes {
    description = "Delete Organizations"
    name        = "delete:organizations"
  }
  scopes {
    description = "Delete Refresh Tokens"
    name        = "delete:refresh_tokens"
  }
  scopes {
    description = "Delete Resource Servers"
    name        = "delete:resource_servers"
  }
  scopes {
    description = "Delete Rules Configs"
    name        = "delete:rules_configs"
  }
  scopes {
    description = "Delete Rules"
    name        = "delete:rules"
  }
  scopes {
    description = "Delete SCIM configuration"
    name        = "delete:scim_config"
  }
  scopes {
    description = "Delete SCIM token"
    name        = "delete:scim_token"
  }
  scopes {
    description = "Delete SSO Access Tickets"
    name        = "delete:sso_access_tickets"
  }
  scopes {
    description = "Delete Self Service Profiles"
    name        = "delete:self_service_profiles"
  }
  scopes {
    description = "Delete Sessions"
    name        = "delete:sessions"
  }
  scopes {
    description = "Delete Shields"
    name        = "delete:shields"
  }
  scopes {
    description = "Delete User Attribute Profiles"
    name        = "delete:user_attribute_profiles"
  }
  scopes {
    description = "Delete User Grants"
    name        = "delete:grants"
  }
  scopes {
    description = "Delete Users App Metadata"
    name        = "delete:users_app_metadata"
  }
  scopes {
    description = "Delete Users"
    name        = "delete:users"
  }
  scopes {
    description = "Delete Verifiable Digital Credential Templates"
    name        = "delete:vdcs_templates"
  }
  scopes {
    description = "Delete a Phone Notification Provider"
    name        = "delete:phone_providers"
  }
  scopes {
    description = "Delete a Phone Notification Template"
    name        = "delete:phone_templates"
  }
  scopes {
    description = "Delete branding settings"
    name        = "delete:branding"
  }
  scopes {
    description = "Delete custom domains configurations"
    name        = "delete:custom_domains"
  }
  scopes {
    description = "Delete encryption keys"
    name        = "delete:encryption_keys"
  }
  scopes {
    description = "Delete log_streams"
    name        = "delete:log_streams"
  }
  scopes {
    description = "Delete organization connections"
    name        = "delete:organization_connections"
  }
  scopes {
    description = "Delete organization invitations"
    name        = "delete:organization_invitations"
  }
  scopes {
    description = "Delete organization member roles"
    name        = "delete:organization_member_roles"
  }
  scopes {
    description = "Delete organization members"
    name        = "delete:organization_members"
  }
  scopes {
    description = "Delete roles"
    name        = "delete:roles"
  }
  scopes {
    description = "Deletes password checking job and all its resources"
    name        = "delete:passwords_checking_job"
  }
  scopes {
    description = "List Federated Connections Tokensets belonging to a user"
    name        = "read:federated_connections_tokens"
  }
  scopes {
    description = "Read Actions"
    name        = "read:actions"
  }
  scopes {
    description = "Read Anomaly Detection Blocks"
    name        = "read:anomaly_blocks"
  }
  scopes {
    description = "Read Authentication Methods"
    name        = "read:authentication_methods"
  }
  scopes {
    description = "Read Client Credentials"
    name        = "read:client_credentials"
  }
  scopes {
    description = "Read Client Grants"
    name        = "read:client_grants"
  }
  scopes {
    description = "Read Client Keys"
    name        = "read:client_keys"
  }
  scopes {
    description = "Read Clients"
    name        = "read:clients"
  }
  scopes {
    description = "Read Connections Options"
    name        = "read:connections_options"
  }
  scopes {
    description = "Read Connections"
    name        = "read:connections"
  }
  scopes {
    description = "Read Custom User Blocks"
    name        = "read:user_custom_blocks"
  }
  scopes {
    description = "Read Customer Provided Public Signing Keys"
    name        = "read:custom_signing_keys"
  }
  scopes {
    description = "Read Device Credentials"
    name        = "read:device_credentials"
  }
  scopes {
    description = "Read Email Provider"
    name        = "read:email_provider"
  }
  scopes {
    description = "Read Event Streams"
    name        = "read:event_streams"
  }
  scopes {
    description = "Read Flows Executions"
    name        = "read:flows_executions"
  }
  scopes {
    description = "Read Flows Vault connections"
    name        = "read:flows_vault_connections"
  }
  scopes {
    description = "Read Flows Vault items"
    name        = "read:flows_vault"
  }
  scopes {
    description = "Read Flows"
    name        = "read:flows"
  }
  scopes {
    description = "Read Forms"
    name        = "read:forms"
  }
  scopes {
    description = "Read Guardian enrollments"
    name        = "read:guardian_enrollments"
  }
  scopes {
    description = "Read Guardian factors configuration"
    name        = "read:guardian_factors"
  }
  scopes {
    description = "Read Hooks"
    name        = "read:hooks"
  }
  scopes {
    description = "Read Insights"
    name        = "read:insights"
  }
  scopes {
    description = "Read Logs"
    name        = "read:logs"
  }
  scopes {
    description = "Read Multifactor Authentication policies"
    name        = "read:mfa_policies"
  }
  scopes {
    description = "Read Network ACLs"
    name        = "read:network_acls"
  }
  scopes {
    description = "Read Organization Client Grants"
    name        = "read:organization_client_grants"
  }
  scopes {
    description = "Read Organizations"
    name        = "read:organizations"
  }
  scopes {
    description = "Read Refresh Tokens"
    name        = "read:refresh_tokens"
  }
  scopes {
    description = "Read Resource Servers"
    name        = "read:resource_servers"
  }
  scopes {
    description = "Read Rules Configs"
    name        = "read:rules_configs"
  }
  scopes {
    description = "Read Rules"
    name        = "read:rules"
  }
  scopes {
    description = "Read SCIM configuration"
    name        = "read:scim_config"
  }
  scopes {
    description = "Read SCIM token"
    name        = "read:scim_token"
  }
  scopes {
    description = "Read Self Service Profile Custom Texts"
    name        = "read:self_service_profile_custom_texts"
  }
  scopes {
    description = "Read Self Service Profiles"
    name        = "read:self_service_profiles"
  }
  scopes {
    description = "Read Sessions"
    name        = "read:sessions"
  }
  scopes {
    description = "Read Shields"
    name        = "read:shields"
  }
  scopes {
    description = "Read Stats"
    name        = "read:stats"
  }
  scopes {
    description = "Read Tenant Settings"
    name        = "read:tenant_settings"
  }
  scopes {
    description = "Read Triggers"
    name        = "read:triggers"
  }
  scopes {
    description = "Read User Attribute Profiles"
    name        = "read:user_attribute_profiles"
  }
  scopes {
    description = "Read User Grants"
    name        = "read:grants"
  }
  scopes {
    description = "Read Users App Metadata"
    name        = "read:users_app_metadata"
  }
  scopes {
    description = "Read Users IDP tokens"
    name        = "read:user_idp_tokens"
  }
  scopes {
    description = "Read Users"
    name        = "read:users"
  }
  scopes {
    description = "Read Verifiable Digital Credential Templates"
    name        = "read:vdcs_templates"
  }
  scopes {
    description = "Read a Phone Notification Provider"
    name        = "read:phone_providers"
  }
  scopes {
    description = "Read a Phone Notification Template"
    name        = "read:phone_templates"
  }
  scopes {
    description = "Read attack protection"
    name        = "read:attack_protection"
  }
  scopes {
    description = "Read branding settings"
    name        = "read:branding"
  }
  scopes {
    description = "Read custom domains configurations"
    name        = "read:custom_domains"
  }
  scopes {
    description = "Read email templates"
    name        = "read:email_templates"
  }
  scopes {
    description = "Read encryption keys"
    name        = "read:encryption_keys"
  }
  scopes {
    description = "Read entitlements"
    name        = "read:entitlements"
  }
  scopes {
    description = "Read entity limits"
    name        = "read:limits"
  }
  scopes {
    description = "Read event deliveries on an event stream"
    name        = "read:event_deliveries"
  }
  scopes {
    description = "Read log_streams"
    name        = "read:log_streams"
  }
  scopes {
    description = "Read logs relating to users"
    name        = "read:logs_users"
  }
  scopes {
    description = "Read organization connections"
    name        = "read:organization_connections"
  }
  scopes {
    description = "Read organization invitations"
    name        = "read:organization_invitations"
  }
  scopes {
    description = "Read organization member roles"
    name        = "read:organization_member_roles"
  }
  scopes {
    description = "Read organization members"
    name        = "read:organization_members"
  }
  scopes {
    description = "Read organization summary"
    name        = "read:organizations_summary"
  }
  scopes {
    description = "Read prompts settings"
    name        = "read:prompts"
  }
  scopes {
    description = "Read role members"
    name        = "read:role_members"
  }
  scopes {
    description = "Read roles"
    name        = "read:roles"
  }
  scopes {
    description = "Read signing keys"
    name        = "read:signing_keys"
  }
  scopes {
    description = "Redeliver event(s) on an event stream"
    name        = "update:event_deliveries"
  }
  scopes {
    description = "Update Actions"
    name        = "update:actions"
  }
  scopes {
    description = "Update Authentication Methods"
    name        = "update:authentication_methods"
  }
  scopes {
    description = "Update Client Credentials"
    name        = "update:client_credentials"
  }
  scopes {
    description = "Update Client Grants"
    name        = "update:client_grants"
  }
  scopes {
    description = "Update Client Keys"
    name        = "update:client_keys"
  }
  scopes {
    description = "Update Clients"
    name        = "update:clients"
  }
  scopes {
    description = "Update Connections Options"
    name        = "update:connections_options"
  }
  scopes {
    description = "Update Connections"
    name        = "update:connections"
  }
  scopes {
    description = "Update Customer Provided Public Signing Keys"
    name        = "update:custom_signing_keys"
  }
  scopes {
    description = "Update Device Credentials"
    name        = "update:device_credentials"
  }
  scopes {
    description = "Update Email Provider"
    name        = "update:email_provider"
  }
  scopes {
    description = "Update Event Streams"
    name        = "update:event_streams"
  }
  scopes {
    description = "Update Flows Vault connections"
    name        = "update:flows_vault_connections"
  }
  scopes {
    description = "Update Flows"
    name        = "update:flows"
  }
  scopes {
    description = "Update Forms"
    name        = "update:forms"
  }
  scopes {
    description = "Update Guardian factors"
    name        = "update:guardian_factors"
  }
  scopes {
    description = "Update Hooks"
    name        = "update:hooks"
  }
  scopes {
    description = "Update Multifactor Authentication policies"
    name        = "update:mfa_policies"
  }
  scopes {
    description = "Update Network ACLs"
    name        = "update:network_acls"
  }
  scopes {
    description = "Update Organizations"
    name        = "update:organizations"
  }
  scopes {
    description = "Update Resource Servers"
    name        = "update:resource_servers"
  }
  scopes {
    description = "Update Rules Configs"
    name        = "update:rules_configs"
  }
  scopes {
    description = "Update Rules"
    name        = "update:rules"
  }
  scopes {
    description = "Update SCIM configuration"
    name        = "update:scim_config"
  }
  scopes {
    description = "Update Self Service Profile Custom Texts"
    name        = "update:self_service_profile_custom_texts"
  }
  scopes {
    description = "Update Self Service Profiles"
    name        = "update:self_service_profiles"
  }
  scopes {
    description = "Update Shields"
    name        = "update:shields"
  }
  scopes {
    description = "Update Tenant Settings"
    name        = "update:tenant_settings"
  }
  scopes {
    description = "Update Triggers"
    name        = "update:triggers"
  }
  scopes {
    description = "Update User Attribute Profiles"
    name        = "update:user_attribute_profiles"
  }
  scopes {
    description = "Update Users App Metadata"
    name        = "update:users_app_metadata"
  }
  scopes {
    description = "Update Users"
    name        = "update:users"
  }
  scopes {
    description = "Update Verifiable Digital Credential Templates"
    name        = "update:vdcs_templates"
  }
  scopes {
    description = "Update a Phone Notification Provider"
    name        = "update:phone_providers"
  }
  scopes {
    description = "Update a Phone Notification Template"
    name        = "update:phone_templates"
  }
  scopes {
    description = "Update attack protection"
    name        = "update:attack_protection"
  }
  scopes {
    description = "Update branding settings"
    name        = "update:branding"
  }
  scopes {
    description = "Update custom domain configurations"
    name        = "update:custom_domains"
  }
  scopes {
    description = "Update email templates"
    name        = "update:email_templates"
  }
  scopes {
    description = "Update encryption keys"
    name        = "update:encryption_keys"
  }
  scopes {
    description = "Update entity limits"
    name        = "update:limits"
  }
  scopes {
    description = "Update log_streams"
    name        = "update:log_streams"
  }
  scopes {
    description = "Update organization connections"
    name        = "update:organization_connections"
  }
  scopes {
    description = "Update prompts settings"
    name        = "update:prompts"
  }
  scopes {
    description = "Update role members"
    name        = "delete:role_members"
  }
  scopes {
    description = "Update roles"
    name        = "update:roles"
  }
  scopes {
    description = "Update signing keys"
    name        = "update:signing_keys"
  }
  scopes {
    description = "delete Client Credentials"
    name        = "delete:client_credentials"
  }
  scopes {
    description = "Create connection keys"
    name        = "create:connections_keys"
  }
  scopes {
    description = "Read connection keys"
    name        = "read:connections_keys"
  }
  scopes {
    description = "Update connection keys"
    name        = "update:connections_keys"
  }
}

resource "auth0_resource_server_scopes" "ndla_system_auth" {
  resource_server_identifier = "ndla_system"
  scopes {
    description = "Access to advanced AI features"
    name        = "ai:access"
  }
  scopes {
    description = "Access to be set as responsible for concept"
    name        = "concept:responsible"
  }
  scopes {
    description = "Access to be set as responsible for draft"
    name        = "drafts:responsible"
  }
  scopes {
    description = "Access to create and edit frontpage and about-NDLA menu"
    name        = "frontpage:admin"
  }
  scopes {
    description = "Access to create and edit subject pages"
    name        = "frontpage:write"
  }
  scopes {
    description = "Access to publish a draft article"
    name        = "drafts:publish"
  }
  scopes {
    description = "Access to publish articles to article-api via draft-api"
    name        = "articles:publish"
  }
  scopes {
    description = "Admin access in draft-api // TO BE REMOVED"
    name        = "drafts:admin"
  }
  scopes {
    description = "Admin access to audio-api"
    name        = "audio:admin"
  }
  scopes {
    description = "Admin access to concept-api"
    name        = "concept:admin"
  }
  scopes {
    description = "Admin access to h5p"
    name        = "edlib:superadmin"
  }
  scopes {
    description = "Admin access to learningpath-api"
    name        = "learningpath:admin"
  }
  scopes {
    description = "Admin access to taxonomy-api"
    name        = "taxonomy:admin"
  }
  scopes {
    description = "HTML-editor access in editorial-frontend"
    name        = "drafts:html"
  }
  scopes {
    description = "Publish access to learningpath-api"
    name        = "learningpath:publish"
  }
  scopes {
    description = "Read access to article-api (internal endpoints)"
    name        = "articles:read"
  }
  scopes {
    description = "Write access to article-api (internal endpoints)"
    name        = "articles:write"
  }
  scopes {
    description = "Write access to audio-api"
    name        = "audio:write"
  }
  scopes {
    description = "Write access to concept-api"
    name        = "concept:write"
  }
  scopes {
    description = "Write access to draft-api"
    name        = "drafts:write"
  }
  scopes {
    description = "Write access to image-api"
    name        = "images:write"
  }
  scopes {
    description = "Write access to learningpath-api in exam periods"
    name        = "learningpath:write"
  }
  scopes {
    description = "Write access to taxonomy-api"
    name        = "taxonomy:write"
  }
}
