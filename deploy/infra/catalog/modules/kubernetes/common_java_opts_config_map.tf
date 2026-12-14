resource "kubernetes_config_map_v1" "common_java_opts" {
  metadata {
    name      = "common-java-opts"
    namespace = "default"
  }

  data = {
    JAVA_OPTS = join(" ", [
      "-XX:InitialRAMPercentage=75",
      "-XX:MaxRAMPercentage=75",
      "-XX:+UseG1GC",
      // Crash on OOME instead of trying to recover. See:
      // https://stackoverflow.com/questions/3058198/can-the-jvm-recover-from-an-outofmemoryerror-without-a-restart/3058430#3058430
      "-XX:+CrashOnOutOfMemoryError",
      "-XX:+UseCompactObjectHeaders", // https://openjdk.org/jeps/519
    ])
  }
}
