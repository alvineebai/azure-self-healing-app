resource "azurerm_resource_group" "self_healing"{
  name     = var.azurerm_resource_group_name
  location = var.location
}