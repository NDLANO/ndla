provider "github" {
  owner = "NDLANO"
  app_auth {
    # App ID can be found here: https://github.com/organizations/NDLANO/settings/apps/ndla-terraform
    id = "149847"
    # Installation ID can be found under installed github apps in the organization: https://github.com/organizations/NDLANO/settings/installations/20527474
    installation_id = "20527474"
    pem_file        = data.onepassword_item.ndla-terraform-private-key.private_key
  }
}

provider "onepassword" {}
