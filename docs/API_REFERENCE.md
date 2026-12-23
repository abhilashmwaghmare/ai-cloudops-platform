# API Gateway & Microservices Reference

All frontend requests flow through the **API Gateway** (`http://localhost:8000/api/v1`).

| Method | Endpoint | Target Service | Auth Required | Description |
|---|---|---|---|---|
| GET | `/health` | API Gateway | No | Aggregated health across all 6 services |
| GET | `/api/v1/system/mode` | API Gateway | No | Active mode, demo flag, thresholds |
| POST | `/api/v1/auth/register` | auth-service | No | Register a new user |
| POST | `/api/v1/auth/login` | auth-service | No | Issue JWT bearer token |
| POST | `/api/v1/auth/logout` | auth-service | Yes | Write logout audit log |
| GET/PUT | `/api/v1/auth/me` | auth-service | Yes | Fetch or update profile |
| GET/PUT | `/api/v1/users` | auth-service | Admin/Engineer | List users & update roles (Admin) |
| GET | `/api/v1/audit-logs` | auth-service | Admin/Engineer | View platform audit trail |
| GET/POST | `/api/v1/resources` | resource-collector | Yes / Eng+ | List or create cloud resources |
| DELETE | `/api/v1/resources/{id}` | resource-collector | Admin/Engineer | Delete a resource |
| GET/POST | `/api/v1/resources/{id}/metrics` | resource-collector | Yes / Eng+ | Fetch time-series or ingest metrics |
| POST | `/api/v1/collect/simulate` | resource-collector | Admin/Engineer | Generate simulated metric snapshot |
| POST | `/api/v1/collect/aws` | resource-collector | Admin/Engineer | Optional AWS EC2 discovery |
| GET | `/api/v1/metrics/summary` | resource-collector | Yes | Aggregated CPU/RAM/disk & idle count |
| GET | `/api/v1/costs/summary` | cost-analysis | Yes | Total est. spend & idle savings |
| GET | `/api/v1/costs/trends` | cost-analysis | Yes | Monthly historical cost trend |
| GET | `/api/v1/costs/records` | cost-analysis | Yes | Raw cost record entries |
| GET | `/api/v1/costs/history` | cost-analysis | Yes | Recorded optimization history |
| POST | `/api/v1/costs/optimize/record` | cost-analysis | Admin/Engineer | Log a simulated/manual optimization |
| GET | `/api/v1/ai/recommendations` | ai-intelligence | Yes | List persisted AI recommendations |
| PUT | `/api/v1/ai/recommendations/{id}` | ai-intelligence | Admin/Engineer | Accept or dismiss recommendation |
| POST | `/api/v1/ai/analyze` | ai-intelligence | Admin/Engineer | Analyze resources via Ollama/rules |
| POST | `/api/v1/ai/assistant` | ai-intelligence | Yes | Natural-language CloudOps Q&A |
| GET | `/api/v1/alerts` | monitoring-alerts | Yes | List active/resolved alerts |
| POST | `/api/v1/alerts/evaluate` | monitoring-alerts | Admin/Engineer | Scan metrics against thresholds |
| PUT | `/api/v1/alerts/{id}` | monitoring-alerts | Admin/Engineer | Acknowledge or resolve alert |
| GET | `/api/v1/monitoring/overview` | monitoring-alerts | Yes | Current health matrix |
| GET | `/api/v1/reports` | reporting-service | Yes | List generated reports |
| POST | `/api/v1/reports/generate` | reporting-service | Admin/Engineer | Generate daily/monthly snapshot |
| GET | `/api/v1/reports/export/csv` | reporting-service | Yes | Stream CSV export |
