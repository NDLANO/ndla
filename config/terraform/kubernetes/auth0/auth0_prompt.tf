resource "auth0_prompt" "prompts" {
  identifier_first               = false
  universal_login_experience     = var.env_name == "test" ? "new" : "classic"
  webauthn_platform_first_factor = false
}