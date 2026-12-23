# CloudBlitz AI CloudOps – Complete Student Placement Training Guide

**CloudBlitz | Powered By Greamio Technologies Pvt. Ltd.**

## 1. Project Introduction
AI CloudOps is an end-to-end Cloud Cost Optimization (FinOps) and Infrastructure Monitoring platform simulating real-world enterprise DevOps operations.

## 2. Real-World Business Problem
Organizations frequently overspend 20–35% on cloud infrastructure because of idle EC2 instances, oversized compute tiers, unattached EBS volumes, and non-production servers running 24/7.

## 3. Solution Overview
The platform collects CPU, memory, and disk metrics, calculates estimated monthly expenditure, alerts on threshold breaches, and uses local AI (Ollama with rule-based fallback) to suggest safe, human-approved optimizations.

## 4. System Architecture
React Frontend → FastAPI API Gateway (`:8000`) → 6 FastAPI Microservices (`:8001`–`:8006`) → PostgreSQL (`:5432`). Prometheus scrapes `/metrics` from every service and Grafana visualizes dashboards.

## 5. Microservices Architecture
- `auth-service` (`8001`): `roles`, `users`, `audit_logs`
- `resource-collector` (`8002`): `cloud_resources`, `resource_metrics`
- `cost-analysis` (`8003`): `cost_records`, `optimization_history`
- `ai-intelligence` (`8004`): `ai_recommendations`
- `monitoring-alerts` (`8005`): `alerts`
- `reporting-service` (`8006`): `reports`

## 6. Frontend Explanation
Built with React 18, Vite, Tailwind CSS, Recharts, Axios, and React Router. Includes 11 pages: Login/Register, Dashboard, Resources, Monitoring, Cost Analysis, AI Recommendations, AI Assistant, Alerts, Reports, User Management, and Settings.

## 7. Backend Explanation
Each microservice is independently deployable with its own `main.py`, `requirements.txt`, and `Dockerfile`, sharing reusable helpers in `backend/common/`.

## 8. Database Schema and Relationships
See `database/schema.sql` and Alembic migration `database/migrations/versions/0001_initial_schema.py`. All 10 relational tables use proper primary keys, foreign keys, cascades, and indexes.

## 9. API Documentation
See [API_REFERENCE.md](API_REFERENCE.md) or visit `http://localhost:8000/docs`.

## 10. AI Integration
Uses local Ollama (`OLLAMA_BASE_URL`, `OLLAMA_MODEL`) with automatic fallback to deterministic rules when Ollama is offline. Students can install Ollama locally:
```bash
ollama pull llama3.2:3b
ollama serve
```

## 11. Docker Implementation
Every microservice, API Gateway, and Frontend has its own Dockerfile. `docker-compose.yml` wires health checks, persistent volumes (`postgres_data`, `prometheus_data`, `grafana_data`), and service startup dependencies.

## 12. GitHub Repository Setup
```bash
git init
git add .
git commit -m "Initial CloudBlitz AI CloudOps platform"
git branch -M main
git remote add origin <YOUR_GITHUB_REPO_URL>
git push -u origin main
```

## 13. GitHub Actions Pipeline
Defined in `.github/workflows/ci-cd.yml`. Runs pytest backend tests, Vite production build, Docker image builds, Trivy vulnerability scans, and Compose validation.

## 14. Terraform Implementation
Modular IaC under `terraform/modules/` (`networking`, `security-groups`, `iam`, `ec2`). No NAT Gateway or EKS is used to prevent surprise AWS bills.

## 15. AWS Deployment
See [AWS_FREE_TIER_AND_TERRAFORM.md](AWS_FREE_TIER_AND_TERRAFORM.md).

## 16. Prometheus and Grafana Monitoring
Prometheus (`http://localhost:9090`) scrapes `/metrics` from all 7 FastAPI apps every 15 seconds. Grafana (`http://localhost:3001`) automatically provisions the Prometheus datasource and the **CloudBlitz AI CloudOps** dashboard.

## 17. Security Scanning
Run `bash scripts/trivy_scan.sh` locally or inspect the Trivy step in GitHub Actions.

## 18. Testing and Troubleshooting
- **Port already in use:** Stop conflicting apps or change host port mappings in `docker-compose.yml`.
- **Database not ready:** Wait 5–10 seconds for `postgres` healthcheck to pass.
- **API 401 errors:** Sign out and sign back in to refresh your JWT token.
- **Ollama unreachable:** Expected if Ollama is not installed; the AI engine automatically uses `rule_based_fallback`.

## 19. Project Demonstration Guide (5–7 Minutes)
1. Log in as Admin (`admin@cloudblitz.io`).
2. Show the KPI Dashboard, CPU/RAM bar chart, and historical cost trend.
3. Open **Resources** → click **Collect Metrics** to ingest new telemetry into PostgreSQL.
4. Open **Cost Analysis** → highlight idle resources (`analytics-worker-01`, `staging-app-server`).
5. Open **AI Recommendations** → click **Run AI Analysis**.
6. Open **AI Assistant** → ask *"Which resources are idle or underutilized?"*
7. Open **Alerts** → click **Evaluate Thresholds** and resolve an alert.
8. Open **Reports** → generate a report and click **Export CSV**.
9. Open **Grafana** (`:3001`) and show live Prometheus request metrics.

## 20. Practical Student Assignments
- **Phase 1–2 Assignment:** Draw your own ER diagram and add a `region` index to `cloud_resources`.
- **Phase 3 Assignment:** Add a new endpoint `/costs/top/{limit}` to `cost-analysis`.
- **Phase 4–5 Assignment:** Add a region filter dropdown to `ResourcesPage.jsx`.
- **Phase 6 Assignment:** Pull `llama3.2:3b` in Ollama and compare its output to `rule_based_fallback`.
- **Phase 7–8 Assignment:** Trigger GitHub Actions on a new branch PR and fix a deliberate failing test.
- **Phase 9–10 Assignment:** Run `terraform validate`, create a custom Grafana panel, and run `trivy fs .`.
