resource "kubernetes_pod_disruption_budget_v1" "this" {
  count = var.create_pdb ? 1 : 0

  metadata {
    name      = var.name
    namespace = var.namespace
    labels = {
      name = var.name
    }
  }

  spec {
    min_available = var.pdb_min_available

    selector {
      match_labels = local.selector_labels
    }
  }
}
