# Scenario 2 Golden-Signal Cloud Run 5xx Alert Policy (cloud-run-alert-configuration)
variable "project_id" {
  type        = string
  description = "Google Cloud Project ID (YOUR_PROJECT_ID)"
}

resource "google_monitoring_alert_policy" "tea_shop_5xx_alert" {
  project      = var.project_id
  display_name = "Tea-Shop order-web 5xx Error Rate > 5%"
  combiner     = "OR"

  conditions {
    display_name = "order-web 5xx responses exceed 5% over 5 minutes"
    condition_monitoring_query_language {
      query = <<-EOT
        fetch cloud_run_revision
        | metric 'run.googleapis.com/request_count'
        | filter resource.service_name == 'order-web'
        | group_by [metric.response_code_class],
            [value_request_count_aggregate: aggregate(value.request_count)]
        | every 1m
        | condition val() > 0.05
      EOT
      duration = "300s"
    }
  }
}
