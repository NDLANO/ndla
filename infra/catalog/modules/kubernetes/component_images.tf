locals {
  components = [
    "api-documentation",
    "article-api",
    "audio-api",
    "concept-api",
    "cronjob-index-api",
    "cronjob-sitemap",
    "draft-api",
    "editorial-frontend",
    "frontpage-api",
    "graphql-api",
    "image-api",
    "learningpath-api",
    "mcp-server",
    "myndla-api",
    "ndla-frontend",
    "oembed-proxy",
    "search-api",
    "taxonomy-api",
  ]

  ecr_repo = "950645517739.dkr.ecr.eu-central-1.amazonaws.com"
  component_images = {
    for component in local.components :
    component => "${local.ecr_repo}/ndla/${component}:main"
  }
}

output "component_images" {
  value = local.component_images
}
