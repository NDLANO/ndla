data "external" "component_images" {
  program = [
    "uv",
    "run",
    "ndla",
    "migrate",
    "component-images",
    var.env_name
  ]
}

locals {
  component_images_result = data.external.component_images.result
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
    "myndla-api",
    "ndla-frontend",
    "oembed-proxy",
    "search-api",
    "taxonomy-api",
  ]
  component_images = {
    for component in local.components :
    component => lookup(local.component_images_result, component, "ndla/${component}:SNAPSHOT")
  }
}

output "component_images" {
  value = local.component_images
}
