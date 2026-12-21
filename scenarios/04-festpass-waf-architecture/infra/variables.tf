variable "project_id" {
  description = "Google Cloud sandbox or production project ID (e.g., YOUR_PROJECT_ID)."
  type        = string
}

variable "region" {
  description = "Low-carbon primary region (us-central1 has high Carbon-Free Energy %)."
  type        = string
  default     = "us-central1"
}

variable "environment" {
  description = "Deployment environment label for Cloud Billing attribution."
  type        = string
  default     = "sandbox"
}

variable "team" {
  description = "Owning team label for Cloud Billing attribution."
  type        = string
  default     = "ticketing-platform"
}

variable "checkout_image" {
  description = "Container image URI for festpass-checkout (built via Cloud Build / Artifact Registry)."
  type        = string
  default     = "us-docker.pkg.dev/cloudrun/container/hello"
}

variable "worker_image" {
  description = "Container image URI for festpass-worker (built via Cloud Build / Artifact Registry)."
  type        = string
  default     = "us-docker.pkg.dev/cloudrun/container/hello"
}

variable "max_instances" {
  description = "Hard upper bound on Cloud Run instances to protect sandbox budgets."
  type        = number
  default     = 3
}

variable "min_instances" {
  description = "Set to 0 off-peak (Cost & Sustainability); raise temporarily before scheduled ticket drops."
  type        = number
  default     = 0
}

variable "enable_production_edge" {
  description = "Set true in production to provision Global External LB + Cloud Armor rate-limiting + Cloud CDN. Keep false in short learning sandboxes to avoid hourly forwarding-rule fees."
  type        = bool
  default     = false
}
