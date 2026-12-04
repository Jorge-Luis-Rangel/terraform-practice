resource "vercel_project" "app" {
  name           = var.nombre_proyecto
  framework      = var.framework
  root_directory = var.directorio_raiz

  git_repository = {
    type = "github"
    repo = var.repositorio
  }

  # Production deployments are public; preview deployments still require login.
  vercel_authentication = {
    deployment_type = "only_preview_deployments"
  }
}

locals {
  # nonsensitive only on the keys (names), never on the values.
  nombres_secretos = nonsensitive(toset(keys(var.secretos)))
}

# Secrets: production only. Previews don't get production keys.
resource "vercel_project_environment_variable" "secreto" {
  for_each   = local.nombres_secretos
  project_id = vercel_project.app.id
  key        = each.value
  value      = var.secretos[each.value]
  target     = ["production"]
  sensitive  = true
}

resource "vercel_project_environment_variable" "configuracion" {
  for_each   = var.configuracion
  project_id = vercel_project.app.id
  key        = each.key
  value      = each.value
  target     = ["production", "preview"]
  sensitive  = false
}

output "id_proyecto" {
  value = vercel_project.app.id
}
