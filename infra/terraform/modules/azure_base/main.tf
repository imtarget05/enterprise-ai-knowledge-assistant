# Azure base module (placeholder: resource group + optional ACR)

variable "name" { type = string }
variable "location" { type = string }
variable "suffix" { type = string }
variable "tags" { type = map(string) }

resource "azurerm_resource_group" "base" {
  name     = var.name
  location = var.location
  tags     = var.tags
}

output "resource_group_name" {
  value = azurerm_resource_group.base.name
}

output "acr_id" {
  value = azurerm_container_registry.images[0].id
}

output "acr_login_server" {
  value = azurerm_container_registry.images[0].login_server
}

resource "azurerm_container_registry" "images" {
  name                = "${var.suffix}acr"
  resource_group_name = azurerm_resource_group.base.name
  location            = var.location
  sku                 = "Basic"
  admin_enabled       = false
}
