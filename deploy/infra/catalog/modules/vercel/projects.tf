resource "vercel_team_config" "team" {
  id             = local.team_id
  remote_caching = { enabled = true }
  default_deployment_protection = {
    vercel_authentication = { deployment_type = "standard_protection_new" }
  }
}

locals {
  # Deployed with the Vercel CLI from GitHub Actions in the ndla repo, where each project is in the directory of the same name
  projects = {
    "ndla-frontend"      = {}
    "editorial-frontend" = {}
    "design-manual"      = { framework = "storybook" }
  }
}

resource "vercel_project" "project" {
  for_each = local.projects

  name                  = each.key
  framework             = try(each.value.framework, null)
  root_directory        = each.key
  node_version          = "24.x"
  vercel_authentication = { deployment_type = "none" }

  # These differ from the provider's defaults
  auto_assign_custom_domains = false
  build_machine_type         = "basic"
  resource_config = {
    fluid                     = false
    function_default_cpu_type = "standard_legacy"
    function_default_regions  = ["sfo1"]
  }

  lifecycle {
    prevent_destroy = true
  }
}

# Has no deployments. designmanual.ndla.no is attached to it, but CI aliases it to the latest design-manual deployment.
resource "vercel_project" "ndla" {
  name = "ndla"

  lifecycle {
    prevent_destroy = true
  }
}

resource "vercel_project_domain" "ndla" {
  for_each = toset(["ndla.vercel.app", "designmanual.ndla.no"])

  project_id = vercel_project.ndla.id
  domain     = each.key
}
