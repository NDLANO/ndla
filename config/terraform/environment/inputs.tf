variable "env_name" {
}

variable "timestamp" {
}

variable "postgres_password" {
}

variable "health_check_override_map" {
  type = map(string)
  default = {
    dummy = "dummy"
  }
}

