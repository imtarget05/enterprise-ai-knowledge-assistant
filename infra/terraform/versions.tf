terraform {
  required_version = ">= 1.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "4.55.0"
    }
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "5.1.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "3.6.3"
    }
  }
}

provider "azurerm" {
  features {}
}

provider "cloudflare" {
  alias  = "cf"
  # Configure CLOUDFLARE_API_TOKEN / CLOUDFLARE_ACCOUNT_ID via environment.
}
