resource "kubernetes_secret" "taxonomy-api-secret" {
  metadata {
    name = "taxonomy-api-secrets"
  }

  data = {
    test = {
      AUTH0_JWKS_KID : "QzlEOTQ5M0NGMDk4NjExOEJGMjc2MjVFODhEQkE1NUI2NkE0RTQyRg"
      AUTH0_ISSUER : "https://ndla-test.eu.auth0.com/"
    }
    staging = {
      AUTH0_JWKS_KID : "NDFFOTUxMjQ1ODNDMTlBRkE0RkQ4NDc0RjUxNjUxREE0MTUyQTQ3NQ"
      AUTH0_ISSUER : "https://ndla-staging.eu.auth0.com/"
    }
    prod = {
      AUTH0_JWKS_KID : "OEI1MUU4ODk5NzM5MzI2MzZDODk1N0YwQzdDMDQyODVCQzQ3QTI0MA"
      AUTH0_ISSUER : "https://ndla.eu.auth0.com/"
    }
  }[local.lookup_env]
}
