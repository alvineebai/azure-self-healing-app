resource "azurerm_container_app_environment" "self_healing" {
  name                = "selfhealingdev-env"
  resource_group_name = azurerm_resource_group.self_healing.name
  location            = azurerm_resource_group.self_healing.location
  log_analytics_workspace_id = azurerm_log_analytics_workspace.self_healing.id

}

resource "azurerm_container_app" "self_healing" {
  name                         = "selfhealingdev-app"
  container_app_environment_id = azurerm_container_app_environment.self_healing.id
  resource_group_name          = azurerm_resource_group.self_healing.name
  revision_mode                = "Single"
  depends_on = [ azurerm_role_assignment.acr_pull ]

  template {
    min_replicas = 2
    max_replicas = 5

    http_scale_rule {
    name                = "http-scaling"
    concurrent_requests = 10
  }

    container {
      name   = "self-healing-container"
      image  = "${azurerm_container_registry.self_healing.login_server}/self-healing-app:v2"
      cpu    = 0.25
      memory = "0.5Gi"
      env {
        name  = "STATELESS_MODE"
        value = "true"
      }
      env {
  name  = "SIMULATE_LIVENESS_FAILURE"
  value = "false"
}
      liveness_probe {
  transport = "HTTP"
  port      = 8000
  path      = "/live"

  interval_seconds        = 10
  timeout                 = 5
  failure_count_threshold = 3
}
readiness_probe {
  transport = "HTTP"
  port      = 8000
  path      = "/health"

  interval_seconds        = 10
  timeout                 = 5
  failure_count_threshold = 3
}
    }
  }
      ingress {
        external_enabled = true
        target_port = 8000
        transport   = "auto"
     traffic_weight {
  latest_revision = true
  percentage      = 100
}
}
identity {
    type = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.self_healing.id]
  }

  registry {
    server = azurerm_container_registry.self_healing.login_server
    identity = azurerm_user_assigned_identity.self_healing.id
  }
}
