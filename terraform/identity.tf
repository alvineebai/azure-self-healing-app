resource "azurerm_user_assigned_identity" "self_healing" {
  name                = "selfhealingdev-identity"
  resource_group_name = azurerm_resource_group.self_healing.name
  location            = azurerm_resource_group.self_healing.location
}