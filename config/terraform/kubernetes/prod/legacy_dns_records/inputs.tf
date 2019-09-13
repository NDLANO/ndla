# General
variable "env_name" {}
variable "delegation_set_id" {}
variable "tld_zone_id" {
  type        = "string"
  description = "Top level domain zone id. Should be the zone for ndla.no"
}
