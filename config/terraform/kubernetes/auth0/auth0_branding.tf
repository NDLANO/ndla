resource "auth0_branding" "branding" {
  favicon_url = null
  logo_url    = var.env_name == "test" ? "https://ndla.no/static/logo.png" : null
  colors {
    page_background = "#000000"
    primary         = "#635dff"
  }
}
