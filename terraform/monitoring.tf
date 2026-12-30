resource "azurerm_log_analytics_workspace" "self_healing" {
  name                = "selfhealingdev-logs"
  resource_group_name = azurerm_resource_group.self_healing.name
  location            = azurerm_resource_group.self_healing.location
  sku                 = "PerGB2018"
  retention_in_days   = 30

  tags = {
    environment = "self-healing"
  }

}