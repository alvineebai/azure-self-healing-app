resource "azurerm_container_registry" "self_healing" {
  name                     = "selfhealingdevacr"
  resource_group_name      = azurerm_resource_group.self_healing.name
  location                 = azurerm_resource_group.self_healing.location
  sku                      = "Basic"
  admin_enabled            = false
  tags                     = {
    environment = "self-healing"
  }

}