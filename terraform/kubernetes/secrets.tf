module "secrets" {
  source                 = "./secrets"
  onepassword_vault_uuid = data.onepassword_vault.ndla-vault.uuid
  env_name               = var.env_name
}

# TODO: Remove these moved blocks after applying the changes
moved {
  from = kubernetes_secret.generated-secrets["draft-api-secrets.yaml"]
  to   = module.secrets.kubernetes_secret.draft-api-secret
}
moved {
  from = kubernetes_secret.generated-secrets["taxonomy-api-secrets.yaml"]
  to   = module.secrets.kubernetes_secret.taxonomy-api-secret
}
moved {
  from = kubernetes_secret.generated-secrets["ndla-frontend-secrets.yaml"]
  to   = module.secrets.kubernetes_secret.ndla-frontend-secret
}
moved {
  from = kubernetes_secret.generated-secrets["api-documentation-secrets.yaml"]
  to   = module.secrets.kubernetes_secret.api-documentation-secret
}
moved {
  from = kubernetes_secret.generated-secrets["article-api-secrets.yaml"]
  to   = module.secrets.kubernetes_secret.article-api-secret
}
moved {
  from = kubernetes_secret.generated-secrets["audio-api-secrets.yaml"]
  to   = module.secrets.kubernetes_secret.audio-api-secret
}
moved {
  from = kubernetes_secret.generated-secrets["bookstack-token-secret.yaml"]
  to   = module.secrets.kubernetes_secret.bookstack-token-secret[0]
}
moved {
  from = kubernetes_secret.generated-secrets["common-frontend-secrets.yaml"]
  to   = module.secrets.kubernetes_secret.common-frontend-secret
}
moved {
  from = kubernetes_secret.generated-secrets["common-video-secrets.yaml"]
  to   = module.secrets.kubernetes_secret.common-video-secret
}
moved {
  from = kubernetes_secret.generated-secrets["cronjob-index-search-api-secrets.yaml"]
  to   = module.secrets.kubernetes_secret.cronjob-index-secret
}
moved {
  from = kubernetes_secret.generated-secrets["editorial-frontend-secrets.yaml"]
  to   = module.secrets.kubernetes_secret.editorial-frontend-secret
}
moved {
  from = kubernetes_secret.generated-secrets["graphql-api-secrets.yaml"]
  to   = module.secrets.kubernetes_secret.graphql-api-secret
}
moved {
  from = kubernetes_secret.generated-secrets["image-api-secrets.yaml"]
  to   = module.secrets.kubernetes_secret.image-api-secret
}
moved {
  from = kubernetes_secret.generated-secrets["learningpath-api-secrets.yaml"]
  to   = module.secrets.kubernetes_secret.learningpath-api-secret
}
moved {
  from = kubernetes_secret.generated-secrets["ndla-chartmuseum-secrets.yaml"]
  to   = module.secrets.kubernetes_secret.chartmuseum-secret
}
