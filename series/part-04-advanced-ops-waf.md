# Advanced Ops: Well-Architected Security, Reliability, and Cost Optimization (Part 4 of 5)

*Turning your AI coding agent into a structured Google Cloud Well-Architected Framework consultant using three simple prompts and zero live infrastructure changes.*

In [Part 3](./part-03-intermediate-skills-in-action.md), we used the **Google Cloud Developer Plugin** (`google-cloud-developer` `v1.1.26`) to check authentication, create and query a BigQuery table, and deploy a small Flask API to Cloud Run purely through natural language.

Now let us step up to **Advanced Operations**.

Instead of using your AI coding agent only to write code or run CLI commands, what if you could ask it to review a real architecture the way a senior Google Cloud architect does during a design review?

That is exactly what the **Well-Architected Framework (WAF)** skills in `github.com/google/skills` do. In Part 3 of my earlier [Google Cloud Skills Tutorial](https://medium.com/google-cloud/google-cloud-skills-tutorial-part-3-advanced-ops-waf-security-reliability-cost-7df63d15b96d), we installed these three skills manually with `npx skills add`. With `google-cloud-developer` (`v1.1.26`), you just prompt in plain English and `finding-google-skills` fetches the exact live skill on demand:

1. **`google-cloud-waf-security`** (`v1.0.3`): Zero Trust, Identity, Networking, Encryption, Shift-Left CI/CD, and AI Security.
2. **`google-cloud-waf-reliability`** (`v1.1.2`): User-focused SLOs, High Availability, RTO/RPO, Backups, Graceful Degradation, and Postmortems.
3. **`google-cloud-waf-cost-optimization`** (`v1.0.4`): FinOps Inform-Optimize-Operate, Rightsizing, Lifecycle Rules, Discounts, and Budget Controls.

*(Good to know: `github.com/google/skills` now publishes all 6 WAF pillar skills: `security`, `reliability`, `cost-optimization`, `operational-excellence`, `performance-optimization`, and `sustainability`.)*

---

## One Important Mental Model Before You Start

WAF skills are **structured consultant frameworks, not live CLI scanners**.

They do not blindly scan your GCP project and dump a generic report. Instead, each skill follows a simple three-step rhythm:

1. **Structured Interview:** The agent asks focused discovery questions about your users, network exposure, compliance needs, uptime goals, and budget.
2. **Principle-to-Product Mapping:** It maps your answers directly to official Google Cloud Well-Architected principles and specific GCP controls.
3. **Actionable Checklist:** It finishes with a concrete **Validation Checklist** your team can walk through before launch.

![One Internal Workload Reviewed Across All Three WAF Pillars](./diagrams/05-waf-triad-financial-dashboard.png)

---

## Our Single Example Workload

To keep things simple and realistic, we will evaluate **one exact workload** across all three pillars:

- **Application:** An internal financial reporting dashboard accessed by **50 internal employees**.
- **Stack:**
  - **Cloud Run** serving a Flask web application
  - **Cloud SQL (PostgreSQL)** for the transactional database
  - **BigQuery** for financial analytics queries
  - **Cloud Storage** for exported PDF reports

Notice that you do **not** need to deploy this workload to run these reviews. Everything below costs **$0** to run in Google Antigravity, Claude Code, or Codex CLI.

---

## Assessment 1: WAF Security (`google-cloud-waf-security`)

### Copy-Paste Prompt

```text
I need a security assessment for a workload running on Google Cloud project YOUR_PROJECT_ID.

The workload is an internal financial reporting dashboard. It uses Cloud Run to serve a Flask web app, Cloud SQL (PostgreSQL) for the database, BigQuery for analytics queries, and Cloud Storage for PDF report exports. The app is accessed by 50 internal employees.

Evaluate this against the Well-Architected Framework security pillar.
```

### What Happens When You Run It

The plugin fetches `google-cloud-waf-security` (`v1.0.3`) and immediately responds like a senior security architect. First, it asks clarifying questions about how the 50 employees sign in, whether the Cloud Run service is publicly reachable, whether financial PDFs have regulatory retention or encryption requirements, and how Cloud Run connects to Cloud SQL and BigQuery.

Once you answer, the skill maps your workload to concrete Google Cloud security controls:

- **Zero Trust Access for the 50 Employees:** Put **Identity-Aware Proxy (IAP)** in front of Cloud Run (or restrict ingress to internal load balancing) instead of leaving an internal finance app publicly exposed with `--allow-unauthenticated`.
- **Keyless Identity & Least Privilege:** Attach a dedicated user-managed Service Account to Cloud Run (zero JSON keys), granting `roles/cloudsql.client`, project-level `roles/bigquery.jobUser`, dataset-level `roles/bigquery.dataViewer`, and bucket-level `roles/storage.objectCreator` / `objectViewer`.
- **Private Database & Data Protection:** Connect Cloud Run to Cloud SQL over **Private IP** (or via the Cloud SQL Auth Proxy) with no public database IP, enforce **Uniform Bucket-Level Access** and **Public Access Prevention** on the PDF bucket, and consider **Cloud KMS CMEK** plus **VPC Service Controls** if strict financial compliance applies.
- **Audit Logging:** Verify Data Access audit logs are enabled for Cloud SQL, BigQuery, and the PDF export bucket so every financial report read is traceable.

### Security Validation Checklist

- [ ] Only the 50 authorized employees can reach the dashboard (IAP + Google Workspace identity).
- [ ] Cloud Run uses a dedicated Service Account with zero downloaded JSON key files.
- [ ] Cloud SQL has no public IP and enforces TLS connections.
- [ ] The PDF Cloud Storage bucket enforces Uniform Bucket-Level Access and Public Access Prevention.
- [ ] Data Access audit logs and Artifact Registry vulnerability scanning are enabled.

---

## Assessment 2: WAF Reliability (`google-cloud-waf-reliability`)

Now stay in the same conversation (or start a fresh one describing the same dashboard) and ask for the Reliability review.

### Copy-Paste Prompt

```text
Now evaluate this same internal financial reporting dashboard (Cloud Run Flask app, Cloud SQL PostgreSQL, BigQuery analytics, and Cloud Storage PDF exports for 50 internal employees) against the Well-Architected Framework reliability pillar. Start with your key reliability assessment questions, then provide prioritized recommendations and a validation checklist.
```

### What Happens When You Run It

The plugin fetches `google-cloud-waf-reliability` (`v1.1.2`). Before recommending multi-region clusters you may not need for 50 internal employees, it asks practical SRE questions grounded in the skill's core principles:

- *What is an acceptable uptime target (SLO) during quarter-end close versus normal weekdays?*
- *What are your maximum tolerable downtime (RTO) and data-loss window (RPO) if the Cloud SQL instance fails?*
- *How should the dashboard degrade if BigQuery slows down while employees still need basic transactional reports?*

From your answers, it maps clear, proportional reliability controls:

- **Realistic SLOs & Golden Signals:** Define a simple user-facing SLO (for example, 99.5% of dashboard page loads under 2 seconds during business hours) and wire a Cloud Monitoring dashboard tracking the four golden signals (latency, traffic, errors, saturation) plus a 5xx alert policy.
- **Eliminate Single Points of Failure:** Enable **Cloud SQL High Availability (regional standby across zones)** plus automated daily backups and point-in-time recovery (PITR). Use **dual-region or multi-region Cloud Storage** if exported PDFs must survive a regional event.
- **Graceful Degradation:** Add timeouts, retries with exponential backoff and jitter on BigQuery queries, and a clean fallback message on the dashboard if an analytics query times out instead of crashing the whole Flask request.
- **Test Recovery Before Quarter-End:** Schedule periodic backup-restore drills on Cloud SQL to verify you actually meet your RTO and RPO, and run blameless postmortems after any outage.

### Reliability Validation Checklist

- [ ] User-focused SLIs and SLOs are defined and monitored in Cloud Monitoring.
- [ ] Cloud SQL runs with High Availability (cross-zone failover) and automated backups + PITR.
- [ ] Cloud Run health checks (`/health`) and horizontal autoscaling limits are configured.
- [ ] Backup restoration is tested regularly against explicit RTO and RPO targets.
- [ ] Timeouts and retries with exponential backoff protect downstream BigQuery and SQL calls.
- [ ] A blameless postmortem habit is in place for operational incidents.

---

## Assessment 3: WAF Cost Optimization (`google-cloud-waf-cost-optimization`)

Finally, run the Cost Optimization lens on the exact same dashboard.

### Copy-Paste Prompt

```text
Now evaluate this same internal financial reporting dashboard against the Well-Architected Framework cost optimization pillar. Focus on practical ways to avoid idle spend for a 50-user internal business-hours workload, and include a cost validation checklist.
```

### What Happens When You Run It

The plugin fetches `google-cloud-waf-cost-optimization` (`v1.0.4`) and highlights where internal 50-user apps typically leak money without anyone noticing:

- **Match Compute to Business Hours:** Keep Cloud Run at `--min=0` outside business hours (scale to zero nights and weekends) and cap `--max-instances` so a stray script cannot cause a surprise spike.
- **Rightsize Cloud SQL:** Start with a modest Cloud SQL PostgreSQL tier matched to 50 concurrent employees (avoid over-provisioned enterprise CPUs), monitor CPU/memory utilization via Recommender, and stop non-production staging databases overnight.
- **Control BigQuery Scan Costs:** Partition financial tables by report date, enforce `require_partition_filter = true`, set a maximum-bytes-billed cap on dashboard queries, and run `--dry_run` checks on new SQL reports.
- **Automate PDF Storage Lifecycles:** Add a Cloud Storage lifecycle rule to transition PDF reports older than 90 days to **Nearline or Coldline** storage (or delete temporary exports automatically).
- **Visibility & Guardrails:** Label every resource (`app=finance-dashboard`, `env=prod`) and create a **Cloud Billing Budget** with alerts at 50%, 80%, and 100% of your monthly target.

### Cost Optimization Validation Checklist

- [ ] Cloud Run scales to zero off-hours and has a sensible `--max-instances` cap.
- [ ] Cloud SQL instance size is rightsized for 50 internal users (and dev/staging stops off-hours).
- [ ] BigQuery tables are partitioned by date with maximum-bytes-billed query guardrails.
- [ ] Cloud Storage lifecycle rules transition or expire older exported PDFs.
- [ ] Resource labels and Cloud Billing Budget alerts are active.

---

## What to Read Next

In Part 4, we started with an *existing* workload description and reviewed it through three Well-Architected lenses.

What if you do not have an architecture yet, only a short business brief and a strict monthly budget? In **[Part 5: Designing from Scratch: The Google Cloud Solution Architecture Skill](./part-05-solution-architecture.md)**, we walk cleanly through all four phases of `google-cloud-solution-architecture` (`v1.0.10`) using one simple starter prompt.
