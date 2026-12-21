output "checkout_url" {
  description = "Public Cloud Run URL for festpass-checkout"
  value       = google_cloud_run_v2_service.checkout.uri
}

output "worker_url" {
  description = "Private Cloud Run URL for festpass-worker (requires OIDC auth)"
  value       = google_cloud_run_v2_service.worker.uri
}

output "passes_bucket" {
  description = "Private Cloud Storage bucket storing ticket passes with lifecycle tiering"
  value       = google_storage_bucket.passes.name
}

output "dead_letter_topic" {
  description = "Pub/Sub Dead-Letter Topic capturing failed pass-issuance messages"
  value       = google_pubsub_topic.bookings_dlq.name
}
