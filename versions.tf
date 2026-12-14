terraform {
  required_version = ">= 1.9.0"

  # Must be bumped together with the module release tag.
  provider_meta "meraki" {
    module_name = "NAC/0.13.0"
  }

  required_providers {
    meraki = {
      source  = "CiscoDevNet/meraki"
      version = ">= 1.17.0, < 2.0.0"
    }
    utils = {
      source  = "netascode/utils"
      version = ">= 2.6.0, < 3.0.0"
    }
    local = {
      source  = "hashicorp/local"
      version = ">= 2.5.0, < 3.0.0"
    }
  }
}
