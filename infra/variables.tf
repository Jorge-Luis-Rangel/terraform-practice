variable "equipo_vercel" {
  description = "Vercel team id or slug. null = personal account."
  type        = string
  default     = null
}

variable "nombre_proyecto" {
  description = "Vercel project name."
  type        = string
}

variable "repositorio" {
  description = "GitHub repository, as owner/name."
  type        = string
}

variable "framework" {
  description = "Vercel framework preset. null = none (Django is configured via vercel.json)."
  type        = string
  default     = null
}

variable "directorio_raiz" {
  description = "Vercel Root Directory. null = repo root."
  type        = string
  default     = null
}

# Secrets: pass via TF_VAR_secretos or a *.auto.tfvars file (gitignored). Never in the repo.
variable "secretos" {
  description = "Secret env vars by name (DJANGO_SECRET_KEY, DATABASE_URL, ...)."
  type        = map(string)
  default     = {}
  sensitive   = true
}

variable "configuracion" {
  description = "Non-secret env vars by name."
  type        = map(string)
  default     = {}
}
