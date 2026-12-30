resource "azurerm_role_assignment" "acr_pull" {
  scope                = azurerm_container_registry.self_healing.id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_user_assigned_identity.self_healing.principal_id

}