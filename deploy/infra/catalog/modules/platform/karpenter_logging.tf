resource "kubernetes_namespace_v1" "aws_observability" {
  metadata {
    name = "aws-observability"
    labels = {
      "aws-observability" = "enabled"
    }
  }
}

resource "kubernetes_config_map_v1" "aws_logging" {
  metadata {
    name      = "aws-logging"
    namespace = kubernetes_namespace_v1.aws_observability.metadata[0].name
  }

  data = {
    "flb_log_cw"   = "false"
    "filters.conf" = <<-EOT
      [FILTER]
          Name      parser
          Match     *
          Key_Name  log
          Parser    crio
      [FILTER]
          Name                  kubernetes
          Match                 kube.*
          Merge_Log             On
          Merge_Log_Key         data
          Keep_Log              Off
          Buffer_Size           0
          Kube_Meta_Cache_TTL   300s
      [FILTER]
          Name   grep
          Match  kube.*
          Regex  $kubernetes['namespace_name'] ^${local.karpenter_namespace}$
      EOT

    "output.conf"  = <<-EOT
      [OUTPUT]
          Name                cloudwatch_logs
          Match               kube.*
          region              eu-west-1
          log_group_name      ${var.env_name}-karpenter
          log_stream_prefix   fluentbit-
      EOT
    "parsers.conf" = <<-EOT
      [PARSER]
          Name          crio
          Format        Regex
          Regex         ^(?<time>[^ ]+) (?<stream>stdout|stderr) (?<logtag>P|F) (?<log>.*)$
          Time_Key      time
          Time_Format   %Y-%m-%dT%H:%M:%S.%L%z
      EOT
  }
}
