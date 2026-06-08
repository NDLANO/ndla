resource "kubernetes_config_map_v1" "common_java_opts" {
  metadata {
    name      = "common-java-opts"
    namespace = "default"
  }

  data = {
    JAVA_OPTS      = "-XX:InitialRAMPercentage=25 -XX:MaxRAMPercentage=85 -XX:+UseG1GC"
    OTEL_JAVAAGENT = "true"
  }
}
