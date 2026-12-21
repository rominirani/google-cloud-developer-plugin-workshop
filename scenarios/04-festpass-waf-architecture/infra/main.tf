# FestPass Well-Architected Serverless Blueprint (Part 6 Optional)
# Codifies all 6 Google Cloud Well-Architected Framework pillars in Terraform IaC.

terraform {
  required_version = ">= 1.6.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = ">= 5.40.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

data "google_project" "current" {
  project_id = var.project_id
}

locals {
  # Cost Optimization + Operational Excellence: mandatory cost-attribution labels
  common_labels = {
    env        = var.environment
    team       = var.team
    app        = "festpass"
    managed_by = "terraform"
  }
  pubsub_service_agent = "service-${data.google_project.current.number}@gcp-sa-pubsub.iam.gserviceaccount.com"
}

# ------------------------------------------------------------------------------
# 1. Security Pillar: Dedicated Keyless Service Accounts (Zero JSON Keys)
# ------------------------------------------------------------------------------
resource "google_service_account" "checkout_sa" {
  account_id   = "festpass-checkout-sa"
  display_name = "FestPass Checkout API Runtime SA"
}

resource "google_service_account" "worker_sa" {
  account_id   = "festpass-worker-sa"
  display_name = "FestPass Private Pass Worker SA"
}

resource "google_service_account" "pubsub_sa" {
  account_id   = "festpass-pubsub-sa"
  display_name = "FestPass Pub/Sub OIDC Push Invoker SA"
}

# ------------------------------------------------------------------------------
# 2. Cost Optimization & Sustainability Pillar: Private GCS Bucket + Lifecycle
# ------------------------------------------------------------------------------
resource "google_storage_bucket" "passes" {
  name                        = "festpass-passes-${var.project_id}"
  location                    = var.region
  storage_class               = "STANDARD"
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  labels                      = local.common_labels

  lifecycle_rule {
    condition { age = 30 }
    action {
      type          = "SetStorageClass"
      storage_class = "NEARLINE"
    }
  }

  lifecycle_rule {
    condition { age = 90 }
    action {
      type          = "SetStorageClass"
      storage_class = "ARCHIVE"
    }
  }

  lifecycle_rule {
    condition { age = 365 }
    action { type = "Delete" }
  }
}

resource "google_storage_bucket_iam_member" "worker_gcs_writer" {
  bucket = google_storage_bucket.passes.name
  role   = "roles/storage.objectCreator"
  member = "serviceAccount:${google_service_account.worker_sa.email}"
}

# ------------------------------------------------------------------------------
# 3. Reliability Pillar: Pub/Sub Topic + Dead-Letter Topic + Exponential Backoff
# ------------------------------------------------------------------------------
resource "google_pubsub_topic" "bookings" {
  name   = "festpass-bookings"
  labels = local.common_labels
}

resource "google_pubsub_topic" "bookings_dlq" {
  name   = "festpass-bookings-dlq"
  labels = local.common_labels
}

resource "google_pubsub_subscription" "dlq_inspector" {
  name   = "festpass-dlq-sub"
  topic  = google_pubsub_topic.bookings_dlq.id
  labels = local.common_labels
}

resource "google_pubsub_topic_iam_member" "checkout_publisher" {
  topic  = google_pubsub_topic.bookings.name
  role   = "roles/pubsub.publisher"
  member = "serviceAccount:${google_service_account.checkout_sa.email}"
}

resource "google_pubsub_topic_iam_member" "dlq_pubsub_agent_pub" {
  topic  = google_pubsub_topic.bookings_dlq.name
  role   = "roles/pubsub.publisher"
  member = "serviceAccount:${local.pubsub_service_agent}"
}

# ------------------------------------------------------------------------------
# 4. Performance & Sustainability: Scale-to-Zero Serverless Cloud Run Services
# ------------------------------------------------------------------------------
resource "google_cloud_run_v2_service" "worker" {
  name     = "festpass-worker"
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"
  labels   = local.common_labels

  template {
    service_account = google_service_account.worker_sa.email
    scaling {
      min_instance_count = 0
      max_instance_count = var.max_instances
    }
    containers {
      image = var.worker_image
      env {
        name  = "GOOGLE_CLOUD_PROJECT"
        value = var.project_id
      }
      env {
        name  = "PASSES_BUCKET"
        value = google_storage_bucket.passes.name
      }
    }
  }
}

# Strict Security Boundary: ONLY Pub/Sub OIDC push SA can invoke festpass-worker
resource "google_cloud_run_v2_service_iam_member" "pubsub_invoker" {
  location = google_cloud_run_v2_service.worker.location
  name     = google_cloud_run_v2_service.worker.name
  role     = "roles/run.invoker"
  member   = "serviceAccount:${google_service_account.pubsub_sa.email}"
}

resource "google_pubsub_subscription" "bookings_to_worker" {
  name   = "festpass-bookings-to-worker"
  topic  = google_pubsub_topic.bookings.id
  labels = local.common_labels

  ack_deadline_seconds = 20

  push_config {
    push_endpoint = "${google_cloud_run_v2_service.worker.uri}/pubsub/push"
    oidc_token {
      service_account_email = google_service_account.pubsub_sa.email
    }
  }

  retry_policy {
    minimum_backoff = "10s"
    maximum_backoff = "600s"
  }

  dead_letter_policy {
    dead_letter_topic     = google_pubsub_topic.bookings_dlq.id
    max_delivery_attempts = 5
  }

  depends_on = [google_pubsub_topic_iam_member.dlq_pubsub_agent_pub]
}

resource "google_pubsub_subscription_iam_member" "dlq_pubsub_agent_sub" {
  subscription = google_pubsub_subscription.bookings_to_worker.name
  role         = "roles/pubsub.subscriber"
  member       = "serviceAccount:${local.pubsub_service_agent}"
}

resource "google_cloud_run_v2_service" "checkout" {
  name     = "festpass-checkout"
  location = var.region
  ingress  = var.enable_production_edge ? "INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER" : "INGRESS_TRAFFIC_ALL"
  labels   = local.common_labels

  template {
    service_account = google_service_account.checkout_sa.email
    scaling {
      min_instance_count = var.min_instances
      max_instance_count = var.max_instances
    }
    containers {
      image = var.checkout_image
      env {
        name  = "GOOGLE_CLOUD_PROJECT"
        value = var.project_id
      }
      env {
        name  = "PUBSUB_TOPIC"
        value = google_pubsub_topic.bookings.name
      }
    }
  }
}

# ------------------------------------------------------------------------------
# 5. Operational Excellence: Golden Signals 5xx Error Alert Policy
# ------------------------------------------------------------------------------
resource "google_monitoring_alert_policy" "checkout_5xx" {
  display_name = "FestPass Checkout 5xx Error Spike (WAF Golden Signal)"
  combiner     = "OR"
  user_labels  = local.common_labels

  conditions {
    display_name = "festpass-checkout 5xx count > 5 in 5 minutes"
    condition_threshold {
      filter          = "resource.type = \"cloud_run_revision\" AND resource.labels.service_name = \"festpass-checkout\" AND metric.type = \"run.googleapis.com/request_count\" AND metric.labels.response_code_class = \"5xx\""
      duration        = "300s"
      comparison      = "COMPARISON_GT"
      threshold_value = 5
      aggregations {
        alignment_period   = "60s"
        per_series_aligner = "ALIGN_SUM"
      }
    }
  }
}

# ------------------------------------------------------------------------------
# 6. Production Edge Module (Toggleable: Global LB + Cloud Armor + Cloud CDN)
# Disabled by default in learning sandboxes to avoid hourly forwarding-rule fees.
# ------------------------------------------------------------------------------
resource "google_compute_security_policy" "festpass_armor" {
  count       = var.enable_production_edge ? 1 : 0
  name        = "festpass-bot-rate-limit"
  description = "Cloud Armor rate-limiting against ticket-scalping bots (WAF Security)"

  rule {
    action   = "throttle"
    priority = 1000
    match {
      versioned_expr = "SRC_IPS_V1"
      config { src_ip_ranges = ["*"] }
    }
    rate_limit_options {
      conform_action = "allow"
      exceed_action  = "deny(429)"
      enforce_on_key = "IP"
      rate_limit_threshold {
        count        = 100
        interval_sec = 60
      }
    }
  }

  rule {
    action   = "allow"
    priority = 2147483647
    match {
      versioned_expr = "SRC_IPS_V1"
      config { src_ip_ranges = ["*"] }
    }
  }
}

resource "google_compute_region_network_endpoint_group" "checkout_neg" {
  count                 = var.enable_production_edge ? 1 : 0
  name                  = "festpass-checkout-neg"
  network_endpoint_type = "SERVERLESS"
  region                = var.region
  cloud_run {
    service = google_cloud_run_v2_service.checkout.name
  }
}

resource "google_compute_backend_service" "checkout_backend" {
  count                 = var.enable_production_edge ? 1 : 0
  name                  = "festpass-checkout-backend"
  protocol              = "HTTPS"
  load_balancing_scheme = "EXTERNAL_MANAGED"
  enable_cdn            = true
  security_policy       = google_compute_security_policy.festpass_armor[0].id

  backend {
    group = google_compute_region_network_endpoint_group.checkout_neg[0].id
  }
}
