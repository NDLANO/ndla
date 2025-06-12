resource "auth0_prompt_custom_text" "en_device_flow" {
  body     = jsonencode({})
  language = "en"
  prompt   = "device-flow"
}

resource "auth0_prompt_custom_text" "nb_invitation" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "invitation"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_reset_password" {
  body     = jsonencode({})
  language = "en"
  prompt   = "reset-password"
}

resource "auth0_prompt_custom_text" "nb_login_password" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "login-password"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nn_login_id" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "login-id"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_signup_password" {
  body     = jsonencode({})
  language = "en"
  prompt   = "signup-password"
}

resource "auth0_prompt_custom_text" "nn_invitation" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "invitation"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nb_mfa_email" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "mfa-email"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nb_common" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "common"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_common" {
  body     = jsonencode({})
  language = "en"
  prompt   = "common"
}

resource "auth0_prompt_custom_text" "nn_mfa_voice" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "mfa-voice"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nb_mfa_recovery_code" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "mfa-recovery-code"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nb_device_flow" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "device-flow"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nb_status" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "status"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nn_consent" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "consent"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nb_login" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "login"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_consent" {
  body     = jsonencode({})
  language = "en"
  prompt   = "consent"
}

resource "auth0_prompt_custom_text" "nn_mfa_otp" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "mfa-otp"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nb_organizations" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "organizations"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nn_device_flow" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "device-flow"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nn_signup" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "signup"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nn_email_verification" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "email-verification"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_signup_id" {
  body     = jsonencode({})
  language = "en"
  prompt   = "signup-id"
}

resource "auth0_prompt_custom_text" "nb_signup_password" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "signup-password"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_email_otp_challenge" {
  body     = jsonencode({})
  language = "en"
  prompt   = "email-otp-challenge"
}

resource "auth0_prompt_custom_text" "nb_email_otp_challenge" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "email-otp-challenge"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nb_mfa_phone" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "mfa-phone"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nb_login_id" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "login-id"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_mfa" {
  body     = jsonencode({})
  language = "en"
  prompt   = "mfa"
}

resource "auth0_prompt_custom_text" "nn_mfa_push" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "mfa-push"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_mfa_email" {
  body     = jsonencode({})
  language = "en"
  prompt   = "mfa-email"
}

resource "auth0_prompt_custom_text" "nn_status" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "status"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_mfa_webauthn" {
  body     = jsonencode({})
  language = "en"
  prompt   = "mfa-webauthn"
}

resource "auth0_prompt_custom_text" "nn_common" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "common"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_login_email_verification" {
  body     = jsonencode({})
  language = "en"
  prompt   = "login-email-verification"
}

resource "auth0_prompt_custom_text" "en_mfa_sms" {
  body     = jsonencode({})
  language = "en"
  prompt   = "mfa-sms"
}

resource "auth0_prompt_custom_text" "nb_email_verification" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "email-verification"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_email_verification" {
  body     = jsonencode({})
  language = "en"
  prompt   = "email-verification"
}

resource "auth0_prompt_custom_text" "nn_organizations" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "organizations"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_invitation" {
  body     = jsonencode({})
  language = "en"
  prompt   = "invitation"
}

resource "auth0_prompt_custom_text" "nb_mfa_push" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "mfa-push"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nb_consent" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "consent"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_organizations" {
  body     = jsonencode({})
  language = "en"
  prompt   = "organizations"
}

resource "auth0_prompt_custom_text" "nn_mfa_webauthn" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "mfa-webauthn"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_login_password" {
  body     = jsonencode({})
  language = "en"
  prompt   = "login-password"
}

resource "auth0_prompt_custom_text" "nb_mfa_sms" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "mfa-sms"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nn_reset_password" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "reset-password"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nb_signup_id" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "signup-id"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nb_signup" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "signup"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_signup" {
  body     = jsonencode({})
  language = "en"
  prompt   = "signup"
}

resource "auth0_prompt_custom_text" "en_mfa_push" {
  body     = jsonencode({})
  language = "en"
  prompt   = "mfa-push"
}

resource "auth0_prompt_custom_text" "nn_mfa_recovery_code" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "mfa-recovery-code"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nb_mfa_webauthn" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "mfa-webauthn"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_login" {
  body     = jsonencode({})
  language = "en"
  prompt   = "login"
}

resource "auth0_prompt_custom_text" "en_mfa_phone" {
  body     = jsonencode({})
  language = "en"
  prompt   = "mfa-phone"
}

resource "auth0_prompt_custom_text" "en_mfa_otp" {
  body     = jsonencode({})
  language = "en"
  prompt   = "mfa-otp"
}

resource "auth0_prompt_custom_text" "nn_signup_password" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "signup-password"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_mfa_voice" {
  body     = jsonencode({})
  language = "en"
  prompt   = "mfa-voice"
}

resource "auth0_prompt_custom_text" "nb_mfa" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "mfa"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nn_email_otp_challenge" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "email-otp-challenge"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nn_mfa_email" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "mfa-email"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_status" {
  body     = jsonencode({})
  language = "en"
  prompt   = "status"
}

resource "auth0_prompt_custom_text" "nn_signup_id" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "signup-id"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nb_mfa_voice" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "mfa-voice"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_login_id" {
  body     = jsonencode({})
  language = "en"
  prompt   = "login-id"
}

resource "auth0_prompt_custom_text" "nb_mfa_otp" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "mfa-otp"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nn_login" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "login"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nb_reset_password" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "reset-password"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nn_mfa_sms" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "mfa-sms"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nb_login_email_verification" {
  body     = jsonencode({})
  language = "nb"
  prompt   = "login-email-verification"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nn_login_email_verification" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "login-email-verification"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nn_mfa_phone" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "mfa-phone"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "en_mfa_recovery_code" {
  body     = jsonencode({})
  language = "en"
  prompt   = "mfa-recovery-code"
}

resource "auth0_prompt_custom_text" "nn_mfa" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "mfa"
  count    = var.env_name == "test" ? 1 : 0
}

resource "auth0_prompt_custom_text" "nn_login_password" {
  body     = jsonencode({})
  language = "nn"
  prompt   = "login-password"
  count    = var.env_name == "test" ? 1 : 0
}