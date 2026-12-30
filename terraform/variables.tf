variable "azurerm_subscription_id" {
  description = "The subscription ID for the Azure account."
  type        = string

}

variable "azurerm_resource_group_name" {
  description = "The name of the Azure resource group."
  type        = string
  default     = "self-healing-dev-rg"

}

variable "location" {
  description = "The Azure region where resources will be created."
  type        = string
  default     = "Centralus"

}