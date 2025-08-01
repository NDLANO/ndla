output "auth0_custom_domain_record" {
  value = auth0_custom_domain.login_domain.verification[0].methods[0].record
}
