provider "onepassword" {}

provider "vercel" {
  api_token = data.onepassword_item.vercel_token.credential
  team      = local.team_id
}
