-- Scenario 3: Date-Partitioned & Clustered BigQuery Table for Classified Feedback
-- Follows `bigquery-basics` and `bigquery-optimization` skills.
-- Replace YOUR_PROJECT_ID with your Google Cloud Project ID.

CREATE SCHEMA IF NOT EXISTS `YOUR_PROJECT_ID.customer_feedback`
OPTIONS (location = "US");

CREATE TABLE IF NOT EXISTS `YOUR_PROJECT_ID.customer_feedback.feedback_events`
(
  event_id STRING NOT NULL,
  event_date DATE NOT NULL,
  created_at TIMESTAMP NOT NULL,
  sentiment STRING NOT NULL,
  category STRING NOT NULL,
  urgency STRING NOT NULL,
  summary STRING,
  review_text STRING
)
PARTITION BY event_date
CLUSTER BY urgency, category
OPTIONS (
  description = "Gemini-classified customer feedback partitioned by event_date."
);

-- Cost-safe analytics summary query (always test with --dry_run first!)
SELECT
  sentiment,
  category,
  urgency,
  COUNT(*) AS review_count
FROM `YOUR_PROJECT_ID.customer_feedback.feedback_events`
WHERE event_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY)
GROUP BY sentiment, category, urgency
ORDER BY urgency DESC, review_count DESC;
