locals {
  ci_deploy_count = var.env_name == "test" ? 1 : 0
}

# Lets GitHub Actions run `ndla deploy` in this environment
resource "kubernetes_role_v1" "ci_deploy" {
  count = local.ci_deploy_count
  metadata {
    name      = "ci-deploy"
    namespace = "default"
  }

  rule {
    api_groups = ["apps"]
    resources  = ["deployments"]
    verbs      = ["get", "list", "watch", "patch"]
  }

  rule {
    api_groups = ["batch"]
    resources  = ["cronjobs"]
    verbs      = ["get", "list", "patch"]
  }
}

resource "kubernetes_role_binding_v1" "ci_deploy" {
  count = local.ci_deploy_count
  metadata {
    name      = "ci-deploy"
    namespace = "default"
  }

  role_ref {
    api_group = "rbac.authorization.k8s.io"
    kind      = "Role"
    name      = kubernetes_role_v1.ci_deploy[0].metadata[0].name
  }

  # mapAccounts in aws-auth gives IAM users that aren't in mapUsers their ARN as username
  subject {
    api_group = "rbac.authorization.k8s.io"
    kind      = "User"
    name      = "arn:aws:iam::784120951859:user/ndla-release"
  }
}
