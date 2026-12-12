locals {
  enabled = var.enable_cloud_resources
  suffix  = "${substr(lower(replace(var.project_name, "-", "")), 0, 12)}${var.resource_suffix}"
  tags    = merge(var.tags, { profile = var.profile })
}

module "azure_base" {
  source   = "./modules/azure_base"
  count    = local.enabled ? 1 : 0
  name     = var.project_name
  location = var.location
  suffix   = local.suffix
  tags     = local.tags
}

module "network" {
  source              = "./modules/network"
  count               = local.enabled ? 1 : 0
  name                = var.project_name
  location            = var.location
  resource_group_name = module.azure_base[0].resource_group_name
  tags                = local.tags
}

resource "azurerm_resource_group" "project" {
  count    = local.enabled ? 1 : 0
  name     = "${var.project_name}-rg"
  location = var.location
  tags     = local.tags
}

resource "azurerm_container_registry" "images" {
  count                         = local.enabled ? 1 : 0
  name                          = "${local.suffix}acr"
  resource_group_name           = azurerm_resource_group.project[0].name
  location                      = var.location
  sku                           = var.profile == "lab" ? "Basic" : "Premium"
  admin_enabled                 = false
  public_network_access_enabled = var.profile == "lab"
  tags                          = local.tags
}

resource "azurerm_log_analytics_workspace" "logs" {
  count               = local.enabled ? 1 : 0
  name                = "${var.project_name}-logs"
  resource_group_name = azurerm_resource_group.project[0].name
  sku                 = "PerGB2018"
  retention_in_days   = 30
  tags                = local.tags
}

resource "azurerm_kubernetes_cluster" "aks" {
  count                             = local.enabled ? 1 : 0
  name                              = "${var.project_name}-aks"
  location                          = var.location
  resource_group_name               = azurerm_resource_group.project[0].name
  dns_prefix                        = "${var.project_name}-aks"
  private_cluster_enabled           = var.profile == "production_reference"
  private_dns_zone_id               = var.profile == "production_reference" ? "System" : null
  role_based_access_control_enabled = true
  local_account_disabled            = true
  sku_tier                          = var.profile == "lab" ? "Free" : "Standard"
  default_node_pool {
    name                        = "system"
    node_count                  = var.profile == "lab" ? 1 : 3
    vm_size                     = "Standard_D2s_v5"
    vnet_subnet_id              = module.network[0].aks_subnet_id
    temporary_name_for_rotation = "sysrotate"
  }
  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.aks[0].id]
  }
  network_profile {
    network_plugin    = "azure"
    network_policy    = "azure"
    load_balancer_sku = "standard"
    outbound_type     = "loadBalancer"
  }
  oms_agent { log_analytics_workspace_id = azurerm_log_analytics_workspace.logs[0].id }
  tags       = local.tags
}

resource "azurerm_user_assigned_identity" "aks" {
  count               = local.enabled ? 1 : 0
  name                = "${var.project_name}-aks-identity"
  location            = var.location
  resource_group_name = azurerm_resource_group.project[0].name
  tags                = local.tags
}

resource "azurerm_role_assignment" "aks_acr_pull" {
  count                = local.enabled ? 1 : 0
  scope                = azurerm_container_registry.images[0].id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_user_assigned_identity.aks[0].principal_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_postgresql_flexible_server" "database" {
  count                         = local.enabled && var.enable_managed_postgres ? 1 : 0
  name                          = var.postgres_server_name
  resource_group_name           = azurerm_resource_group.project[0].name
  location                      = var.location
  version                       = "16"
  delegated_subnet_id           = module.network[0].postgres_subnet_id
  public_network_access_enabled = false
  administrator_login           = var.postgres_admin_login
  administrator_password        = var.postgres_admin_password
  sku_name                      = var.profile == "lab" ? "B_Standard_B1ms" : "GP_Standard_D2s_v3"
  storage_mb                    = 32768
  backup_retention_days         = var.profile == "lab" ? 7 : 35
  tags                          = local.tags
}

resource "azurerm_key_vault" "secrets" {
  count                      = local.enabled ? 1 : 0
  name                       = "${local.suffix}-kv"
  location                   = var.location
  resource_group_name        = azurerm_resource_group.project[0].name
  tenant_id                  = data.azurerm_client_config.current[0].tenant_id
  sku_name                   = "standard"
  purge_protection_enabled   = var.profile != "lab"
  soft_delete_retention_days = 7
  rbac_authorization_enabled = true
  tags                       = local.tags
}

data "azurerm_client_config" "current" {
  count = local.enabled ? 1 : 0
}

resource "cloudflare_ruleset" "ai_no_cache" {
  count       = var.enable_cloudflare_rules ? 1 : 0
  zone_id     = var.cloudflare_zone_id
  name        = "AI Knowledge Assistant API no-cache"
  description = "Never cache sensitive AI API responses."
  kind        = "zone"
  phase       = "http_request_cache_settings"
  rules = [{
    action            = "set_cache_settings"
    expression        = "starts_with(http.request.uri.path, \"/queries\")"
    description       = "Disable cache for RAG query responses"
    enabled           = true
    action_parameters = { cache = false }
  }]
}
