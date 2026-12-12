variable "project_name" {
  description = "Name of the project used for resource naming"
  type        = string
  default     = "enterprise-ai-knowledge-assistant"
}

variable "location" {
  description = "Azure region"
  type        = string
  default     = "Southeast Asia"
}

variable "profile" {
  description = "Deployment profile: lab or production_reference"
  type        = string
  default     = "lab"
}

variable "enable_cloud_resources" {
  description = "Set true to provision real Azure resources (opt-in; not provisioned by default)"
  type        = bool
  default     = false
}

variable "enable_cloudflare_rules" {
  description = "Enable Cloudflare zone ruleset"
  type        = bool
  default     = false
}

variable "enable_cloudflare_tunnel" {
  description = "Enable Cloudflare Zero Trust tunnel"
  type        = bool
  default     = false
}

variable "cloudflare_zone_id" {
  description = "Cloudflare zone ID (required when tunnel/rules enabled)"
  type        = string
  default     = ""
}

variable "cloudflare_account_id" {
  description = "Cloudflare account ID (required when tunnel enabled)"
  type        = string
  default     = ""
}

variable "cloudflare_hostname" {
  description = "Hostname for Cloudflare tunnel DNS record"
  type        = string
  default     = ""
}

variable "cloudflare_origin_service" {
  description = "Origin service URL for Cloudflare tunnel ingress"
  type        = string
  default     = "http://localhost:8000"
}

variable "resource_suffix" {
  description = "Suffix appended to resource names for uniqueness"
  type        = string
  default     = "lab"
}

variable "tags" {
  description = "Common tags"
  type        = map(string)
  default     = {}
}

variable "postgres_server_name" {
  description = "Name of the PostgreSQL flexible server"
  type        = string
  default     = "ai-postgres-lab"
}

variable "postgres_admin_login" {
  description = "PostgreSQL admin login"
  type        = string
  default     = "aiadmin"
}

variable "postgres_admin_password" {
  description = "PostgreSQL admin password (secret; use Key Vault in production)"
  type        = string
  default     = "replace-with-strong-password"
}

variable "enable_managed_postgres" {
  description = "Provision managed PostgreSQL (lab vs production reference)"
  type        = bool
  default     = false
}

variable "enable_event_hubs" {
  description = "Provision Azure Event Hubs (opt-in)"
  type        = bool
  default     = false
}
