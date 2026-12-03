terraform {
  required_version = ">= 1.6"

  required_providers {
    vercel = {
      source  = "vercel/vercel"
      version = "~> 5.0"
    }
  }
}

# The token comes from the VERCEL_API_TOKEN env var (never in a repo file).
provider "vercel" {
  team = var.equipo_vercel
}
