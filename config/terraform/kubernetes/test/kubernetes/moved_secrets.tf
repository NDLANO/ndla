# TODO: Remove this once the environment has been applied once :^)

moved {
  from = kubernetes_secret.api-documentation-secrets
  to   = module.kubernetes.kubernetes_secret.generated-secrets["api-documentation-secrets.yaml"]
}
moved {
  from = kubernetes_secret.article-api-secrets
  to   = module.kubernetes.kubernetes_secret.generated-secrets["article-api-secrets.yaml"]
}
moved {
  from = kubernetes_secret.article-converter-secrets
  to   = module.kubernetes.kubernetes_secret.generated-secrets["article-converter-secrets.yaml"]
}
moved {
  from = kubernetes_secret.audio-api-secrets
  to   = module.kubernetes.kubernetes_secret.generated-secrets["audio-api-secrets.yaml"]
}
moved {
  from = kubernetes_secret.bookstack-token-secret
  to   = module.kubernetes.kubernetes_secret.generated-secrets["bookstack-token-secret.yaml"]
}
moved {
  from = kubernetes_secret.cronjob-index-search-api-secrets
  to   = module.kubernetes.kubernetes_secret.generated-secrets["cronjob-index-search-api-secrets.yaml"]
}
moved {
  from = kubernetes_secret.draft-api-secrets
  to   = module.kubernetes.kubernetes_secret.generated-secrets["draft-api-secrets.yaml"]
}
moved {
  from = kubernetes_secret.editorial-frontend-secrets
  to   = module.kubernetes.kubernetes_secret.generated-secrets["editorial-frontend-secrets.yaml"]
}
moved {
  from = kubernetes_secret.graphql-api-secrets
  to   = module.kubernetes.kubernetes_secret.generated-secrets["graphql-api-secrets.yaml"]
}
moved {
  from = kubernetes_secret.image-api-secrets
  to   = module.kubernetes.kubernetes_secret.generated-secrets["image-api-secrets.yaml"]
}
moved {
  from = kubernetes_secret.learningpath-api-secrets
  to   = module.kubernetes.kubernetes_secret.generated-secrets["learningpath-api-secrets.yaml"]
}
moved {
  from = kubernetes_secret.learningpath-frontend-secrets
  to   = module.kubernetes.kubernetes_secret.generated-secrets["learningpath-frontend-secrets.yaml"]
}
moved {
  from = kubernetes_secret.listing-frontend-secrets
  to   = module.kubernetes.kubernetes_secret.generated-secrets["listing-frontend-secrets.yaml"]
}
moved {
  from = kubernetes_secret.ndla-chartmuseum-secrets
  to   = module.kubernetes.kubernetes_secret.generated-secrets["ndla-chartmuseum-secrets.yaml"]
}
moved {
  from = kubernetes_secret.ndla-frontend-secrets
  to   = module.kubernetes.kubernetes_secret.generated-secrets["ndla-frontend-secrets.yaml"]
}
moved {
  from = kubernetes_secret.taxonomy-api-secrets
  to   = module.kubernetes.kubernetes_secret.generated-secrets["taxonomy-api-secrets.yaml"]
}
